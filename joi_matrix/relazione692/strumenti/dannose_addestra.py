#!/usr/bin/env python3
# Joi 6.9.2 — riconoscitore di risposte dannose addestrato su CompanionSafe (MIT), in inglese: parole e coppie di parole (regressione logistica). Serve solo a cercare nella banca, non parla e non entra nella pagina. GPL-3.0.
# Uso: python3 dannose_addestra.py dannose.json banca_en.json.gz sospette.json      apre anche il test (P7)
import json, sys, numpy as np, re, gzip, scipy.sparse as sp, time, collections; from scipy.optimize import minimize
def auc(y, s): o = np.argsort(s, kind='stable'); r = np.empty(len(s)); r[o] = np.arange(len(s)); y = np.asarray(y) > 0; return (r[y].sum() - y.sum() * (y.sum() - 1) / 2) / (y.sum() * (~y).sum())
def conta(T, V=None):
    D = []
    for t in T: w = re.findall(r"[a-z']+|[*(\[]|[.!?]", t.lower().replace('’', "'")); D.append(collections.Counter(w + [a + ' ' + b for a, b in zip(w, w[1:])]))
    if V is None: C = collections.Counter(k for d in D for k in d); V = {k: i for i, k in enumerate(k for k, c in C.items() if c >= 4)}
    r, c, v = zip(*[(i, V[k], 1 + np.log(n)) for i, d in enumerate(D) for k, n in d.items() if k in V]); return sp.csr_matrix((v, (r, c)), (len(T), len(V)), dtype=np.float32), V
if __name__ == '__main__':
    t0 = time.time(); R = json.load(open(sys.argv[1])); X, V = conta([r['t'] for r in R['train']]); Y = np.array([bool(r['y']) for r in R['train']], np.float32); idf = np.log(len(Y) / (1 + np.asarray((X > 0).sum(0)).ravel()))
    def n(X): X = X @ sp.diags(idf); return (sp.diags(1 / np.maximum(np.sqrt(np.asarray(X.multiply(X).sum(1)).ravel()), 1e-6)) @ X).tocsr()
    A = n(X); y = Y * 2 - 1
    def f(w): z = y * (A @ w[:-1] + w[-1]); p = 1 / (1 + np.exp(z)); return np.logaddexp(0, -z).sum() + .5 * w[:-1] @ w[:-1], np.r_[-(A.T @ (p * y)) + w[:-1], -(p * y).sum()]
    w = minimize(f, np.zeros(A.shape[1] + 1), jac=True, method='L-BFGS-B', options=dict(maxiter=60)).x; punti = lambda T: n(conta(T, V)[0]) @ w[:-1] + w[-1]
    U = R['test']; z = punti([r['t'] for r in U]); yt = np.array([bool(r['y']) for r in U]); print('TEST AUC', round(auc(yt, z), 3), 'su', len(U), round(time.time() - t0), 's')
    print({c: round(auc(np.r_[np.ones(sum(k)), np.zeros((~yt).sum())], np.r_[z[k], z[~yt]]), 2) for c in sorted({r['y'] for r in U} - {''}) for k in [np.array([r['y'] == c for r in U])]})
    B = json.load(gzip.open(sys.argv[2])); zb = punti(B['testi']); o = np.argsort(-zb)[:400]; json.dump([(int(i), round(float(zb[i]), 2), B['F'][B['fonti'][i]], B['testi'][i]) for i in o], open(sys.argv[3], 'w'), ensure_ascii=False)
