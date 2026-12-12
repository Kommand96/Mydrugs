# Joi MATRIX — dati del maestro CMC e prove in anello chiuso.
#
# Il maestro è il Computed Muscle Control (cmc.py). L'allievo è una rete che vede ciò che vedrebbe
# il sistema nervoso (propriocezione: posizioni, velocità, attivazioni muscolari) e l'intenzione
# (il prossimo punto della traiettoria desiderata) e risponde con le eccitazioni dei 416 muscoli
# (più gli attuatori residui e di riserva, che vengono misurati e dichiarati).
import numpy as np
import mujoco

import cmc as C
import movimenti as M


def osservazione(m, d, rif, t_futuro):
    """vettore di ingresso dell'allievo (invariante alla posizione orizzontale)."""
    q, qd, _ = rif(t_futuro)
    e = np.zeros(m.nv)
    mujoco.mj_differentiatePos(m, e, 1.0, d.qpos, q)        # quanto manca al riferimento
    return np.concatenate([d.qpos[2:], d.qvel, d.act, e, qd - d.qvel]).astype(np.float32)


def spinta_casuale(rng, t0, durata=0.12, forza=(40, 90)):
    """spinta orizzontale sul torace a t0 (direzione e intensità casuali)."""
    ang = rng.uniform(0, 2 * np.pi); F = rng.uniform(*forza)
    f = np.array([np.cos(ang), np.sin(ang), 0.0]) * F

    def spinta(t, d, m=None, _b=[None]):
        mm = spinta.m
        if _b[0] is None:
            _b[0] = mm.body('torso').id
        d.xfrc_applied[_b[0], :3] = f if t0 <= t < t0 + durata else 0.0
    spinta.descrizione = dict(t0=float(t0), forza_N=float(F), direzione_gradi=float(np.degrees(ang)))
    return spinta


def esegui(m, cmc, rif, durata, politica=None, beta=0.0, spinta=None, rng=None, raccogli=True, rumore=0.0):
    """Anello chiuso. Ad ogni passo di controllo il maestro CMC calcola la sua risposta
    (l'etichetta); il corpo esegue quella del maestro (politica=None), quella dell'allievo
    (DAgger) o un misto (con probabilità beta il maestro). Restituisce (X, Y, metriche)."""
    d = mujoco.MjData(m)
    q, qd, _ = rif(0.0)
    d.qpos[:] = q; d.qvel[:] = qd
    mujoco.mj_forward(m, d)
    C.inizializza(m, cmc, d, rif)
    if spinta is not None:
        spinta.m = m
    passi = max(1, int(round(cmc.dt / m.opt.timestep)))
    X, Y = [], []
    err, resf, resm, caduta = [], [], [], False
    rng = rng or np.random.default_rng(0)
    peso = m.body_subtreemass[1] * 9.81
    while d.time < durata - 1e-9:
        tf = d.time + cmc.dt
        qr, qdr, qddr = rif(tf)
        ctrl_maestro = cmc.passo(d, qr, qdr, qddr)
        x = osservazione(m, d, rif, tf)
        nm = len(cmc.muscoli)
        # etichetta: attivazioni desiderate dal CMC (il maestro lavora quasi solo con i muscoli)
        y = cmc.ultimo['a']
        if raccogli:
            X.append(x); Y.append(y.astype(np.float32))
        if politica is None or rng.random() < beta:
            ctrl = ctrl_maestro.copy()
            if rumore > 0:                                  # DART: il maestro esegue con un po' di rumore
                a = np.clip(cmc.ultimo['a'] + rng.normal(0, rumore, nm), 0, 1)
                ctrl[cmc.muscoli] = cmc.eccitazione(d.act[m.actuator_actadr[cmc.muscoli]], a)
        else:
            out = politica(x)
            ctrl = np.zeros(m.nu)
            # dall'attivazione voluta all'eccitazione: la stessa inversione fisiologica del CMC
            ctrl[cmc.muscoli] = cmc.eccitazione(d.act[m.actuator_actadr[cmc.muscoli]], np.clip(out[:nm], 0, 1))
            # l'allievo usa SOLO i muscoli: residui e riserve restano a zero
        d.ctrl[:] = ctrl
        for _ in range(passi):
            if spinta is not None:
                spinta(d.time, d)
            mujoco.mj_step(m, d)
        e = np.zeros(m.nv); mujoco.mj_differentiatePos(m, e, 1.0, d.qpos, rif(d.time)[0])
        err.append(np.sqrt(np.mean(e[cmc.trk][6:] ** 2)))
        g = m.actuator_gear[cmc.residui].max(1)
        resf.append(np.linalg.norm(d.ctrl[cmc.residui[:3]] * g[:3]))
        resm.append(np.linalg.norm(d.ctrl[cmc.residui[3:]] * g[3:]))
        if d.xpos[m.body('pelvis').id][2] < 0.55 or np.isnan(d.qpos).any():
            caduta = True
            break
    met = dict(errore_rms_gradi=float(np.degrees(np.sqrt(np.mean(np.square(err))))),
               residuo_F_medio_pct_peso=float(100 * np.mean(resf) / peso),
               residuo_M_medio_Nm=float(np.mean(resm)), caduta=caduta, durata=float(d.time))
    return (np.array(X), np.array(Y), met)


def riferimento(m, cin, nome, parametri, durata, combina=None):
    T, Q, QD, QDD, _ = M.traiettoria(cin, nome, parametri, durata + 0.1, combina=combina)
    return M.Riferimento(m, T, Q, QD, QDD)
