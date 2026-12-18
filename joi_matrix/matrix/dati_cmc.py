# Joi MATRIX — dati del maestro CMC e prove in anello chiuso.
#
# Il maestro è il Computed Muscle Control (cmc.py). L'allievo è una rete che vede ciò che vedrebbe
# il sistema nervoso (propriocezione: posizioni, velocità, attivazioni muscolari) e l'intenzione
# (il prossimo punto della traiettoria desiderata) e risponde con le eccitazioni dei 416 muscoli
# (più gli attuatori residui e di riserva, che vengono misurati e dichiarati).
import copy
import re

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


GAMBE_RE = re.compile(r'^(hip_|knee_|ankle_|subtalar_|mtp_)')


def perturba_stato(m, d, cmc, rng, sv=0.15, sq=np.radians(1.5), sa=0.005):
    """copia dello stato spinta fuori traiettoria in modo fisicamente lecito: velocità di tutte le
    articolazioni e della base, posizioni di tronco, braccia e mani (le gambe no: muoverle sposterebbe
    i piedi dentro il pavimento), attivazioni."""
    dp = mujoco.MjData(m)
    dp.qpos[:] = d.qpos; dp.qvel[:] = d.qvel; dp.act[:] = d.act; dp.ctrl[:] = d.ctrl; dp.time = d.time
    if not hasattr(cmc, '_dof_liberi'):
        nomi = {m.jnt_dofadr[j]: m.joint(j).name for j in range(1, m.njnt)}
        cmc._dof_liberi = np.array([v for v in cmc.trk[6:] if not GAMBE_RE.match(nomi.get(v, ''))])
    dp.qvel[cmc.trk[6:]] += rng.normal(0, sv, len(cmc.trk) - 6)
    dp.qvel[:3] += rng.normal(0, 0.03, 3); dp.qvel[3:6] += rng.normal(0, 0.05, 3)
    dq = np.zeros(m.nv); dq[cmc._dof_liberi] = rng.normal(0, sq, len(cmc._dof_liberi))
    mujoco.mj_integratePos(m, dp.qpos, dq, 1.0)
    adr = m.actuator_actadr[cmc.muscoli]
    dp.act[adr] = np.clip(dp.act[adr] + rng.normal(0, sa, len(adr)), 0, 1)
    mujoco.mj_forward(m, dp)
    return dp


def esegui(m, cmc, rif, durata, politica=None, beta=0.0, spinta=None, rng=None, raccogli=True, rumore=0.0,
           riflessi=None, registra=None, perturba=0, rumore_tau=0.0):
    """Anello chiuso. Ad ogni passo di controllo il maestro CMC calcola la sua risposta
    (l'etichetta); il corpo esegue quella del maestro (politica=None), quella dell'allievo
    (DAgger) o un misto (con probabilità beta il maestro). Restituisce (X, Y, metriche).
    Con `riflessi` il midollo aggiunge ad ogni passo di fisica il riflesso da stiramento; il comando
    discendente (maestro o allievo) è l'eccitazione voluta meno il riflesso del momento, e
    l'etichetta è l'attivazione che quel comando discendente produrrebbe da solo.
    `perturba` = K: ad ogni passo anche K etichette del maestro in stati spinti fuori traiettoria
    (insegnano alla rete come si corregge; le coppie base/perturbato tornano in met['coppie']).
    `rumore_tau` > 0: il rumore DART è correlato nel tempo (Ornstein-Uhlenbeck, costante rumore_tau),
    così il corpo esce davvero dalla traiettoria invece di oscillare attorno."""
    d = mujoco.MjData(m)
    q, qd, _ = rif(0.0)
    d.qpos[:] = q; d.qvel[:] = qd
    mujoco.mj_forward(m, d)
    C.inizializza(m, cmc, d, rif)
    if riflessi is not None:
        riflessi.azzera(); riflessi.osserva(d)
    if spinta is not None:
        spinta.m = m
    passi = max(1, int(round(cmc.dt / m.opt.timestep)))
    X, Y, coppie = [], [], []
    err, resf, resm, caduta = [], [], [], False
    rum = np.zeros(len(cmc.muscoli))
    rng = rng or np.random.default_rng(0)
    peso = m.body_subtreemass[1] * 9.81
    while d.time < durata - 1e-9:
        tf = d.time + cmc.dt
        qr, qdr, qddr = rif(tf)
        ctrl_maestro = cmc.passo(d, qr, qdr, qddr)
        x = osservazione(m, d, rif, tf)
        nm = len(cmc.muscoli)
        act = d.act[m.actuator_actadr[cmc.muscoli]]
        r0 = np.zeros(nm)
        if riflessi is not None:
            q0, qd0, _ = rif(d.time)
            riflessi.riferimento(q0, qd0)
            r0 = riflessi.eccitazione()
            # comando discendente del maestro: ciò che il riflesso già fa non va ripetuto
            ctrl_maestro[cmc.muscoli] = np.clip(ctrl_maestro[cmc.muscoli] - r0, 0, 1)
            y = cmc.attivazione_da_eccitazione(act, ctrl_maestro[cmc.muscoli])
        else:
            # etichetta: attivazioni desiderate dal CMC (il maestro lavora quasi solo con i muscoli)
            y = cmc.ultimo['a']
        if raccogli:
            X.append(x); Y.append(y.astype(np.float32))
            i_base = len(X) - 1
            for _ in range(perturba):
                dp = perturba_stato(m, d, cmc, rng)
                c2 = copy.copy(cmc); c2.dl = mujoco.MjData(m); c2.R = np.zeros_like(cmc.R)
                c2._x_prec = None if getattr(cmc, '_x_prec', None) is None else cmc._x_prec.copy()
                u2 = c2.passo(dp, qr, qdr, qddr)[cmc.muscoli]
                act2 = dp.act[m.actuator_actadr[cmc.muscoli]]
                if riflessi is not None:      # il riflesso vede lo stato di 20 ms fa: per ora è lo stesso
                    y2 = cmc.attivazione_da_eccitazione(act2, np.clip(u2 - r0, 0, 1))
                else:
                    y2 = c2.ultimo['a']
                X.append(osservazione(m, dp, rif, tf)); Y.append(y2.astype(np.float32))
                coppie.append((i_base, len(X) - 1))
        if politica is None or rng.random() < beta:
            ctrl = ctrl_maestro.copy()
            if rumore > 0:                                  # DART: il maestro esegue con un po' di rumore
                if rumore_tau > 0:
                    c = np.exp(-cmc.dt / rumore_tau)
                    rum = c * rum + rumore * np.sqrt(1 - c * c) * rng.normal(0, 1, nm)
                else:
                    rum = rng.normal(0, rumore, nm)
                a = np.clip(y + rum, 0, 1)
                ctrl[cmc.muscoli] = cmc.eccitazione(act, a)
        else:
            out = politica(x)
            ctrl = np.zeros(m.nu)
            # dall'attivazione voluta all'eccitazione: la stessa inversione fisiologica del CMC
            ctrl[cmc.muscoli] = cmc.eccitazione(d.act[m.actuator_actadr[cmc.muscoli]], np.clip(out[:nm], 0, 1))
            # l'allievo usa SOLO i muscoli: residui e riserve restano a zero
        if registra is not None:
            registra.append(ctrl[cmc.muscoli].copy())
        d.ctrl[:] = ctrl
        for _ in range(passi):
            if spinta is not None:
                spinta(d.time, d)
            if riflessi is not None:                        # midollo spinale: ad ogni passo di fisica
                d.ctrl[cmc.muscoli] = np.clip(ctrl[cmc.muscoli] + riflessi.eccitazione(), 0, 1)
            mujoco.mj_step(m, d)
            if riflessi is not None:
                riflessi.osserva(d)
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
               residuo_M_medio_Nm=float(np.mean(resm)), caduta=caduta, durata=float(d.time),
               coppie=coppie)
    return (np.array(X), np.array(Y), met)


def riferimento(m, cin, nome, parametri, durata, combina=None):
    T, Q, QD, QDD, _ = M.traiettoria(cin, nome, parametri, durata + 0.1, combina=combina)
    return M.Riferimento(m, T, Q, QD, QDD)
