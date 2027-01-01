# Dinamica fra moduli — da ogni modulo una probabilità dei tre modi (chiacchiera, ascolto, conoscenza): quattro regressioni logistiche addestrate su taratura, più quella che li mette insieme (sulle probabilità fuori campione). GPL-3.0.   Uso: python3 letture690.py cartella
import numpy as np, json, sys, glob
from scipy.optimize import minimize
U = sys.argv[1]; MODI = ['chiacchiera', 'ascolto', 'conoscenza']; PEZZI = [('comprensione', 0, 192), ('contesto', 192, 576), ('emozione', 576, 604), ('forma', 604, 614)]; Q = dict(taratura=60, scelta=40, cieca=103)
def carica(n, l): X = np.concatenate([np.fromfile(f'{U}/{n}_{l}.{p}.bin', np.float32) for p in range(3)]).reshape(-1, 614).astype(float); C = json.load(open(f'{U}/{n}_{l}.json'))[:Q[n]]; return X, np.array([MODI.index(x['m']) for c in C for x in c]), np.array([i for i, c in enumerate(C) for _ in c]), C
def softlog(z): z = z - z.max(1, keepdims=True); return z - np.log(np.exp(z).sum(1, keepdims=True))
def logistica(X, y, l2):
    m, s = X.mean(0), X.std(0) + 1e-6; A = np.c_[(X - m) / s, np.ones(len(X))]; Y = np.eye(3)[y]; d = A.shape[1]
    def f(w): W = w.reshape(d, 3); L = softlog(A @ W); return -(Y * L).sum() / len(y) + l2 * (W[:-1] ** 2).sum(), (A.T @ (np.exp(L) - Y) / len(y) + 2 * l2 * np.r_[W[:-1], np.zeros((1, 3))]).ravel()
    w = minimize(f, np.zeros(3 * d), jac=True, method='L-BFGS-B', options=dict(maxiter=200)).x.reshape(d, 3); return lambda Z: softlog(np.c_[(Z - m) / s, np.ones(len(Z))] @ w)
for l in ('it', 'en'):
    T, y, c, _ = carica('taratura', l); f5 = c % 5; F = []; O = np.zeros((len(y), 12))
    for k, (n, a, z) in enumerate(PEZZI):
        b = None
        for l2 in (1e-4, 1e-3, 1e-2):
            P = np.zeros((len(y), 3))
            for f in range(5): P[f5 == f] = logistica(T[f5 != f, a:z], y[f5 != f], l2)(T[f5 == f, a:z])
            v = -P[range(len(y)), y].mean(); b = (v, l2, P) if b is None or v < b[0] else b
        O[:, 3 * k:3 * k + 3] = b[2]; F.append(logistica(T[:, a:z], y, b[1])); print(l, n, 'fuori campione: giuste %.1f%%, l2 %g' % (100 * (b[2].argmax(1) == y).mean(), b[1]))
    G = logistica(O, y, 1e-4); acc = 100 * (G(O).argmax(1) == y).mean(); print(l, 'insieme %.1f%%' % acc); t = {}
    for n in ('scelta', 'cieca'):
        X, yy, cc, C = carica(n, l); Z = np.concatenate([g(X[:, a:z]) for g, (_, a, z) in zip(F, PEZZI)], 1); t[n] = [dict(y=yy[cc == i].tolist(), z=np.round(Z[cc == i], 4).tolist(), g=np.round(G(Z)[cc == i], 4).tolist()) for i in range(len(C))]
    C = json.load(open(f'{U}/taratura_{l}.json')); D = [[], [], []]; S = np.zeros((3, 3))      # durate dei tratti e passaggi, da tutta la taratura
    for x in C:
        u = [(MODI.index(k[0]), sum(1 for _ in g)) for k, g in __import__('itertools').groupby(x, key=lambda q: (q['m'], q['d']))]
        for i, (m, n) in enumerate(u): D[m].append(n); S[u[i - 1][0], m] += i > 0
    json.dump(dict(**t, durate=D, passaggi=S.tolist(), prior=np.bincount(y, minlength=3).tolist()), open(f'{U}/letture_{l}.json', 'w'))
