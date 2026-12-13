# Joi MATRIX — riflessi spinali da stiramento (fusi neuromuscolari, fibre Ia e II).
#
# Ogni muscolo riceve un'eccitazione in più quando è più lungo, o si allunga più in fretta,
# di quanto prevede il movimento voluto:
#     r_i = max(0, k_l · Δl_i / L0_i + k_v · Δv_i / L0_i)
# Δl e Δv sono gli scarti dalla lunghezza e dalla velocità che il muscolo avrebbe nella posa di
# riferimento (la "soglia" del riflesso è fissata dal comando discendente, come nel modello λ di
# Feldman). L0 è la lunghezza ottimale delle fibre. Il riflesso usa lo stato di `ritardo` secondi
# prima (anello spinale breve: circa 20-30 ms negli arti inferiori).
#
# Sulla traiettoria voluta gli scarti sono ~0 e il riflesso tace; quando il corpo se ne allontana,
# i muscoli stirati si contraggono e lo riportano indietro. È una retroazione esatta e veloce che la
# rete motoria non deve più imparare: le resta la parte anticipatoria del comando.
from collections import deque

import numpy as np
import mujoco


class Riflessi:
    def __init__(self, m, muscoli, k_l=2.0, k_v=0.1, ritardo=0.02):
        self.m, self.mus = m, np.asarray(muscoli)
        self.k_l, self.k_v = k_l, k_v
        lr = m.actuator_lengthrange[self.mus]
        rng = m.actuator_gainprm[self.mus, :2]
        self.L0 = (lr[:, 1] - lr[:, 0]) / (rng[:, 1] - rng[:, 0])      # lunghezza ottimale (unità di lunghezza dell'attuatore)
        self.n_rit = max(0, int(round(ritardo / m.opt.timestep)))
        self.coda = deque(maxlen=self.n_rit + 1)
        self.dr = mujoco.MjData(m)
        self.l_ref = None; self.v_ref = None
        self.ultimo = np.zeros(len(self.mus))

    def azzera(self):
        self.coda.clear()

    def riferimento(self, q_rif, qd_rif):
        """lunghezze e velocità dei muscoli nella posa voluta (chiamare ad ogni passo di controllo)."""
        dr = self.dr
        dr.qpos[:] = q_rif; dr.qvel[:] = qd_rif
        mujoco.mj_kinematics(self.m, dr); mujoco.mj_comPos(self.m, dr)
        mujoco.mj_tendon(self.m, dr); mujoco.mj_transmission(self.m, dr)
        self.l_ref = dr.actuator_length[self.mus].copy()
        R = np.zeros((self.m.nu, self.m.nv))
        mujoco.mju_sparse2dense(R, dr.actuator_moment, dr.moment_rownnz, dr.moment_rowadr, dr.moment_colind)
        self.v_ref = R[self.mus] @ qd_rif

    def osserva(self, d):
        """registra lo stato dei fusi (chiamare ad ogni passo di fisica, prima di mj_step)."""
        self.coda.append((d.actuator_length[self.mus].copy(), d.actuator_velocity[self.mus].copy()))

    def eccitazione(self):
        if self.l_ref is None or not self.coda:
            return np.zeros(len(self.mus))
        l, v = self.coda[0]                      # lo stato più vecchio: ritardo dell'anello spinale
        s = self.k_l * (l - self.l_ref) / self.L0 + self.k_v * (v - self.v_ref) / self.L0
        self.ultimo = np.clip(s, 0.0, 1.0)
        return self.ultimo
