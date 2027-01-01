"""Taratura (semi 1-3) delle varianze di lettura: fatto registrato (a - y) e non registrato (a), per carico n/D.
Uso: python taratura_letture.py <libhrr.so> > taratura_letture.json"""
import ctypes as C, numpy as np, sys, json
L = C.CDLL(sys.argv[1]); D = 1024; fp = C.POINTER(C.c_float)
for n, rt, at in [('hrr_init', C.c_int, [C.c_double, C.c_double]), ('hrr_semi', C.POINTER(C.c_uint32), []), ('hrr_buf', fp, [C.c_int]),
                  ('hrr_fatto', None, [C.c_int, fp]), ('hrr_scrivi', C.c_double, [fp, C.c_double, C.c_double]),
                  ('hrr_ampiezza', C.c_double, [C.c_int, fp]), ('hrr_rumore', C.c_double, [C.c_int]), ('hrr_capacita_media', C.c_double, [])]:
    f = getattr(L, n); f.restype = rt; f.argtypes = at
S = L.hrr_semi(); B = L.hrr_buf(0)
def vett(t):
    for i, s in enumerate(t): S[2*i] = int(s) & 0xffffffff; S[2*i+1] = int(s) >> 32
    L.hrr_fatto(len(t), B); return np.ctypeslib.as_array(B, (D,)).copy()
righe = []
for seme in [1, 2, 3]:
    rng = np.random.default_rng(seme); L.hrr_init(1.0, 0.05)
    semi = rng.integers(1, 2**63, (1000, 3)); y = rng.choice([-1., 1., 0.], 1000, p=[.4, .4, .2]); w = rng.choice([1.0, 1.0, 0.5, 2.0], 1000)
    estranei = rng.integers(1, 2**63, (300, 3))
    H = [vett(t) for t in semi]; HE = [vett(t) for t in estranei]
    for i in range(1000):
        np.ctypeslib.as_array(B, (D,))[:] = H[i]; L.hrr_scrivi(B, y[i], w[i])
        if (i + 1) % 100 == 0:
            a = []
            for j in range(i + 1): np.ctypeslib.as_array(B, (D,))[:] = H[j]; a.append(L.hrr_ampiezza(0, B))
            e = []
            for j in range(300): np.ctypeslib.as_array(B, (D,))[:] = HE[j]; e.append(L.hrr_ampiezza(0, B))
            a = np.array(a); e = np.array(e); res = a - y[:i + 1]
            righe.append(dict(seme=seme, n=i + 1, carico=(i + 1) / D, var_registrato=float(res.var()), var_registrato_p99=float(np.quantile(np.abs(res), .99)),
                              var_estraneo=float(e.var()), rumore_teorico=L.hrr_rumore(0), capacita_media=L.hrr_capacita_media()))
print(json.dumps(righe))
