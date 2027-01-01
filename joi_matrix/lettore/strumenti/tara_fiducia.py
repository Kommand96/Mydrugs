# Tara la fiducia di Joi: probabilità che la risposta letta sia giusta. Impara sulla metà «t» della validazione, controlla sulla metà «c» (domande diverse). GPL-3.0.
# Uso: python3 tara_fiducia.py <valutate.jsonl> [<non di fatti.jsonl>]  -> v659/pagina/taratura.json.gz
import sys, os, json, gzip, collections
import numpy as np
V = os.environ.get('JOI_V659', '/home/user/v659'); NOMI = ['prob', 'margine', 'campata', 'brano', 'quanti', 'scheda', 'coseno', 'posto', 'fatto', 'lung']
def impara(X, y, w, l2=.02, giri=400):
    mu, sd = X.mean(0), X.std(0) + 1e-6; Z = np.c_[(X - mu) / sd, np.ones(len(X))]; b = np.zeros(Z.shape[1])
    for _ in range(giri):                                                 # Newton: pochi parametri, converge subito
        p = 1 / (1 + np.exp(-Z @ b)); g = Z.T @ (w * (p - y)) + l2 * len(y) * np.r_[b[:-1], 0]; H = (Z * (w * p * (1 - p))[:, None]).T @ Z + np.diag(np.r_[np.full(len(b) - 1, l2 * len(y)), 1e-6]); d = np.linalg.solve(H, g); b -= d
        if np.abs(d).max() < 1e-7: break
    return mu, sd, b
prob = lambda X, m: 1 / (1 + np.exp(-(np.c_[(X - m[0]) / m[1], np.ones(len(X))] @ m[2])))
def fasce(p, y, dove=(.05, .1, .2, .3, .5, .7, 1)):
    o = np.argsort(-p); return [(q, round(float(y[o[:max(1, int(len(o) * q))]].mean()), 3), round(float(p[o[max(1, int(len(o) * q)) - 1]]), 3)) for q in dove]
if __name__ == '__main__':
    R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]; S = [r for r in R if r['v'] and all(np.isfinite(r['v']))]; X = np.array([r['v'] for r in S]); y = np.array([bool(r['g'][0]['ok']) for r in S], float); t = np.array([r['m'] == 't' for r in S]); f = np.array([r['f'] for r in S]); L = np.array([r['L'] for r in S])
    m = impara(X[t], y[t], np.ones(t.sum())); p = prob(X, m); print('domande', len(R), 'con risposta', len(S), 'giuste', round(y.mean(), 3)); print('pesi', dict(zip(NOMI + ['b'], m[2].round(2).tolist())))
    for n, k in (('tara', t), ('controllo', ~t)): print(n, k.sum(), fasce(p[k], y[k]))
    for x in sorted(set(f)): print(x, fasce(p[~t & (f == x)], y[~t & (f == x)]))
    for x in sorted(set(L)): print(x, round(y[L == x].mean(), 3), fasce(p[~t & (L == x)], y[~t & (L == x)], (.1, .2, .4)))
    o = np.argsort(-p[t]); cu = np.cumsum(y[t][o]) / np.arange(1, t.sum() + 1); k = np.flatnonzero((cu >= .92) & (np.arange(len(cu)) >= 30)); so = float(p[t][o][k[-1]]) if len(k) else 1.; c = ~t & (p >= so); print('soglia sicura', round(so, 3), 'in taratura', round(float((p[t] >= so).mean()), 3), 'delle domande; controllo: precisione', round(float(y[c].mean()), 3) if c.any() else None, 'su', int(c.sum()), 'di', int((~t).sum()))
    json.dump({'w': m[2][:-1].tolist(), 'b': float(m[2][-1]), 'mu': m[0].tolist(), 'sd': m[1].tolist(), 'sicura': so, 'tace': .2}, gzip.open(os.path.join(V, 'pagina', 'taratura.json.gz'), 'wt'))
