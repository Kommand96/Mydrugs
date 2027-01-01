# Joi MATRIX — movimenti di riferimento per il Computed Muscle Control.
#
# Ogni movimento fissa alcune articolazioni "primarie" in funzione del tempo; una cinematica
# inversa trova la base libera e le articolazioni "di compenso" in modo che
#   - i piedi restino fermi e piatti dove sono nella posa in piedi,
#   - il baricentro cada sopra l'appoggio (o segua lo spostamento richiesto),
# come succede in una persona vera. Le articolazioni dipendenti (rotula, vertebre lombari,
# scapola) seguono i polinomi di MyoSuite. Velocità e accelerazioni si ottengono per
# differenze finite su una traiettoria campionata a 5 ms con profili lisci (C²).
import numpy as np
import mujoco

PIEDI = ('calcn_r', 'calcn_l', 'toes_r', 'toes_l')
# compensi delle gambe sempre disponibili: con il ginocchio di MyoSuite (traslazioni e rotazioni
# accoppiate) i piedi restano piatti e fermi solo se anca e sottoastragalica possono adattarsi
GAMBE = ['ankle_angle_r', 'ankle_angle_l', 'hip_adduction_r', 'hip_adduction_l',
         'hip_rotation_r', 'hip_rotation_l', 'subtalar_angle_r', 'subtalar_angle_l']


def liscio(t, T):
    """0 → 1 → 0 in un periodo T, derivate continue (coseno rialzato)."""
    return 0.5 * (1 - np.cos(2 * np.pi * t / T))


def rampa(t, t0=0.4):
    """entrata morbida nei primi t0 secondi (polinomio di grado 5, minimo jerk)."""
    s = np.clip(t / t0, 0, 1)
    return s ** 3 * (10 - 15 * s + 6 * s * s)


class Cinematica:
    def __init__(self, m):
        self.m = m
        self.d = mujoco.MjData(m)
        self.q0 = m.key_qpos[m.key('in_piedi').id].copy()
        self.dip = [(m.jnt_qposadr[m.eq_obj1id[e]], m.jnt_qposadr[m.eq_obj2id[e]], m.eq_data[e, :5].copy())
                    for e in range(m.neq)
                    if int(m.eq_type[e]) == int(mujoco.mjtEq.mjEQ_JOINT) and m.eq_obj2id[e] >= 0]
        self.adr = {m.joint(j).name: m.jnt_qposadr[j] for j in range(m.njnt)}
        self.rng = {m.joint(j).name: m.jnt_range[j].copy() for j in range(m.njnt) if m.jnt_limited[j]}
        d = self.d
        d.qpos[:] = self.q0
        mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d)
        self.piedi = {b: (d.xpos[m.body(b).id].copy(), d.xquat[m.body(b).id].copy()) for b in PIEDI}
        self.com0 = d.subtree_com[0].copy()

    def dipendenti(self, q):
        for _ in range(3):
            for i1, i2, c in self.dip:
                x = q[i2]
                q[i1] = c[0] + c[1] * x + c[2] * x ** 2 + c[3] * x ** 3 + c[4] * x ** 4
        return q

    def componi(self, base, v, liberi):
        q = base.copy()
        q[:3] += v[:3]
        rq = np.zeros(4); mujoco.mju_axisAngle2Quat(rq, v[3:6] / (np.linalg.norm(v[3:6]) + 1e-12),
                                                    np.linalg.norm(v[3:6]))
        nq = np.zeros(4); mujoco.mju_mulQuat(nq, rq, base[3:7]); q[3:7] = nq / np.linalg.norm(nq)
        for k, n in enumerate(liberi):
            q[self.adr[n]] += v[6 + k]
        return self.dipendenti(q)

    def scarti(self, q, com_xy, peso_com=1.0):
        m, d = self.m, self.d
        d.qpos[:] = q
        mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d)
        r = []
        for b, (p, qu) in self.piedi.items():
            i = m.body(b).id
            r.append(100 * (d.xpos[i] - p))
            if b.startswith('calcn'):
                e = np.zeros(3); mujoco.mju_subQuat(e, d.xquat[i], qu); r.append(30 * e)
        r.append(100 * peso_com * (d.subtree_com[0][:2] - com_xy))
        return np.concatenate(r)

    def risolvi(self, primarie, liberi, com_xy=None, base=None, v0=None, iters=12):
        """primarie: {articolazione: angolo}; liberi: articolazioni di compenso."""
        q = (self.q0 if base is None else base).copy()
        for n, a in primarie.items():
            q[self.adr[n]] = a
        q = self.dipendenti(q)
        com_xy = self.com0[:2] if com_xy is None else com_xy
        nv = 6 + len(liberi)
        v = np.zeros(nv) if v0 is None else v0.copy()
        reg = np.concatenate([np.full(6, 1e-3), np.full(len(liberi), 0.3)])
        margine = np.radians(2)
        lo = np.array([self.rng[n][0] + margine - q[self.adr[n]] if n in self.rng else -np.inf for n in liberi])
        hi = np.array([self.rng[n][1] - margine - q[self.adr[n]] if n in self.rng else np.inf for n in liberi])
        for _ in range(iters):
            r = self.scarti(self.componi(q, v, liberi), com_xy)
            J = np.empty((len(r), nv)); h = 1e-6
            for k in range(nv):
                vk = v.copy(); vk[k] += h
                J[:, k] = (self.scarti(self.componi(q, vk, liberi), com_xy) - r) / h
            # Levenberg–Marquardt con regolarizzazione delle articolazioni di compenso
            A = J.T @ J + np.diag(reg)
            dv = -np.linalg.solve(A, J.T @ r + reg * v)
            v += dv
            v[6:] = np.clip(v[6:], lo, hi)                 # finecorsa (proiezione)
            if np.abs(dv).max() < 1e-7:
                break
        qf = self.componi(q, v, liberi)
        return qf, v, float(np.abs(self.scarti(qf, com_xy)).max())


# ---- libreria dei movimenti ------------------------------------------------------------------
# ogni movimento: funzione (t, parametri) -> (primarie, spostamento del baricentro xy), più le
# articolazioni di compenso. Gli angoli primari sono SCOSTAMENTI dalla posa in piedi.
def _bil(nome, v):
    return {f'{nome}_r': v, f'{nome}_l': v}


MOVIMENTI = {
    'fermo': dict(liberi=[], f=lambda t, p: ({}, (0, 0))),
    'squat': dict(  # ginocchia e anche si flettono insieme, le caviglie e il busto compensano
        liberi=[],
        f=lambda t, p: ({**_bil('knee_angle', p['ampiezza'] * liliscio(t, p)),
                         **_bil('hip_flexion', p['ampiezza'] * liliscio(t, p))}, (0, 0))),
    'inchino': dict(  # inchino dalle anche con un po' di flessione lombare; il bacino arretra
        liberi=['ankle_angle_r', 'ankle_angle_l', 'knee_angle_r', 'knee_angle_l'],
        f=lambda t, p: ({**_bil('hip_flexion', p['ampiezza'] * liliscio(t, p)),
                         'flex_extension': -0.4 * p['ampiezza'] * liliscio(t, p)}, (0, 0))),
    'braccia_avanti': dict(
        liberi=['ankle_angle_r', 'ankle_angle_l'],
        f=lambda t, p: ({**_bil('elv_angle', 1.45 * rampa(t, 1.0)),
                         **_bil('shoulder_elv', p['ampiezza'] * liliscio(t, p))}, (0, 0))),
    'braccia_laterali': dict(
        liberi=['ankle_angle_r', 'ankle_angle_l'],
        f=lambda t, p: ({**_bil('elv_angle', 0.0 * t),
                         **_bil('shoulder_elv', p['ampiezza'] * liliscio(t, p))}, (0, 0))),
    'curl': dict(  # flessione dei gomiti
        liberi=['ankle_angle_r', 'ankle_angle_l'],
        f=lambda t, p: ({**_bil('elbow_flexion', p['ampiezza'] * liliscio(t, p))}, (0, 0))),
    'saluto': dict(  # braccio destro alzato che saluta
        liberi=['ankle_angle_r', 'ankle_angle_l', 'lat_bending'],
        f=lambda t, p: ({'elv_angle_r': 0.6 * rampa(t, 1.2), 'shoulder_elv_r': 2.0 * rampa(t, 1.2),
                         'elbow_flexion_r': 0.9 * rampa(t, 1.2)
                         + p['ampiezza'] * np.sin(2 * np.pi * t / p['periodo']) * rampa(t, 1.2)}, (0, 0))),
    'dondolo': dict(  # spostamento laterale del peso da un piede all'altro
        liberi=['hip_adduction_r', 'hip_adduction_l', 'subtalar_angle_r', 'subtalar_angle_l'],
        f=lambda t, p: ({}, (p['ampiezza'] * np.sin(2 * np.pi * t / p['periodo']) * rampa(t), 0))),
    'torsione': dict(  # rotazione del busto
        liberi=['ankle_angle_r', 'ankle_angle_l', 'hip_rotation_r', 'hip_rotation_l'],
        f=lambda t, p: ({'axial_rotation': p['ampiezza'] * np.sin(2 * np.pi * t / p['periodo']) * rampa(t)},
                        (0, 0))),
}


def liliscio(t, p):
    """ripetizioni lisce del movimento con periodo p['periodo']."""
    return liscio(t, p['periodo'])


def traiettoria(cin, nome, parametri, durata, dt=0.005, combina=None):
    """Campiona il movimento; restituisce (tempi, Q, QD, QDD). combina: altro (nome, parametri)
    sovrapposto (per i movimenti composti del test cieco)."""
    m = cin.m
    mv = MOVIMENTI[nome]
    liberi = list(mv['liberi']) + [n for n in GAMBE if n not in mv['liberi']]
    if combina is not None:
        liberi += [n for n in MOVIMENTI[combina[0]]['liberi'] if n not in liberi]
    T = np.arange(0.0, durata + 1e-9, dt)
    Q = np.empty((len(T), m.nq)); v = None; peggiore = 0.0
    for i, t in enumerate(T):
        prim, dc = mv['f'](t, parametri)
        dc = np.array(dc, float)
        if combina is not None:
            p2, d2 = MOVIMENTI[combina[0]]['f'](t, combina[1])
            prim = {**prim, **p2}; dc = dc + np.array(d2, float)
        prim = {n: cin.q0[cin.adr[n]] + a for n, a in prim.items()}
        Q[i], v, err = cin.risolvi(prim, liberi, cin.com0[:2] + dc, v0=v)
        peggiore = max(peggiore, err)
    QD = np.zeros((len(T), m.nv))
    for i in range(1, len(T) - 1):
        mujoco.mj_differentiatePos(m, QD[i], 2 * dt, Q[i - 1], Q[i + 1])
    QDD = np.zeros_like(QD)
    QDD[1:-1] = (QD[2:] - QD[:-2]) / (2 * dt)
    return T, Q, QD, QDD, peggiore


class Riferimento:
    """rif(t) -> (q, q̇, q̈) interpolato linearmente fra i campioni."""

    def __init__(self, m, T, Q, QD, QDD):
        self.m, self.T, self.Q, self.QD, self.QDD = m, T, Q, QD, QDD
        self.dt = T[1] - T[0]

    def __call__(self, t):
        s = np.clip(t / self.dt, 0, len(self.T) - 1.000001)
        i = int(s); a = s - i
        q = np.empty(self.m.nq)
        q[:] = (1 - a) * self.Q[i] + a * self.Q[i + 1]
        q[3:7] /= np.linalg.norm(q[3:7])
        return q, (1 - a) * self.QD[i] + a * self.QD[i + 1], (1 - a) * self.QDD[i] + a * self.QDD[i + 1]
