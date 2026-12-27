# Joi 6.9 — le letture dei moduli: per ognuno una regressione logistica a tre modi (chiacchiera, ascolto, conoscenza), una sola per le sette lingue. Addestrate sulla divisione «train» di Persona-Chat, CACTUS e ConvMix, controllate su «val». GPL-3.0.
# Uso: python3 letture_addestra.py cartella uscita.bin
import numpy as np, json, sys
from scipy.optimize import minimize
U = sys.argv[1]; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; MODI = ['chiacchiera', 'ascolto', 'conoscenza']
def carica(s):
    X, Y, L = {0: [], 1: [], 3: [], 4: []}, [], []
    for l in LG:
        C = json.load(open(f'{U}/{s}_{l}.json')); A = np.fromfile(f'{U}/{s}_{l}.let', np.float32).reshape(-1, 244); V = A[:, :192]; G = np.empty_like(V); i = 0
        for c in C:
            for k in range(len(c)): G[i] = V[i] if k == 0 else .7 * G[i - 1] + .3 * V[i]; i += 1
        assert i == len(A); X[0].append(V); X[1].append(G); X[3].append(A[:, 192:232]); X[4].append(A[:, 232:243]); Y += [MODI.index(x['m']) for c in C for x in c]; L += [l] * len(A)
    return {k: np.concatenate(v).astype(np.float64) for k, v in X.items()}, np.array(Y), np.array(L)
def sl(z): z = z - z.max(1, keepdims=True); return z - np.log(np.exp(z).sum(1, keepdims=True))
def logistica(X, y, l2):
    m, s = X.mean(0), X.std(0) + 1e-3; A = np.c_[(X - m) / s, np.ones(len(X))]; Y = np.eye(3)[y]; p = 1 / np.bincount(y); w = p[y] / p[y].sum(); d = A.shape[1]      # i tre modi pesano uguale
    def f(v): W = v.reshape(d, 3); L = sl(A @ W); return -(w[:, None] * Y * L).sum() + l2 * (W[:-1] ** 2).sum(), (A.T @ (w[:, None] * (np.exp(L) - Y)) + 2 * l2 * np.r_[W[:-1], np.zeros((1, 3))]).ravel()
    return m, s, minimize(f, np.zeros(3 * d), jac=True, method='L-BFGS-B', options=dict(maxiter=150)).x.reshape(d, 3)
T, y, _ = carica('train'); V, yv, lv = carica('val'); B = []; Z = np.zeros((len(yv), 3)); acc = lambda z: ' '.join(f'{l} {100*(z[lv==l].argmax(1)==yv[lv==l]).mean():.1f}' for l in LG)
for k, n in ((0, 'attenzione'), (1, 'memoria'), (3, 'emozione'), (4, 'dialogo')):
    b = None
    for l2 in (3e-4, 3e-3): m, s, W = logistica(T[k], y, l2); z = sl(np.c_[(V[k] - m) / s, np.ones(len(yv))] @ W); v = -z[range(len(yv)), yv].mean(); b = (v, l2, m, s, W, z) if b is None or v < b[0] else b
    Z += b[5]; B += [b[2], b[3], b[4].ravel()]; print(f'{n:11s} giuste {100*(b[5].argmax(1)==yv).mean():.1f}% · {acc(b[5])}')
print(f'tutti insieme {100*(Z.argmax(1)==yv).mean():.1f}% · {acc(Z)}'); np.concatenate(B).astype(np.float32).tofile(sys.argv[2])
