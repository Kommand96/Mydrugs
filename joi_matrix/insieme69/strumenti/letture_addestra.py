# Joi 6.9 — le letture dei moduli: per ognuno una regressione logistica a tre modi (chiacchiera, ascolto, conoscenza), una sola per le sette lingue. Addestrate sulla divisione «train» di Persona-Chat, CACTUS e ConvMix, controllate su «val», più le frasi brevi e varie di vario_dati.py (senza, imparavano lo stile delle raccolte). GPL-3.0.
# Uso: python3 letture_addestra.py cartella uscita.bin
import numpy as np, json, sys
from scipy.optimize import minimize
U = sys.argv[1]; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; MODI = ['chiacchiera', 'ascolto', 'conoscenza']
SOGLIA = json.load(open('/home/user/psico/esportato/rapporto.json'))['soglia_disagio']      # la soglia del disagio della 6.5.6, per lingua
def carica(s):
    X, Y, L = {0: [], 1: [], 3: [], 4: []}, [], []
    for l in LG:
        C = json.load(open(f'{U}/{s}_{l}.json')); A = np.fromfile(f'{U}/{s}_{l}.let', np.float32).reshape(-1, 244); V = A[:, :192]; G = np.empty_like(V); i = 0
        for c in C:
            for k in range(len(c)): G[i] = V[i] if k == 0 else .7 * G[i - 1] + .3 * V[i]; i += 1
        assert i == len(A); X[0].append(V); X[1].append(G); lg = lambda p: np.log((p + .01) / (1.01 - p)) / 2; g = SOGLIA[l]; X[3].append(np.c_[A[:, 192:232], np.maximum(0, lg(A[:, 243]) - lg(g)), A[:, 243] >= g]); X[4].append(A[:, 232:243]); Y += [MODI.index(x['m']) for c in C for x in c]; L += [l] * len(A)
    return {k: np.concatenate(v).astype(np.float64) for k, v in X.items()}, np.array(Y), np.array(L)
def sl(z): z = z - z.max(1, keepdims=True); return z - np.log(np.exp(z).sum(1, keepdims=True))
def logistica(X, y, l2, peso=1):
    m, s = X.mean(0), X.std(0) + 1e-3; A = np.c_[(X - m) / s, np.ones(len(X))]; Y = np.eye(3)[y]; p = 1 / np.bincount(y); w = p[y] * peso; w = w / w.sum(); d = A.shape[1]      # i tre modi pesano uguale
    def f(v): W = v.reshape(d, 3); L = sl(A @ W); return -(w[:, None] * Y * L).sum() + l2 * (W[:-1] ** 2).sum(), (A.T @ (w[:, None] * (np.exp(L) - Y)) + 2 * l2 * np.r_[W[:-1], np.zeros((1, 3))]).ravel()
    return m, s, minimize(f, np.zeros(3 * d), jac=True, method='L-BFGS-B', options=dict(maxiter=150)).x.reshape(d, 3)
def unisci(*n): P = [carica(x) for x in n]; return {k: np.concatenate([p[0][k] for p in P]) for k in P[0][0]}, *[np.concatenate([p[i] for p in P]) for i in (1, 2)], np.concatenate([np.full(len(p[1]), i) for i, p in enumerate(P)])
T, y, _, ft = unisci('train', 'vario_train'); V, yv, lv, fv = unisci('val', 'vario_val'); B = []; Zs = []; acc = lambda z: ' '.join(f'{l} {100*(z[lv==l].argmax(1)==yv[lv==l]).mean():.1f}' for l in LG) + ' | dialoghi %.1f varie %.1f' % tuple(100*(z[fv==i].argmax(1)==yv[fv==i]).mean() for i in (0, 1))
for k, n in ((0, 'attenzione'), (1, 'memoria'), (3, 'emozione'), (4, 'dialogo')):
    b = None
    for l2 in (3e-4, 3e-3): m, s, W = logistica(T[k], y, l2, np.where(ft == 1, 2., 1.)); z = sl(np.c_[(V[k] - m) / s, np.ones(len(yv))] @ W); v = -z[range(len(yv)), yv].mean(); b = (v, l2, m, s, W, z) if b is None or v < b[0] else b
    Zs.append(b[5]); B += [b[2], b[3], b[4]]; print(f'{n:11s} giuste {100*(b[5].argmax(1)==yv).mean():.1f}% · {acc(b[5])}')
w = np.where(fv == 1, .5 / (fv == 1).mean(), .5 / (fv == 0).mean()); w = w / w.sum()      # quanto contare ogni modulo: quattro numeri, sulla validazione
def f(a): L = sl(sum(x * z for x, z in zip(a, Zs))); return -(w * L[range(len(yv)), yv]).sum()
a = minimize(f, np.ones(4) * .5, method='L-BFGS-B', bounds=[(0, 3)] * 4).x; print('peso dei moduli', a.round(2)); a = a / a.mean(); Z = sum(x * z for x, z in zip(a, Zs))
for i in range(4): B[3 * i + 2] = (B[3 * i + 2] * a[i]).ravel()
print(f'tutti insieme {100*(Z.argmax(1)==yv).mean():.1f}% · {acc(Z)}'); np.concatenate(B).astype(np.float32).tofile(sys.argv[2])

for i, n in enumerate(('dialoghi', 'varie')):
    k = fv == i; print(n, 'confusione (righe: vero; colonne: letto)'); print(np.array([[int(((yv == a) & k & (Z.argmax(1) == b)).sum()) for b in range(3)] for a in range(3)]))
