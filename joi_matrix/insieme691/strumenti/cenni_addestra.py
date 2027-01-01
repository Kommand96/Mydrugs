# Joi 6.9.1 — quanto una frase dice da sola di che cosa si parla: il riconoscitore dei cenni («sì, posso provarci», «boh»), una regressione logistica sul vettore del codificatore e sulla forma, una sola per sette lingue. Addestrato su «train», controllato su «val». GPL-3.0.
# Uso: python3 cenni_addestra.py cartella uscita.npz
import numpy as np, json, sys
from scipy.optimize import minimize
U = sys.argv[1]; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
def carica(s, nomi):
    X, Y, F, L, Q = [], [], [], [], []
    for l in LG:
        for n in nomi:
            S = [x for c in json.load(open(f'{U}/{n}_{s}_{l}.json' if n else f'{U}/{s}_{l}.json')) for x in c]; A = np.fromfile(f'{U}/{n}_{s}_{l}.let' if n else f'{U}/{s}_{l}.let', np.float32).reshape(-1, 244)
            for x, a in zip(S, A):
                if len(x['q'].split()) <= 12: X.append(np.r_[a[:192], a[232:243]]); Y.append(x['m'] == 'cenno'); F.append(n or 'dialoghi'); L.append(l); Q.append(x['q'])
    return np.array(X, np.float64), np.array(Y), np.array(F), np.array(L), Q
def allena(X, y, w, l2):
    m, s = X.mean(0), X.std(0) + 1e-3; A = np.c_[(X - m) / s, np.ones(len(X))]; w = w / w.sum()
    def f(b): z = A @ b; return (w * (np.logaddexp(0, z) - y * z)).sum() + l2 * (b[:-1] ** 2).sum(), A.T @ (w * (1 / (1 + np.exp(-z)) - y)) + 2 * l2 * np.r_[b[:-1], 0]
    return m, s, minimize(f, np.zeros(A.shape[1]), jac=True, method='L-BFGS-B', options=dict(maxiter=300)).x
dai = lambda M, X: 1 / (1 + np.exp(-(np.c_[(X - M[0]) / M[1], np.ones(len(X))] @ M[2])))
N = ['cenni', 'vario', 'persone', '']; X, y, F, L, _ = carica('train', N); V, yv, Fv, Lv, Qv = carica('val', N)
pesi = lambda y, F: np.where(y, .5 / y.sum(), 0) + sum(np.where((F == f) & ~y, .5 / 3 / max(1, ((F == f) & ~y).sum()), 0) for f in ('vario', 'persone', 'dialoghi'))
for l2 in (1e-4, 1e-3, 1e-2):
    M = allena(X, y, pesi(y, F), l2); p = dai(M, V); print(f'l2 {l2}: cenni visti a .5 {100*(p[yv]>.5).mean():.1f}% · spinta media ai cenni {(1-p[yv]).mean():.3f} · scambiati per cenni a .5:', {f: f'{100*(p[(Fv==f)&~yv]>.5).mean():.1f}%' for f in ('vario', 'persone', 'dialoghi')}, '· per lingua', {l: round(100 * (p[yv & (Lv == l)] > .5).mean()) for l in LG})
M = allena(X, y, pesi(y, F), 1e-3); p = dai(M, V); np.savez(sys.argv[2], m=M[0], s=M[1], w=M[2]); o = np.argsort(-np.where(yv, -1, p))[:24]; print('i più scambiati:', ' · '.join(f'{Qv[i]} ({p[i]:.2f})' for i in o)); o = [i for i in np.argsort(np.where(yv, p, 9))[:12]]; print('i meno visti:', ' · '.join(f'{Qv[i]} ({p[i]:.2f})' for i in o))
