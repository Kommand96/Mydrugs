# Joi MATRIX — il sistema motorio integrato di Joi: il maestro diventa una parte di lei.
#
# Tre livelli, come nel sistema nervoso:
#   midollo spinale  riflessi da stiramento (riflessi.py), a ogni passo di fisica (500 Hz, 20 ms di ritardo);
#   abitudine        la rete motoria (0,44 ms): propone subito le attivazioni del movimento che conosce;
#   correzione       il maestro CMC veloce (cmc_veloce.py): calcola le attivazioni che inseguono
#                    il movimento con il modello esatto del corpo.
#
# Modalità (`ogni` = ogni quanti passi di controllo da 10 ms interviene il maestro):
#   ogni=1        solo il maestro, a 100 Hz;
#   ogni=N, rete  il maestro a 100/N Hz, la rete nei passi in mezzo;
#   ogni=N, None  il maestro a 100/N Hz e nei passi in mezzo si ripete il suo ultimo comando
#                 (serve come confronto: misura quanto aggiunge la rete).
# Il comando discendente è sempre l'eccitazione voluta meno il riflesso del momento, come nei dati
# con cui la rete è stata addestrata.
import time
import numpy as np
import mujoco

import cmc as C
import cmc_veloce as V
import dati_cmc as D
import riflessi as RF

RIFLESSI = dict(k_l=3.0, k_v=0.1, ritardo=0.02)
ALTEZZA_CADUTA = 0.55          # bacino sotto 0,55 m: caduta


class Rete:
    """rete motoria (stessa di addestra.py): 927 ingressi → 416 attivazioni discendenti."""

    def __init__(self, pesi):
        self.p = {k: np.asarray(v, dtype=np.float32) for k, v in pesi.items()}

    def __call__(self, x):
        p = self.p
        h = (x - p['mu']) / p['sd']
        lin = h @ p['Wl'] + p['bl'] if 'Wl' in p else 0.0
        k = 0
        while f'W{k}' in p:
            h = h @ p[f'W{k}'] + p[f'b{k}']
            if f'W{k + 1}' in p:
                h = np.maximum(h, 0)
            k += 1
        h = h + lin
        return np.clip(h * p['sd_y'] + p['mu_y'], 0, 1)


class SistemaMotorio:
    def __init__(self, m, pesi_rete=None, ogni=1, riflessi=RIFLESSI, maestro=None, iterazioni_max=30):
        self.m = m
        self.cmc = maestro if maestro is not None else V.CMCVeloce(m, iterazioni_max=iterazioni_max)
        self.mus = self.cmc.muscoli
        self.adr = m.actuator_actadr[self.mus]
        self.rf = RF.Riflessi(m, self.mus, **riflessi) if riflessi else None
        self.rete = Rete(pesi_rete) if pesi_rete is not None else None
        self.ogni = ogni
        self.passi_fisica = max(1, int(round(self.cmc.dt / m.opt.timestep)))
        self.tempi = dict(maestro=0.0, rete=0.0, riflessi=0.0, fisica=0.0)
        self.conta = dict(maestro=0, rete=0, ripeti=0)

    def inizia(self, d, rif):
        if hasattr(self.cmc, 'azzera'):
            self.cmc.azzera()
        C.inizializza(self.m, self.cmc, d, rif)
        if self.rf is not None:
            self.rf.azzera(); self.rf.osserva(d)
        self.i = 0
        self.u_prec = np.zeros(len(self.mus))

    def comando(self, d, rif):
        """eccitazione discendente dei muscoli per i prossimi 10 ms."""
        m, t0 = self.m, time.perf_counter()
        tf = d.time + self.cmc.dt
        r0 = np.zeros(len(self.mus))
        if self.rf is not None:
            q0, qd0, _ = rif(d.time)
            self.rf.riferimento(q0, qd0)
            r0 = self.rf.eccitazione()
        t1 = time.perf_counter(); self.tempi['riflessi'] += t1 - t0
        if self.i % self.ogni == 0 or (self.rete is None and self.ogni == 1):
            qr, qdr, qddr = rif(tf)
            ctrl = self.cmc.passo(d, qr, qdr, qddr)
            u = np.clip(ctrl[self.mus] - r0, 0, 1)
            self.tempi['maestro'] += time.perf_counter() - t1; self.conta['maestro'] += 1
            chi = 'maestro'
        elif self.rete is not None:
            a = self.rete(D.osservazione(m, d, rif, tf))
            u = self.cmc.eccitazione(d.act[self.adr], a)
            self.tempi['rete'] += time.perf_counter() - t1; self.conta['rete'] += 1
            chi = 'rete'
        else:
            u = self.u_prec
            self.conta['ripeti'] += 1
            chi = 'ripeti'
        self.u_prec = u
        self.i += 1
        return u, chi

    def esegui(self, d, u, spinta=None):
        """10 ms di fisica: a ogni passo il midollo aggiunge il riflesso al comando discendente."""
        t0 = time.perf_counter()
        d.ctrl[:] = 0.0
        for _ in range(self.passi_fisica):
            if spinta is not None:
                spinta(d.time, d)
            if self.rf is not None:
                d.ctrl[self.mus] = np.clip(u + self.rf.eccitazione(), 0, 1)
            else:
                d.ctrl[self.mus] = u
            mujoco.mj_step(self.m, d)
            if self.rf is not None:
                self.rf.osserva(d)
        self.tempi['fisica'] += time.perf_counter() - t0


def prova(m, sistema, rif, durata, spinta=None):
    """un episodio in anello chiuso. Misura cadute, errore e tempo di calcolo per 10 ms."""
    d = mujoco.MjData(m)
    q, qd, _ = rif(0.0)
    d.qpos[:] = q; d.qvel[:] = qd
    mujoco.mj_forward(m, d)
    sistema.inizia(d, rif)
    for k in sistema.tempi:
        sistema.tempi[k] = 0.0
    for k in sistema.conta:
        sistema.conta[k] = 0
    if spinta is not None:
        spinta.m = m
    trk = sistema.cmc.trk
    pelvi = m.body('pelvis').id
    err, caduta, passi = [], False, 0
    t_inizio = time.perf_counter()
    while d.time < durata - 1e-9:
        u, _ = sistema.comando(d, rif)
        sistema.esegui(d, u, spinta)
        passi += 1
        e = np.zeros(m.nv); mujoco.mj_differentiatePos(m, e, 1.0, d.qpos, rif(d.time)[0])
        err.append(np.sqrt(np.mean(e[trk][6:] ** 2)))
        if d.xpos[pelvi][2] < ALTEZZA_CADUTA or np.isnan(d.qpos).any():
            caduta = True
            break
    parete = time.perf_counter() - t_inizio
    ms = {k: 1e3 * v / passi for k, v in sistema.tempi.items()}
    ms['totale'] = 1e3 * parete / passi
    return dict(caduta=caduta, durata=float(d.time),
                errore_rms_gradi=float(np.degrees(np.sqrt(np.mean(np.square(err))))),
                ms_per_10ms=ms, tempo_reale=float(10.0 / ms['totale']),
                passi=dict(sistema.conta))


# -- il maestro in parallelo: calcola il comando dei prossimi 10 ms mentre il corpo si muove -----
#
# Il maestro lavora su uno stato vecchio di 10 ms: senza correzione il corpo cade (in 2,6 s).
# Come il cervelletto, Joi usa un modello interno: predice dove sarà il corpo alla fine
# dell'intervallo in corso (stessa fisica, con il comando già deciso; le spinte non le conosce)
# e il maestro calcola il comando successivo per quello stato.

def _lavoratore(conn, xml, limiti, episodio, durata):
    import cmc as C_, movimenti as M_
    m = C_.modello_cmc(xml, **limiti)
    rif = D.riferimento(m, M_.Cinematica(m), episodio['nome'], episodio['p'], durata,
                        combina=episodio.get('combina'))
    cmc = V.CMCVeloce(m)
    d = mujoco.MjData(m)
    rif(0.0)
    conn.send(('pronto',))
    while True:
        msg = conn.recv()
        if msg[0] == 'fine':
            break
        _, qpos, qvel, act, ctrl, warm, t = msg
        d.qpos[:] = qpos; d.qvel[:] = qvel; d.act[:] = act; d.ctrl[:] = ctrl
        d.qacc_warmstart[:] = warm; d.time = t
        tf = t + cmc.dt
        t0 = time.perf_counter()
        u = cmc.passo(d, *rif(tf))[cmc.muscoli]
        conn.send((u, time.perf_counter() - t0))


class MaestroInParallelo:
    """il maestro in un altro processo (processo=True) o nello stesso, in sequenza (emulazione)."""

    def __init__(self, xml, limiti, episodio, durata, processo=True):
        self.processo = processo
        if processo:
            import multiprocessing as mp
            ctx = mp.get_context('fork')
            self.conn, c2 = ctx.Pipe()
            self.p = ctx.Process(target=_lavoratore, args=(c2, xml, limiti, episodio, durata), daemon=True)
            self.p.start()
            assert self.conn.recv()[0] == 'pronto'      # la preparazione non entra nei tempi
        else:
            import cmc as C_, movimenti as M_
            m = C_.modello_cmc(xml, **limiti)
            self.rif = D.riferimento(m, M_.Cinematica(m), episodio['nome'], episodio['p'], durata,
                                     combina=episodio.get('combina'))
            self.cmc = V.CMCVeloce(m); self.d = mujoco.MjData(m)
            self._pronto = None
        self.t_calcolo = 0.0

    def chiedi(self, d):
        stato = (d.qpos.copy(), d.qvel.copy(), d.act.copy(), d.ctrl.copy(), d.qacc_warmstart.copy(), d.time)
        if self.processo:
            self.conn.send(('passo',) + stato)
        else:
            dd = self.d
            dd.qpos[:], dd.qvel[:], dd.act[:], dd.ctrl[:], dd.qacc_warmstart[:], dd.time = stato
            t0 = time.perf_counter()
            self._pronto = self.cmc.passo(dd, *self.rif(dd.time + self.cmc.dt))[self.cmc.muscoli]
            self.t_calcolo += time.perf_counter() - t0

    def ricevi(self):
        if self.processo:
            u, t = self.conn.recv(); self.t_calcolo += t
            return u
        return self._pronto

    def chiudi(self):
        if self.processo:
            self.conn.send(('fine',)); self.p.join(timeout=5)


def prova_in_parallelo(xml, limiti, episodio, durata, spinta=None, passo_predizione=0.002, processo=True):
    import cmc as C_, movimenti as M_
    m = C_.modello_cmc(xml, **limiti)
    rif = D.riferimento(m, M_.Cinematica(m), episodio['nome'], episodio['p'], durata,
                        combina=episodio.get('combina'))
    mp_ = C_.modello_cmc(xml, **limiti); mp_.opt.timestep = passo_predizione   # modello interno
    n_pred = max(1, int(round(0.01 / passo_predizione)))
    locale = V.CMCVeloce(m)
    mus = locale.muscoli
    rf = RF.Riflessi(m, mus, **RIFLESSI)
    d = mujoco.MjData(m); dp = mujoco.MjData(mp_)
    q, qd, _ = rif(0.0); d.qpos[:] = q; d.qvel[:] = qd; mujoco.mj_forward(m, d)
    C.inizializza(m, locale, d, rif)
    rf.azzera(); rf.osserva(d)
    if spinta is not None:
        spinta.m = m
    passi = max(1, int(round(locale.dt / m.opt.timestep)))
    maestro = MaestroInParallelo(xml, limiti, episodio, durata, processo)
    ctrl0 = locale.passo(d, *rif(d.time + locale.dt))[mus]            # primo comando: in sequenza
    pelvi = m.body('pelvis').id
    err, caduta, k = [], False, 0
    t_pred = t_fis = t_attesa = 0.0
    t_inizio = time.perf_counter()
    while d.time < durata - 1e-9:
        t0 = time.perf_counter()
        q0, qd0, _ = rif(d.time); rf.riferimento(q0, qd0)
        u = np.clip(ctrl0 - rf.eccitazione(), 0, 1)                     # comando discendente
        # modello interno: dove sarà il corpo tra 10 ms con questo comando
        dp.qpos[:] = d.qpos; dp.qvel[:] = d.qvel; dp.act[:] = d.act; dp.time = d.time
        dp.qacc_warmstart[:] = d.qacc_warmstart
        dp.ctrl[:] = 0; dp.ctrl[mus] = np.clip(u + rf.eccitazione(), 0, 1)
        for _ in range(n_pred):
            mujoco.mj_step(mp_, dp)
        maestro.chiedi(dp)                                              # il maestro parte...
        t1 = time.perf_counter(); t_pred += t1 - t0
        d.ctrl[:] = 0                                                   # ...mentre il corpo si muove
        for _ in range(passi):
            if spinta is not None:
                spinta(d.time, d)
            d.ctrl[mus] = np.clip(u + rf.eccitazione(), 0, 1)
            mujoco.mj_step(m, d)
            rf.osserva(d)
        t2 = time.perf_counter(); t_fis += t2 - t1
        ctrl0 = maestro.ricevi()
        t_attesa += time.perf_counter() - t2
        k += 1
        e = np.zeros(m.nv); mujoco.mj_differentiatePos(m, e, 1.0, d.qpos, rif(d.time)[0])
        err.append(np.sqrt(np.mean(e[locale.trk][6:] ** 2)))
        if d.xpos[pelvi][2] < ALTEZZA_CADUTA or np.isnan(d.qpos).any():
            caduta = True
            break
    parete = time.perf_counter() - t_inizio
    maestro.chiudi()
    ms = dict(predizione=1e3 * t_pred / k, fisica=1e3 * t_fis / k, attesa_maestro=1e3 * t_attesa / k,
              maestro=1e3 * maestro.t_calcolo / k, totale=1e3 * parete / k)
    return dict(caduta=caduta, durata=float(d.time),
                errore_rms_gradi=float(np.degrees(np.sqrt(np.mean(np.square(err))))),
                ms_per_10ms=ms, tempo_reale=float(10.0 / ms['totale']))
