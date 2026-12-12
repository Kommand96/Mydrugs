# Joi MATRIX — "maestro" per la postura eretta: dinamica inversa + ottimizzazione statica
# dei muscoli. Genera gli esempi per l'addestramento supervisionato dell'allievo.
#
# Ad ogni passo di controllo:
#  1. accelerazione desiderata: PD verso la posa eretta di riferimento (q0);
#  2. mj_inverse: forze generalizzate necessarie, contatti col pavimento compresi;
#  3. ripartizione sui muscoli: min w_c ||Rᵀ(g∘a + b) − τ||² + w_s ||a||², con 0 ≤ a ≤ 1
#     (R: bracci di leva; g, b: guadagno attivo e forza passiva del muscolo di Hill di MuJoCo).
import numpy as np
import mujoco
from scipy.optimize import lsq_linear


def posa_riferimento(m, secondi=1.5):
    """Posa eretta coerente con limiti articolari e vincoli: il corpo si assesta senza
    gravità con la base ferma, poi viene appoggiato al pavimento."""
    m2 = mujoco.MjModel.from_xml_string(mujoco.mj_saveLastXML.__doc__ and '' or '') if False else None
    d = mujoco.MjData(m)
    g = m.opt.gravity.copy(); m.opt.gravity[:] = 0
    base = d.qpos[:7].copy()
    for _ in range(int(secondi / m.opt.timestep)):
        d.qpos[:7] = base; d.qvel[:6] = 0
        d.qvel[6:] *= 0.98
        mujoco.mj_step(m, d)
    m.opt.gravity[:] = g
    d.qvel[:] = 0
    # appoggio: abbasso/alzo la base finché il punto più basso dei piedi tocca il suolo
    mujoco.mj_forward(m, d)
    zmin = min(d.geom_xpos[i][2] - (m.geom_rbound[i] if m.geom_type[i] != mujoco.mjtGeom.mjGEOM_PLANE else 0)
               for i in range(m.ngeom) if m.geom_contype[i] and m.geom_type[i] != mujoco.mjtGeom.mjGEOM_PLANE
               and m.body_rootid[m.geom_bodyid[i]] != 0)
    return d.qpos.copy()


class Maestro:
    def __init__(self, m, kp=60.0, kd=12.0, w_coppia=1.0, w_sforzo=40.0, acc_max=30.0):
        self.m = m
        self.di = mujoco.MjData(m)
        self.q0 = m.key_qpos[m.key('in_piedi').id].copy()
        self.kp, self.kd, self.acc_max = kp, kd, acc_max
        self.w_c, self.w_s = w_coppia, w_sforzo
        # gradi di libertà indipendenti: non la base libera, non quelli guidati da un vincolo
        # polinomiale (vertebre lombari accoppiate, traslazioni del ginocchio, spalla "fantasma")
        dipendenti = {}                                    # dof dipendente -> (dof guida, a1)
        for e in range(m.neq):
            if m.eq_type[e] == mujoco.mjtEq.mjEQ_JOINT and m.eq_active0[e]:
                j1, j2 = m.eq_obj1id[e], m.eq_obj2id[e]
                dipendenti[m.jnt_dofadr[j1]] = (m.jnt_dofadr[j2] if j2 >= 0 else -1, m.eq_data[e, 1])
        self.dipendenti = dipendenti
        self.dof = np.array([i for i in range(6, m.nv) if i not in dipendenti])
        self.R = np.zeros((m.nu, m.nv))

    def forze_lineari(self, di):
        m = self.m
        g = np.empty(m.nu); b = np.empty(m.nu)
        for i in range(m.nu):
            lr = m.actuator_lengthrange[i].reshape(2, 1)
            g[i] = mujoco.mju_muscleGain(di.actuator_length[i], di.actuator_velocity[i], lr,
                                         m.actuator_acc0[i], m.actuator_gainprm[i, :9].reshape(9, 1))
            b[i] = mujoco.mju_muscleBias(di.actuator_length[i], lr, m.actuator_acc0[i],
                                         m.actuator_biasprm[i, :9].reshape(9, 1))
        return g, b

    def azione(self, d, rumore_q=None):
        m, di = self.m, self.di
        di.qpos[:] = d.qpos; di.qvel[:] = d.qvel; di.act[:] = d.act
        dq = np.zeros(m.nv)
        mujoco.mj_differentiatePos(m, dq, 1.0, d.qpos, self.q0)
        qacc = np.clip(self.kp * dq - self.kd * d.qvel, -self.acc_max, self.acc_max)
        for i, (j, a1) in self.dipendenti.items():          # coerente con il vincolo
            qacc[i] = a1 * qacc[j] if j >= 0 else 0.0
        di.qacc[:] = qacc
        mujoco.mj_inverse(m, di)
        tau = di.qfrc_inverse[self.dof] - di.qfrc_passive[self.dof] * 0.0
        mujoco.mju_sparse2dense(self.R, di.actuator_moment, di.moment_rownnz,
                                di.moment_rowadr, di.moment_colind)
        g, b = self.forze_lineari(di)
        Rd = self.R[:, self.dof].T                          # (ndof, nu)
        A = Rd * g[None, :]
        y = tau - Rd @ b
        # scala: coppie in N·m, attivazioni in [0,1]
        # ridge in forma duale (righe = dof ≈ 90, colonne = muscoli 416), poi gradiente
        # proiettato in [0,1] per far rispettare i limiti
        lam = self.w_s / self.w_c
        x = A.T @ np.linalg.solve(A @ A.T + lam * np.eye(A.shape[0]), y)
        x = np.clip(x, 0.0, 1.0)
        L = np.linalg.norm(A, 2) ** 2 + lam
        for _ in range(30):
            grad = A.T @ (A @ x - y) + lam * x
            x = np.clip(x - grad / L, 0.0, 1.0)
        return x, np.linalg.norm(A @ x - y) / (np.linalg.norm(y) + 1e-9)


if __name__ == '__main__':
    import sys, time
    m = mujoco.MjModel.from_xml_path(sys.argv[1]); d = mujoco.MjData(m)
    ma = Maestro(m)
    d.qpos[:] = ma.q0; mujoco.mj_forward(m, d)
    di = mujoco.MjData(m); di.qpos[:] = ma.q0; mujoco.mj_inverse(m, di)
    print('coppia statica massima nella posa di riferimento:', np.abs(di.qfrc_inverse[ma.dof]).max().round(2),
          'contatti', d.ncon)
    passi_ctrl = 5                                         # controllo a 100 Hz (dt 2 ms)
    t0 = time.time()
    for k in range(int(3.0 / (m.opt.timestep * passi_ctrl))):
        a, err = ma.azione(d)
        d.ctrl[:] = a
        for _ in range(passi_ctrl):
            mujoco.mj_step(m, d)
        if k % 25 == 0:
            print(f't={d.time:.2f}s bacino z={d.xpos[m.body("pelvis").id][2]:.3f} '
                  f'testa z={d.xpos[m.body("head").id][2]:.3f} err coppia={err:.3f} a medio={a.mean():.3f}', flush=True)
    print('tempo', round(time.time() - t0, 1), 's')
