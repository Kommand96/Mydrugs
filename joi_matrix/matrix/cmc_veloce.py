# Joi MATRIX — il maestro CMC veloce, da integrare in Joi.
#
# Stesso problema del CMC (cmc.py), risolto in modo esatto ma molto più in fretta:
#
#   min  xᵀWx + w‖Ax − y‖² + w_s‖max(0, −f_c − D_c x)‖²     con  lo ≤ x ≤ hi
#
# x = attivazioni dei 416 muscoli (+ residui e riserve, qui quasi nulli), A = 77 righe di
# accelerazioni articolari, D_c = forze dei contatti (devono restare ≥ 0, vincolo morbido).
#
# Il duale ha solo 77 + n_contatti variabili z = [λ; μ] (μ ≤ 0), e per ogni z le attivazioni
# sono in forma chiusa e separabili: x(z) = clip(−Gᵀz / 2W, lo, hi), G = [A; D_c]. Il duale è
# concavo e quadratico a tratti: Newton proiettato con ricerca del passo ESATTA (lungo la
# direzione la derivata è lineare a tratti: basta ordinare gli spigoli). Partenza a caldo da λ del
# passo precedente. Si ferma quando lo scarto di dualità certifica la precisione (x(z) è sempre
# ammissibile, quindi J(x) − g(z) ≥ 0).
#
# Misure (618 problemi veri del maestro): 7,9 iterazioni, 5,9 ms contro 44 ms di OSQP, stessa
# soluzione (scarto relativo ≤ 1e-5). Anche guadagno e bias dei muscoli sono vettoriali: identici
# a mju_muscleGain / mju_muscleBias, 0,2 ms invece di 2,5.
import numpy as np
import scipy.linalg as sl
import mujoco

import cmc as C

MINV = 1e-15


def guadagno_bias(m, idx, lunghezza, velocita):
    """mju_muscleGain e mju_muscleBias di MuJoCo, vettoriali su tutti i muscoli."""
    lr = m.actuator_lengthrange[idx]; acc0 = m.actuator_acc0[idx]
    gp = m.actuator_gainprm[idx]; bp = m.actuator_biasprm[idx]

    def comune(p):
        forza = np.where(p[:, 2] < 0, p[:, 3] / np.maximum(MINV, acc0), p[:, 2])
        L0 = (lr[:, 1] - lr[:, 0]) / np.maximum(MINV, p[:, 1] - p[:, 0])
        return forza, L0, p[:, 0] + (lunghezza - lr[:, 0]) / np.maximum(MINV, L0)

    forza, L0, L = comune(gp)
    lmin, lmax, vmax, fvmax = gp[:, 4], gp[:, 5], gp[:, 6], gp[:, 8]
    V = velocita / np.maximum(MINV, L0 * vmax)
    a = 0.5 * (lmin + 1); b = 0.5 * (1 + lmax)
    x1 = (L - lmin) / np.maximum(MINV, a - lmin); x2 = (1 - L) / np.maximum(MINV, 1 - a)
    x3 = (L - 1) / np.maximum(MINV, b - 1); x4 = (lmax - L) / np.maximum(MINV, lmax - b)
    FL = np.where(L <= a, 0.5 * x1 * x1, np.where(L <= 1, 1 - 0.5 * x2 * x2,
                  np.where(L <= b, 1 - 0.5 * x3 * x3, 0.5 * x4 * x4)))
    FL = np.where((L < lmin) | (L > lmax), 0.0, FL)
    y = fvmax - 1
    FV = np.where(V <= -1, 0.0, np.where(V <= 0, (V + 1) ** 2,
                  np.where(V <= y, fvmax - (y - V) ** 2 / np.maximum(MINV, y), fvmax)))
    g = -forza * FL * FV
    fb, _, Lb = comune(bp)
    lmaxb, fpmax = bp[:, 5], bp[:, 7]; bb = 0.5 * (1 + lmaxb)
    xb1 = (Lb - 1) / np.maximum(MINV, bb - 1); xb2 = (Lb - bb) / np.maximum(MINV, bb - 1)
    bias = np.where(Lb <= 1, 0.0, np.where(Lb <= bb, -fb * fpmax * 0.5 * xb1 * xb1, -fb * fpmax * (0.5 + xb2)))
    return g, bias


def _passo_esatto(c0, cd, W2, lo, hi, dphi0, curv_reg, a_max):
    """minimo esatto di φ(z + a·d) per a in [0, a_max]: φ'(a) è lineare a tratti e crescente;
    ogni attivazione è libera in un intervallo di a, fuori è ferma al limite."""
    s = cd * cd / W2
    with np.errstate(divide='ignore', invalid='ignore'):
        t1 = (-W2 * lo - c0) / cd; t2 = (-W2 * hi - c0) / cd
    a1 = np.where(cd != 0, np.minimum(t1, t2), -np.inf)
    a2 = np.where(cd != 0, np.maximum(t1, t2), np.inf)
    vivo = (a2 > 0) & (s > 0)
    a1, a2, s = a1[vivo], a2[vivo], s[vivo]
    pend0 = curv_reg + s[a1 <= 0].sum()
    ini = a1 > 0
    pos = np.concatenate([a1[ini], a2]); dl = np.concatenate([s[ini], -s])
    o = np.argsort(pos); pos, dl = pos[o], dl[o]
    pend = pend0 + np.concatenate([[0.0], np.cumsum(dl)])
    val = dphi0 + np.cumsum(pend[:-1] * np.diff(np.concatenate([[0.0], pos])))
    j = int(np.searchsorted(val, 0.0))
    a0 = 0.0 if j == 0 else pos[j - 1]
    v0 = dphi0 if j == 0 else val[j - 1]
    p = pend[j]
    a = a0 - v0 / p if p > 0 else (pos[j] if j < len(pos) else a_max)
    return float(min(a, a_max))


def risolvi_duale(W, w, ws, A, y, lo, hi, Dc, fc, lam0=None, iters=30, tol_rel=1e-5):
    """Newton proiettato sul duale. Restituisce (x, λ, iterazioni, scarto relativo)."""
    k, nc = A.shape[0], len(fc)
    G = np.vstack([A, Dc]); r = np.concatenate([y, -fc])
    reg = np.concatenate([np.full(k, 1 / (2 * w)), np.full(nc, 1 / (2 * ws))])
    W2 = 2 * W
    z = np.zeros(k + nc)
    if lam0 is not None and len(lam0) == k:
        z[:k] = lam0
    c = G.T @ z
    scarto = np.inf
    for it in range(iters):
        x = np.clip(-c / W2, lo, hi)
        grad = -(G @ x - r - reg * z)
        e_ = A @ x - y; v_ = np.maximum(0, -fc - Dc @ x)
        J = x @ (W * x) + w * e_ @ e_ + ws * v_ @ v_
        phi = -(x @ (W * x) + c @ x - z @ r - 0.5 * z @ (reg * z))
        scarto = (J + phi) / max(J, 1e-12)
        if scarto <= tol_rel:
            break
        L = np.ones(k + nc, bool)
        L[k:] = ~((z[k:] >= -1e-12) & (grad[k:] < 0))
        F = (x > lo) & (x < hi)
        GF = G[:, F] / np.sqrt(W2[F])[None, :]
        for _ in range(10):          # i μ fermi a zero che la direzione farebbe salire restano fermi
            GL = GF[L]
            H = GL @ GL.T
            H[np.diag_indices_from(H)] += reg[L]
            d = np.zeros(k + nc)
            try:
                d[L] = -sl.cho_solve(sl.cho_factor(H, check_finite=False), grad[L], check_finite=False)
            except np.linalg.LinAlgError:
                d[L] = -grad[L]
            blocca = np.zeros(k + nc, bool); blocca[k:] = (z[k:] >= -1e-12) & (d[k:] > 0)
            if not blocca.any():
                break
            L &= ~blocca
        dmu = d[k:]; dmu[(z[k:] >= -1e-12) & (dmu > 0)] = 0.0
        su = dmu > 0
        a_max = float(np.min(-z[k:][su] / dmu[su])) if su.any() else np.inf
        cd = G.T @ d
        a = _passo_esatto(c, cd, W2, lo, hi, float(grad @ d), float(d @ (reg * d)), a_max)
        if not np.isfinite(a) or a <= 0:
            break
        z = z + a * d; z[k:] = np.minimum(z[k:], 0); c = c + a * cd
    x = np.clip(-c / W2, lo, hi)
    return x, z[:k].copy(), it + 1, scarto


class CMCVeloce(C.CMC):
    """Il CMC di cmc.py con lo stesso problema, risolto con il duale (e muscoli vettoriali)."""

    def __init__(self, m, w_scarto=1e2, iterazioni_max=30, **k):
        super().__init__(m, **k)
        self.w_scarto = w_scarto
        self.iterazioni_max = iterazioni_max
        self._lam = None
        self.statistiche = dict(passi=0, iterazioni=0, scarto_max=0.0)

    def muscoli_lineari(self, d):
        idx = self.muscoli
        return guadagno_bias(self.m, idx, d.actuator_length[idx], d.actuator_velocity[idx])

    def azzera(self):
        self._lam = None; self._x_prec = None

    def risolvi(self, A, y, lo, hi, Dc=None, fc=None, f_min=0.0, w_scarto=None):
        if Dc is None:
            Dc = np.zeros((0, len(lo))); fc = np.zeros(0)
        x, self._lam, it, sc = risolvi_duale(self.W, self.w_trk, self.w_scarto, A, y, lo, hi,
                                              Dc, fc - f_min, lam0=self._lam, iters=self.iterazioni_max)
        st = self.statistiche
        st['passi'] += 1; st['iterazioni'] += it; st['scarto_max'] = max(st['scarto_max'], float(sc))
        self.stato_qp = 'solved' if sc <= 1e-3 else 'solved inaccurate'
        self._x_prec = x
        return x

    # -- passo di controllo: come CMC.passo, ma solo le righe che servono ----------------------
    def sensibilita_righe(self, d, righe):
        """righe `righe` di S = ∂q̈/∂τ (con i vincoli attivi) e ∂f/∂τ dei vincoli unilaterali."""
        m = self.m; nv = m.nv
        Minv = np.zeros((nv, nv))
        mujoco.mj_solveM(m, d, Minv, np.eye(nv))
        att = np.where(d.efc_state[:d.nefc] != int(mujoco.mjtConstraintState.mjCNSTRSTATE_SATISFIED))[0]
        if len(att) == 0:
            return Minv[righe], np.zeros((0, nv)), np.zeros(0)
        J = d.efc_J[:d.nefc * nv].reshape(d.nefc, nv)[att]
        MJt = Minv @ J.T
        H = J @ MJt + np.diag(d.efc_R[:d.nefc][att])
        HJM = sl.solve(H, MJt.T, assume_a='pos', check_finite=False)
        uni = np.isin(d.efc_type[:d.nefc][att], [int(mujoco.mjtConstraint.mjCNSTR_CONTACT_PYRAMIDAL),
                                                  int(mujoco.mjtConstraint.mjCNSTR_CONTACT_FRICTIONLESS),
                                                  int(mujoco.mjtConstraint.mjCNSTR_LIMIT_JOINT)])
        return Minv[righe] - MJt[righe] @ HJM, -HJM[uni], d.efc_force[:d.nefc][att][uni].copy()

    def passo(self, d, q_rif, qd_rif, qdd_rif):
        m, dl = self.m, self.dl
        dl.qpos[:] = d.qpos; dl.qvel[:] = d.qvel; dl.act[:] = d.act; dl.ctrl[:] = d.ctrl
        dl.time = d.time; dl.qacc_warmstart[:] = d.qacc_warmstart   # il risolutore dei contatti parte caldo
        mujoco.mj_forward(m, dl)
        trk, mus = self.trk, self.muscoli
        e = np.zeros(m.nv)
        mujoco.mj_differentiatePos(m, e, 1.0, dl.qpos, q_rif)
        qdd_star = (qdd_rif + self.kv * (qd_rif - dl.qvel) + self.kp * e)[trk]
        St, Df, f0 = self.sensibilita_righe(dl, trk)
        mujoco.mju_sparse2dense(self.R, dl.actuator_moment, dl.moment_rownnz, dl.moment_rowadr, dl.moment_colind)
        g, b = self.muscoli_lineari(dl)
        Rm = self.R[mus].T
        B = np.hstack([Rm * g[None, :], self.R[self.residui].T, self.R[self.riserve].T])
        dtau = Rm @ b - dl.qfrc_actuator
        Mf = np.zeros((m.nv, m.nv)); mujoco.mj_fullM(m, dl, Mf)
        wq = np.sqrt(np.diag(Mf))[trk]
        wq = np.maximum(wq, 0.1 * np.median(wq))
        wq = wq * np.where(trk < 6, self.w_base, 1.0)
        A = (St @ B) * wq[:, None]
        y = (qdd_star - dl.qacc[trk] - St @ dtau) * wq
        act = dl.act[m.actuator_actadr[mus]]
        a_min, a_max = self.attivazioni_raggiungibili(act)
        nrs = len(self.residui) + len(self.riserve)
        lo = np.concatenate([a_min, -np.ones(nrs)]); hi = np.concatenate([a_max, np.ones(nrs)])
        x = self.risolvi(A, y, lo, hi, Df @ B, f0 + Df @ dtau)
        nm, nr = len(mus), len(self.residui)
        ctrl = np.zeros(m.nu)
        ctrl[mus] = self.eccitazione(act, x[:nm])
        ctrl[self.residui] = x[nm:nm + nr]
        ctrl[self.riserve] = x[nm + nr:]
        self.ultimo = dict(a=x[:nm], residui=x[nm:nm + nr] * m.actuator_gear[self.residui].max(1),
                           riserve=x[nm + nr:] * m.actuator_gear[self.riserve, 0])
        return ctrl
