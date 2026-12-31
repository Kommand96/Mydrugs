#!/usr/bin/env python3
# Protocollo B1: la rete già scritta nel file, su movimenti con semi ≥ 9000 mai usati.  python3 verifica_modello.py <previsione697.bin> <esperienze…>
import sys, os, struct, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import impara_modello as I
b = open(sys.argv[1], 'rb').read(); _, K, H, NU = struct.unpack('<4i', b[:16]); w = np.frombuffer(b, 'f4', offset=16); p = 0; g = np.random.default_rng(1)
def prendi(*f):
    global p; n = int(np.prod(f)); a = w[p:p + n].reshape(f).astype('f8'); p += n; return a
R = I.leggi(sys.argv[2:], 9000, 10 ** 9); print(len(R), 'movimenti di verifica, semi', int(R[:, 0].min()), '…', int(R[:, 0].max()))
for tipo in (0, 1):
    n = int(prendi(1)[0]); mx, sx, my, sy = prendi(n), prendi(n), prendi(NU), prendi(NU); d = R[R[:, 2] == tipo]; X = (I.ingressi(d)[tipo] - mx) / sx; Y = I.bersagli(d); Z = []
    for k in range(K):
        A, a, B, c, C, e = prendi(H, n), prendi(H), prendi(H, H), prendi(H), prendi(NU, H), prendi(NU); z = np.tanh(np.tanh(X @ A.T + a) @ B.T + c) @ C.T + e; z[:, 1:] = z[:, 1:] * sy[1:] + my[1:]; Z.append(z)
    if not len(d): continue      # nel file c'è solo l'altro tipo di movimenti
    Z = np.mean(Z, 0); I.misura(['pose', 'camminate'][tipo], Z, Y, d); v = Y[:, 0] < .5; S = np.unique(d[:, 0]); G = {s: np.where(d[:, 0] == s)[0] for s in S}; Q = []
    for _ in range(1000):      # intervalli: si ricampionano le sessioni, non i movimenti
        i = np.concatenate([G[s] for s in g.choice(S, len(S))]); u = i[v[i]]; Q.append([I.auc(Z[i, 0], Y[i, 0]), I.r2(np.exp(Z[u, 4]), np.exp(Y[u, 4])), I.r2(np.exp(Z[u, 3]), np.exp(Y[u, 3])), I.r2(Z[u, 4], Y[u, 4]), I.r2(Z[u, 3], Y[u, 3])])
    lo, hi = np.nanpercentile(Q, [2.5, 97.5], axis=0); pt = [I.auc(Z[:, 0], Y[:, 0]), I.r2(np.exp(Z[v, 4]), np.exp(Y[v, 4])), I.r2(np.exp(Z[v, 3]), np.exp(Y[v, 3])), I.r2(Z[v, 4], Y[v, 4]), I.r2(Z[v, 3], Y[v, 3])]
    print('   ' + ' · '.join(f'{a} {x:.2f} [{l:.2f}, {h:.2f}]' for a, x, l, h in zip(['caduta (area)', 'energia R²', 'errore R²', 'energia R² in log', 'errore R² in log'], pt, lo, hi)))
