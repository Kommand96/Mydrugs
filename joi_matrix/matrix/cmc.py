# Joi MATRIX — Computed Muscle Control (Thelen, Anderson & Delp 2003; Thelen & Anderson 2006),
# come in OpenSim, sul corpo di Joi in MuJoCo.
#
# Ad ogni intervallo di controllo (10 ms):
#   1. accelerazioni desiderate  q̈* = q̈_rif + kv (q̇_rif − q̇) + kp (q_rif − q)
#   2. dinamica DIRETTA linearizzata attorno allo stato attuale (contatti e vincoli compresi):
#        q̈(τ) ≈ q̈_0 + S (τ − τ_0),   S = ∂q̈/∂τ = M⁻¹ − M⁻¹ Jₐᵀ (Jₐ M⁻¹ Jₐᵀ + Rₐ)⁻¹ Jₐ M⁻¹
#      (Jₐ, Rₐ: righe dei vincoli attivi e loro regolarizzazione nel modello morbido di MuJoCo)
#   3. ottimizzazione statica ("slow target" di OpenSim):
#        min Σ aᵢ² + w_res Σ r² + w_ris Σ s² + w_trk ‖P (q̈(τ(a, r, s)) − q̈*)‖²,  0 ≤ a ≤ 1
#      τ = Rᵀ(g∘a + b) + G_res r + G_ris s   (muscoli di Hill linearizzati in a, attuatori
#      residui sulla base libera e di riserva sulle articolazioni, come in OpenSim)
#   4. eccitazione u dalla dinamica di attivazione del primo ordine di MuJoCo, in modo che
#      l'attivazione alla fine dell'intervallo sia quella ottimale.
import numpy as np
import mujoco
import scipy.sparse as sp
import osqp


DITA = __import__('re').compile(r'^(cmc_|mp_flexion|ip_flexion|mcp\d|pm\d|md\d)')
# arto superiore distale al cingolo scapolare: spalla (gleno-omerale), gomito, avambraccio, polso, dita
BRACCIA = __import__('re').compile(r'^(elv_angle|shoulder_elv|shoulder1_r2|shoulder_rot|elbow_flexion|pro_sup|deviation|flexion_[rl]$|cmc_|mp_flexion|ip_flexion|mcp\d|pm\d|md\d)')


def modello_cmc(xml, forza_residua=100.0, coppia_residua=50.0, coppia_riserva=10.0, blocca_dita=False, riserva_braccia=None):
    """Corpo di Joi + attuatori residui (base libera) e di riserva (ogni articolazione
    indipendente). L'anatomia non cambia: sono gli strumenti numerici di OpenSim."""
    spec = mujoco.MjSpec.from_file(xml)
    m0 = spec.compile()
    # coordinate bloccate (come "locked" in OpenSim): le dita, inerzia < 1e-3 kg·m², non sono
    # stabili con un controllo a 10 ms; restano ferme alla posa di riferimento
    q_key = m0.key_qpos[0] if m0.nkey else m0.qpos0
    bloccate = [] if not blocca_dita else [
        j for j in range(m0.njnt) if int(m0.jnt_type[j]) == int(mujoco.mjtJoint.mjJNT_HINGE)
        and DITA.match(m0.joint(j).name)]
    for j in bloccate:
        spec.add_equality(type=mujoco.mjtEq.mjEQ_JOINT, name=f'blocco_{m0.joint(j).name}',
                          name1=m0.joint(j).name, data=[q_key[m0.jnt_qposadr[j]]] + [0.0] * 11, objtype=mujoco.mjtObj.mjOBJ_JOINT)
    dip = dipendenti(m0)
    bloc = {m0.jnt_dofadr[j] for j in bloccate}
    for k in range(6):
        g = [0.0] * 6; g[k] = forza_residua if k < 3 else coppia_residua
        spec.add_actuator(name=f'residuo_{k}', target='root', trntype=mujoco.mjtTrn.mjTRN_JOINT,
                          gear=g, ctrlrange=[-1, 1], ctrllimited=True)
    for j in range(m0.njnt):
        if int(m0.jnt_type[j]) in (int(mujoco.mjtJoint.mjJNT_HINGE), int(mujoco.mjtJoint.mjJNT_SLIDE)) \
                and m0.jnt_dofadr[j] not in dip and m0.jnt_dofadr[j] not in bloc:
            spec.add_actuator(name=f'riserva_{m0.joint(j).name}', target=m0.joint(j).name,
                              trntype=mujoco.mjtTrn.mjTRN_JOINT,
                              gear=[riserva_braccia if riserva_braccia is not None and BRACCIA.match(m0.joint(j).name)
                                    else coppia_riserva, 0, 0, 0, 0, 0],
                              ctrlrange=[-1, 1], ctrllimited=True)
    spec.option.jacobian = mujoco.mjtJacobian.mjJAC_DENSE
    m = spec.compile()
    return m


def dipendenti(m):
    """dof guidati da un vincolo polinomiale: dof -> (dof guida, coefficienti)."""
    out = {}
    for e in range(m.neq):
        if int(m.eq_type[e]) == int(mujoco.mjtEq.mjEQ_JOINT):
            guida = m.jnt_dofadr[m.eq_obj2id[e]] if m.eq_obj2id[e] >= 0 else -1   # -1: bloccato
            out[m.jnt_dofadr[m.eq_obj1id[e]]] = (guida, m.eq_data[e, :5].copy())
    return out


class CMC:
    def __init__(self, m, kp=100.0, kv=20.0, dt_ctrl=0.01, w_trk=1.0, w_res=1.0, w_ris=0.3, w_mus=5.0, w_base=1.0):
        self.m = m
        self.dl = mujoco.MjData(m)                         # copia per la linearizzazione
        self.kp, self.kv, self.dt = kp, kv, dt_ctrl
        self.muscoli = np.where(m.actuator_gaintype == int(mujoco.mjtGain.mjGAIN_MUSCLE))[0]
        nomi = [m.actuator(i).name for i in range(m.nu)]
        self.residui = np.array([i for i, n in enumerate(nomi) if n.startswith('residuo_')])
        self.riserve = np.array([i for i, n in enumerate(nomi) if n.startswith('riserva_')])
        self.dip = dipendenti(m)
        self.trk = np.array([i for i in range(m.nv) if i not in self.dip])   # dof inseguiti
        nm, nr, ns = len(self.muscoli), len(self.residui), len(self.riserve)
        # pesi della funzione obiettivo (diagonale): muscoli, residui, riserve
        # w_mus: con un peso piccolo (0,02) e residui quasi nulli l'ottimizzatore corregge errori
        # di accelerazione minimi con la co-contrazione massima di antagonisti (decine di muscoli
        # al 100%): le forze enormi rendono imprecisa la linearizzazione e il corpo cade in 2-5 s.
        # Con w_mus = 5 l'attivazione media in piedi è il 3% e il controllo resta stabile.
        # residui: i momenti pesano 10 volte le forze (riducono l'incoerenza della base libera
        # senza far lavorare inutilmente i muscoli)
        w_r = np.array([w_res] * 3 + [10 * w_res] * 3)[:nr]
        self.W = np.concatenate([np.full(nm, w_mus), w_r, np.full(ns, w_ris)])
        self.w_trk = w_trk
        self.w_base = w_base   # priorità all'equilibrio: peso extra sulle righe della base libera
        self.R = np.zeros((m.nu, m.nv))
        self.ultimo = {}

    # -- dinamica diretta linearizzata ---------------------------------------------------
    def sensibilita(self, d):
        m = self.m
        nv = m.nv
        Minv = np.zeros((nv, nv))
        I = np.eye(nv)
        mujoco.mj_solveM(m, d, Minv, I)                    # M⁻¹ (righe = colonne, M simmetrica)
        att = np.where(d.efc_state[:d.nefc] != int(mujoco.mjtConstraintState.mjCNSTRSTATE_SATISFIED))[0]
        if len(att) == 0:
            return Minv, np.zeros((0, nv)), np.zeros(0)
        J = d.efc_J[:d.nefc * nv].reshape(d.nefc, nv)[att]
        Rr = d.efc_R[:d.nefc][att]
        H = J @ Minv @ J.T + np.diag(Rr)
        MJt = Minv @ J.T
        HJM = np.linalg.solve(H, MJt.T)                    # (natt, nv)
        # vincoli unilaterali (contatti piramidali, finecorsa): la forza deve restare ≥ 0
        uni = np.isin(d.efc_type[:d.nefc][att], [int(mujoco.mjtConstraint.mjCNSTR_CONTACT_PYRAMIDAL),
                                                  int(mujoco.mjtConstraint.mjCNSTR_CONTACT_FRICTIONLESS),
                                                  int(mujoco.mjtConstraint.mjCNSTR_LIMIT_JOINT)])
        Df = -HJM[uni]                                     # ∂f/∂τ
        f0 = d.efc_force[:d.nefc][att][uni].copy()
        return Minv - MJt @ HJM, Df, f0

    def muscoli_lineari(self, d):
        m = self.m
        g = np.empty(len(self.muscoli)); b = np.empty(len(self.muscoli))
        for k, i in enumerate(self.muscoli):
            lr = m.actuator_lengthrange[i].reshape(2, 1)
            g[k] = mujoco.mju_muscleGain(d.actuator_length[i], d.actuator_velocity[i], lr,
                                         m.actuator_acc0[i], m.actuator_gainprm[i, :9].reshape(9, 1))
            b[k] = mujoco.mju_muscleBias(d.actuator_length[i], lr, m.actuator_acc0[i],
                                         m.actuator_biasprm[i, :9].reshape(9, 1))
        return g, b

    def attivazioni_raggiungibili(self, act):
        m = self.m
        tau_a = m.actuator_dynprm[self.muscoli, 0] * (0.5 + 1.5 * act)
        tau_d = m.actuator_dynprm[self.muscoli, 1] / (0.5 + 1.5 * act)
        h = 0.5 * self.dt                                  # attivazione a metà intervallo
        return act * np.exp(-h / tau_d), 1 - (1 - act) * np.exp(-h / tau_a)

    # -- eccitazione dalla dinamica di attivazione ------------------------------------------
    def eccitazione(self, act, a_obj):
        m = self.m
        tau_a = m.actuator_dynprm[self.muscoli, 0]; tau_d = m.actuator_dynprm[self.muscoli, 1]
        sale = a_obj > act
        tau = np.where(sale, tau_a * (0.5 + 1.5 * act), tau_d / (0.5 + 1.5 * act))
        # la variabile ottimizzata è l'attivazione a metà intervallo (≈ forza media)
        e = np.exp(-0.5 * self.dt / np.maximum(tau, 1e-4))
        u = (a_obj - act * e) / (1 - e)
        return np.clip(u, 0.0, 1.0)

    def attivazione_da_eccitazione(self, act, u):
        """inversa di eccitazione(): l'attivazione a metà intervallo prodotta dall'eccitazione u."""
        m = self.m
        tau_a = m.actuator_dynprm[self.muscoli, 0]; tau_d = m.actuator_dynprm[self.muscoli, 1]
        tau = np.where(u > act, tau_a * (0.5 + 1.5 * act), tau_d / (0.5 + 1.5 * act))
        e = np.exp(-0.5 * self.dt / np.maximum(tau, 1e-4))
        return act * e + u * (1 - e)

    # -- passo di controllo -----------------------------------------------------------------
    def passo(self, d, q_rif, qd_rif, qdd_rif):
        m, dl = self.m, self.dl
        dl.qpos[:] = d.qpos; dl.qvel[:] = d.qvel; dl.act[:] = d.act; dl.ctrl[:] = d.ctrl
        dl.time = d.time
        mujoco.mj_forward(m, dl)
        # 1. accelerazioni desiderate
        e = np.zeros(m.nv)
        mujoco.mj_differentiatePos(m, e, 1.0, dl.qpos, q_rif)     # q_rif − q
        qdd_star = qdd_rif + self.kv * (qd_rif - dl.qvel) + self.kp * e
        # 2. linearizzazione
        S, Df, f0 = self.sensibilita(dl)
        mujoco.mju_sparse2dense(self.R, dl.actuator_moment, dl.moment_rownnz,
                                dl.moment_rowadr, dl.moment_colind)
        g, b = self.muscoli_lineari(dl)
        Rm = self.R[self.muscoli].T                                 # (nv, nm)
        Rr = self.R[self.residui].T                                 # il momento include già il gear
        Rs = self.R[self.riserve].T
        # forza generalizzata degli attuatori: τ = B x + τ_b
        B = np.hstack([Rm * g[None, :], Rr, Rs])                   # x = [a, r, s]
        tau_b = Rm @ b
        tau_0 = dl.qfrc_actuator.copy()
        qdd0 = dl.qacc.copy()
        # q̈(x) = qdd0 + S (B x + tau_b − tau_0)
        # errori di accelerazione pesati con l'inerzia (√M_ii): unità di coppia, problema ben
        # condizionato anche con dita leggere e tronco pesante
        Mfull = np.zeros((m.nv, m.nv)); mujoco.mj_fullM(m, dl, Mfull)
        wq = np.sqrt(np.diag(Mfull))[self.trk]
        wq = np.maximum(wq, 0.1 * np.median(wq))   # le dita leggere non spariscono dal costo
        wq = wq * np.where(self.trk < 6, self.w_base, 1.0)
        A = (S @ B)[self.trk] * wq[:, None]
        y = (qdd_star - qdd0 - S @ (tau_b - tau_0))[self.trk] * wq
        # 3. min xᵀ diag(W) x + w_trk ‖A x − y‖², con limiti
        # attivazioni raggiungibili entro l'intervallo (come in OpenSim CMC): con eccitazione
        # 1 o 0 la dinamica del primo ordine porta l'attivazione al più fin qui
        act = dl.act[m.actuator_actadr[self.muscoli]]
        a_min, a_max = self.attivazioni_raggiungibili(act)
        nrs = len(self.residui) + len(self.riserve)
        lo = np.concatenate([a_min, -np.ones(nrs)])
        hi = np.concatenate([a_max, np.ones(nrs)])
        # forze dei vincoli unilaterali in funzione di x: f = f0 + Df (B x + tau_b − tau_0) ≥ f_min
        Dc = Df @ B
        fc = f0 + Df @ (tau_b - tau_0)
        x = self.risolvi(A, y, lo, hi, Dc, fc)
        a_obj = x[:len(self.muscoli)]
        u = self.eccitazione(dl.act[m.actuator_actadr[self.muscoli]], a_obj)
        ctrl = np.zeros(m.nu)
        ctrl[self.muscoli] = u
        ctrl[self.residui] = x[len(self.muscoli):len(self.muscoli) + len(self.residui)]
        ctrl[self.riserve] = x[len(self.muscoli) + len(self.residui):]
        err = A @ x - y
        self.ultimo = dict(err_rel=float(np.linalg.norm(err) / (np.linalg.norm(y) + 1e-9)),
                           residui=(x[len(self.muscoli):len(self.muscoli) + len(self.residui)]
                                    * m.actuator_gear[self.residui].max(1)),
                           riserve=x[len(self.muscoli) + len(self.residui):] * m.actuator_gear[self.riserve, 0],
                           a=a_obj)
        return ctrl

    def risolvi(self, A, y, lo, hi, Dc=None, fc=None, f_min=0.0, w_scarto=1e2):
        """QP con OSQP: variabili [x, e, σ], e = A x − y;
        min xᵀWx + w eᵀe + w_σ σᵀσ,  lo ≤ x ≤ hi,  fc + Dc x + σ ≥ f_min,  σ ≥ 0.
        Il vincolo sulle forze unilaterali (contatti, finecorsa) è morbido: se un contatto
        non può essere mantenuto il problema resta risolvibile invece di diventare impossibile."""
        n, k = len(lo), len(y)
        nc = 0 if Dc is None else len(fc)
        W, w = self.W, self.w_trk
        P = sp.diags(np.concatenate([2 * W, np.full(k, 2 * w), np.full(nc, 2 * w_scarto)])).tocsc()
        q = np.zeros(n + k + nc)
        Z = lambda r, c: sp.csc_matrix((r, c))
        righe = [sp.hstack([sp.csc_matrix(A), -sp.eye(k), Z(k, nc)]),
                 sp.hstack([sp.eye(n), Z(n, k), Z(n, nc)])]
        l_ = [y, lo]; u_ = [y, hi]
        if nc:
            righe += [sp.hstack([sp.csc_matrix(Dc), Z(nc, k), sp.eye(nc)]),
                      sp.hstack([Z(nc, n + k), sp.eye(nc)])]
            l_ += [f_min - fc, np.zeros(nc)]; u_ += [np.full(nc, np.inf), np.full(nc, np.inf)]
        Ac = sp.vstack(righe).tocsc()
        pr = osqp.OSQP()
        pr.setup(P, q, Ac, np.concatenate(l_), np.concatenate(u_), verbose=False, eps_abs=1e-4,
                 eps_rel=1e-4, max_iter=4000, polishing=False)
        prec = getattr(self, '_x_prec', None)
        if prec is not None and len(prec) == n:
            e0 = A @ prec - y
            pr.warm_start(x=np.concatenate([prec, e0, np.zeros(nc)]))
        r = pr.solve()
        self.stato_qp = r.info.status
        if r.info.status not in ('solved', 'solved inaccurate') or r.x is None or np.isnan(r.x).any():
            x = self.risolvi_fista(A, y, lo, hi, Dc, fc)    # ripiego: gradiente proiettato
        else:
            x = np.clip(r.x[:n], lo, hi)
        self._x_prec = x
        return x

    def risolvi_fista(self, A, y, lo, hi, Dc=None, fc=None, iters=200, w_f=5e-3, f_min=0.5):
        W, w = self.W, self.w_trk
        # soluzione senza limiti in forma duale: x = W⁻¹Aᵀ(A W⁻¹ Aᵀ + I/w)⁻¹ y
        Wi = 1.0 / W
        K = (A * Wi[None, :]) @ A.T + np.eye(A.shape[0]) / w
        x = Wi * (A.T @ np.linalg.solve(K, y))
        x = np.clip(x, lo, hi)
        # gradiente proiettato accelerato (FISTA) per i limiti
        vinc = Dc is not None and len(fc) > 0
        L = 2 * (w * np.linalg.norm(A, 2) ** 2 + W.max() + (w_f * np.linalg.norm(Dc, 2) ** 2 if vinc else 0))
        z, t = x.copy(), 1.0
        for _ in range(iters):
            grad = 2 * (W * z + w * A.T @ (A @ z - y))
            if vinc:                                       # penalità sulla parte negativa delle forze
                viol = np.minimum(0.0, fc + Dc @ z - f_min)
                grad += 2 * w_f * (Dc.T @ viol)
            xn = np.clip(z - grad / L, lo, hi)
            tn = (1 + np.sqrt(1 + 4 * t * t)) / 2
            z = xn + (t - 1) / tn * (xn - x)
            x, t = xn, tn
        return x


def inizializza(m, cmc, d, rif, iterazioni=6):
    """Attivazioni iniziali coerenti con lo stato (come lo stato iniziale di CMC in OpenSim):
    iterazione a punto fisso attivazione → soluzione dell'ottimizzazione statica."""
    q, qd, qdd = rif(0.0)
    adr = m.actuator_actadr[cmc.muscoli]
    for _ in range(iterazioni):
        ctrl = cmc.passo(d, q, qd, qdd)
        d.act[adr] = cmc.ultimo['a']
        d.ctrl[:] = ctrl
        d.ctrl[cmc.muscoli] = cmc.ultimo['a']
    mujoco.mj_forward(m, d)


def simula(m, cmc, rif, durata, spinta=None, registra=None):
    """rif(t) -> (q, qd, qdd). spinta(t, d): perturbazioni esterne. Restituisce le metriche."""
    d = mujoco.MjData(m)
    q, qd, _ = rif(0.0)
    d.qpos[:] = q; d.qvel[:] = qd
    mujoco.mj_forward(m, d)
    inizializza(m, cmc, d, rif)
    passi = max(1, int(round(cmc.dt / m.opt.timestep)))
    log = dict(t=[], err_q=[], res_f=[], res_m=[], ris=[], a=[], z_bacino=[])
    while d.time < durata:
        q, qd, qdd = rif(d.time + cmc.dt)
        ctrl = cmc.passo(d, q, qd, qdd)
        if registra is not None:
            registra(d, ctrl, (q, qd, qdd))
        d.ctrl[:] = ctrl
        for _ in range(passi):
            if spinta is not None:
                spinta(d.time, d)
            mujoco.mj_step(m, d)
        e = np.zeros(m.nv); mujoco.mj_differentiatePos(m, e, 1.0, d.qpos, rif(d.time)[0])
        log['t'].append(d.time)
        log['err_q'].append(np.sqrt(np.mean(e[cmc.trk][6:] ** 2)))
        log['res_f'].append(np.linalg.norm(cmc.ultimo['residui'][:3]))
        log['res_m'].append(np.linalg.norm(cmc.ultimo['residui'][3:]))
        log['ris'].append(np.abs(cmc.ultimo['riserve']).max())
        log['a'].append(cmc.ultimo['a'].mean())
        log['z_bacino'].append(d.xpos[m.body('pelvis').id][2])
        if np.isnan(d.qpos).any():
            break
    return {k: np.array(v) for k, v in log.items()}, d


if __name__ == '__main__':
    import sys, time
    m = modello_cmc(sys.argv[1])
    print('attuatori', m.nu, 'muscoli', int((m.actuator_gaintype == mujoco.mjtGain.mjGAIN_MUSCLE).sum()))
    q0 = m.key_qpos[m.key('in_piedi').id].copy()
    z = np.zeros(m.nv)
    rif = lambda t: (q0, z, z)
    cmc = CMC(m)
    t0 = time.time()
    log, d = simula(m, cmc, rif, float(sys.argv[2]) if len(sys.argv) > 2 else 2.0)
    print(f'tempo di calcolo {time.time() - t0:.1f} s per {log["t"][-1]:.2f} s simulati')
    for k in range(0, len(log['t']), max(1, len(log['t']) // 10)):
        print(f"t={log['t'][k]:.2f} errore q={np.degrees(log['err_q'][k]):.2f}° bacino z={log['z_bacino'][k]:.3f} "
              f"residuo F={log['res_f'][k]:.1f} N M={log['res_m'][k]:.1f} N·m riserva max={log['ris'][k]:.2f} N·m "
              f"a medio={log['a'][k]:.3f}")
