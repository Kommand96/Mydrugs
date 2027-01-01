"""Verifica di joi_hrr.c contro un riferimento numpy (float64) indipendente.
Uso: python prova_riferimento.py <libhrr.so>"""
import ctypes as C, numpy as np, sys, json
L = C.CDLL(sys.argv[1]); D = 1024
fp = C.POINTER(C.c_float)
for n, rt, at in [('hrr_init', C.c_int, [C.c_double, C.c_double]), ('hrr_buf', fp, [C.c_int]), ('hrr_semi', C.POINTER(C.c_uint32), []),
                  ('hrr_fatto', None, [C.c_int, fp]), ('hrr_scrivi', C.c_double, [fp, C.c_double, C.c_double]),
                  ('hrr_ptr_m', fp, []), ('hrr_ampiezza', C.c_double, [C.c_int, fp]), ('hrr_slega', None, [C.c_int, C.c_int, fp]),
                  ('hrr_punteggi', None, [fp, C.c_int, fp]), ('hrr_varianza', C.c_double, [fp]), ('hrr_chiudi', C.c_int, []),
                  ('hrr_sonno', C.c_int, [C.c_double, C.POINTER(C.c_double), C.c_int, C.POINTER(C.c_double)]), ('hrr_rimuovi', C.c_int, [fp, C.c_double, C.c_double])]:
    f = getattr(L, n); f.restype = rt; f.argtypes = at
L.hrr_init(1.0, 0.05)
S = L.hrr_semi()
def vett(semi):
    for i, s in enumerate(semi): S[2*i] = s & 0xffffffff; S[2*i+1] = s >> 32
    b = L.hrr_buf(0); L.hrr_fatto(len(semi), b); return np.ctypeslib.as_array(b, (D,)).astype(np.float64).copy()
rng = np.random.default_rng(7); res = {}
a, bb, c = [int(x) for x in rng.integers(1, 2**63, 3)]
va, vb, vc = vett([a]), vett([bb]), vett([c]); vabc = vett([a, bb, c])
conv = np.fft.irfft(np.fft.rfft(va) * np.fft.rfft(vb) * np.fft.rfft(vc), n=D)
res['norma_atomo'] = float(np.linalg.norm(va)); res['modulo_spettro_max_dev'] = float(np.abs(np.abs(np.fft.rfft(va)) - 1).max())
res['legame_vs_convoluzione_numpy_max_err'] = float(np.abs(vabc - conv).max())
# scritture: confronto con la soluzione esatta numpy (forma d'informazione in float64)
n = 900; semi = rng.integers(1, 2**63, (n, 3)); y = rng.choice([-1., 1., 0.], n, p=[.45, .45, .1]); w = rng.uniform(.5, 2, n)
H = np.array([vett([int(s) for s in t]) for t in semi])
buf = (C.c_float * D)()
for i in range(n):
    np.ctypeslib.as_array(buf)[:] = H[i]; L.hrr_scrivi(buf, y[i], w[i])
m_c = np.ctypeslib.as_array(L.hrr_ptr_m(), (D,)).astype(np.float64)
Lam = np.eye(D) + (H.T * w) @ H / 0.05; m_np = np.linalg.solve(Lam, H.T @ (w * y) / 0.05)
res['media_vs_numpy_max_err'] = float(np.abs(m_c - m_np).max()); res['media_norma'] = float(np.linalg.norm(m_np))
amp = H @ m_c; res['errori_segno_fatti_vero_falso'] = int((np.sign(amp[y != 0]) != y[y != 0]).sum()); res['max_err_ampiezza'] = float(np.abs(amp - y).max())
np.ctypeslib.as_array(buf)[:] = H[0]; v_c = L.hrr_varianza(buf); v_np = H[0] @ np.linalg.solve(Lam, H[0])
res['varianza_vs_numpy_rel_err'] = float(abs(v_c - v_np) / v_np)
# rimozione esatta di 100 osservazioni (correzioni): confronto con la soluzione numpy senza di esse
via = rng.choice(n, 100, replace=False); ok = 0
for i in via:
    np.ctypeslib.as_array(buf)[:] = H[i]; ok += L.hrr_rimuovi(buf, y[i], w[i]) == 0
tiene = np.setdiff1d(np.arange(n), via)
Lam2 = np.eye(D) + (H[tiene].T * w[tiene]) @ H[tiene] / 0.05; m2 = np.linalg.solve(Lam2, H[tiene].T @ (w[tiene] * y[tiene]) / 0.05)
res['rimozioni_riuscite'] = int(ok); res['media_dopo_rimozioni_vs_numpy_max_err'] = float(np.abs(np.ctypeslib.as_array(L.hrr_ptr_m(), (D,)) - m2).max())
for i in via:   # si rimettono, per il resto della prova
    np.ctypeslib.as_array(buf)[:] = H[i]; L.hrr_scrivi(buf, y[i], w[i])
# slegamento + punteggi == ampiezza diretta
s0 = [int(x) for x in semi[5]]
for i, s in enumerate(s0[:2]): S[2*i] = s & 0xffffffff; S[2*i+1] = s >> 32
u = (C.c_float * D)(); L.hrr_slega(0, 2, u)
S[0] = s0[2] & 0xffffffff; S[1] = s0[2] >> 32
o = (C.c_float * 1)(); L.hrr_punteggi(u, 1, o)
res['punteggio_slegato_vs_ampiezza_err'] = float(abs(o[0] - amp[5]))
# sonno: evidenza contro numpy (gamma = 1)
rg = (C.c_double * 3)(0.01, 0.05, 0.25); out = (C.c_double * 5)()
best = L.hrr_sonno(1.0, rg, 3, out)
ev_np = []
for r in [0.01, 0.05, 0.25]:
    K = r * np.diag(1 / w) + H @ H.T   # covarianza marginale di y (alpha = 1)
    s, ld = np.linalg.slogdet(K)
    ev_np.append(float(-0.5 * y @ np.linalg.solve(K, y) - 0.5 * ld - 0.5 * n * np.log(2 * np.pi)))
# la formula in C omette ½Σlog w (costante in r): confronto delle differenze
dc = [out[2 + i] - out[2] for i in range(3)]; dn = [e - ev_np[0] for e in ev_np]
res['evidenze_differenze_C'] = dc; res['evidenze_differenze_numpy'] = dn; res['r_scelto'] = out[0]; res['deriva_online'] = out[1]
print(json.dumps(res, indent=1))
