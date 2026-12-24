"""Taratura (semi 1-3): varianza della lettura dei fatti registrati per carico basso e rumore r; rumore dei non registrati.
Uso: python taratura_varianze.py <libhrr.so> > taratura_varianze.json"""
import ctypes as C, numpy as np, sys, json
L = C.CDLL(sys.argv[1]); D = 1024; fp = C.POINTER(C.c_float)
for n, rt, at in [('hrr_init', C.c_int, [C.c_double, C.c_double]), ('hrr_semi', C.POINTER(C.c_uint32), []), ('hrr_buf', fp, [C.c_int]),
                  ('hrr_fatto', None, [C.c_int, fp]), ('hrr_scrivi', C.c_double, [fp, C.c_double, C.c_double]),
                  ('hrr_ampiezza', C.c_double, [C.c_int, fp]), ('hrr_rumore', C.c_double, [C.c_int])]:
    f = getattr(L, n); f.restype = rt; f.argtypes = at
S = L.hrr_semi(); B = L.hrr_buf(0)
def vett(t):
    for i, s in enumerate(t): S[2*i] = int(s) & 0xffffffff; S[2*i+1] = int(s) >> 32
    L.hrr_fatto(len(t), B); return np.ctypeslib.as_array(B, (D,)).copy()
out = []
for r in [0.02, 0.05, 0.1, 0.25]:
    for seme in [1, 2, 3]:
        rng = np.random.default_rng(seme); L.hrr_init(1.0, r)
        semi = rng.integers(1, 2**63, (160, 3)); y = rng.choice([-1., 1., 0.], 160, p=[.3, .6, .1])
        H = [vett(t) for t in semi]
        for i in range(160):
            np.ctypeslib.as_array(B, (D,))[:] = H[i]; L.hrr_scrivi(B, y[i], 1.0)
            if (i + 1) % 16 == 0:
                a = []
                for j in range(i + 1): np.ctypeslib.as_array(B, (D,))[:] = H[j]; a.append(L.hrr_ampiezza(0, B))
                res = np.array(a) - y[:i + 1]
                out.append(dict(r=r, seme=seme, n=i + 1, rumore=L.hrr_rumore(0), media_res=float(res.mean()), var_res=float((res ** 2).mean()),
                                pendenza=float(np.polyfit(y[:i + 1], a, 1)[0])))
print(json.dumps(out))
