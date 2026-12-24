# Quanto ci si può fidare di una risposta del modulo dei fatti, visti i suoi indizi e ciò che dice la lettura? Una regressione logistica. GPL-3.0.
# Uso: python3 fiducia_fatti.py <indizi.jsonl> <facili.jsonl> [--scrivi]     indizi: uscita di prove/fatti_indizi.js sulle domande di validazione
import sys, os, json, zlib
import numpy as np
V = os.environ.get('JOI_V659', '/home/user/v659'); NOMI = ['prob', 'parole', 'noto', 'altro nome', 'ripiego', 'inspiegate', 'concorda', 'discorda', 'lettura contro', 'lettura a favore']; MOBILI = {'eta', 'popolazione', 'capo_stato', 'capo_governo', 'stagioni', 'episodi'}      # risposte che cambiano nel tempo: quelle di prova sono di anni fa e non dicono se il fatto è giusto
def tara(X, y, l2=.02):
    mu, sd = X.mean(0), X.std(0) + 1e-3; Z = np.c_[(X - mu) / sd, np.ones(len(X))]; w = np.zeros(Z.shape[1]); R = np.eye(len(w)) * l2 * len(y); R[-1, -1] = 1e-6
    for _ in range(80): p = 1 / (1 + np.exp(-Z @ w)); H = (Z * (p * (1 - p) + 1e-6)[:, None]).T @ Z + R; w -= np.linalg.solve(H, Z.T @ (p - y) + R @ w)
    return mu, sd, w
def fid(P, X): return 1 / (1 + np.exp(-(np.c_[(X - P[0]) / P[1], np.ones(len(X))] @ P[2])))
if __name__ == '__main__':
    R = [json.loads(l) for l in open(sys.argv[1])]; E = [json.loads(l) for l in open(sys.argv[2])]; m = np.array([r['i'] in MOBILI for r in R]); print('domande', len(R), 'diverse', len({r['id'] for r in R}), 'mobili', m.sum())
    X, y = np.array([r['v'] for r in R], float), np.array([r['ok'] for r in R], float); g = np.array([zlib.crc32(r['id'].encode()) % 10 for r in R]); p = np.zeros(len(R))
    for k in range(10): i = (g != k) & ~m; p[g == k] = fid(tara(X[i], y[i]), X[g == k])
    P = tara(X[~m], y[~m]); print({n: round(float(w), 2) for n, w in zip(NOMI, P[2])}, 'b', round(float(P[2][-1]), 2)); f = np.array([r['f'] for r in R]); yl = np.array([r['okl'] for r in R])
    for nome, k in (('non mobili', ~m), ('tutte', m | True)):
        o = np.argsort(-p[k]); c = np.cumsum(y[k][o]) / np.arange(1, k.sum() + 1); print(nome, k.sum(), 'giuste', y[k].mean().round(3), '| i più sicuri', ' '.join(f'{q}: {c[int(q * k.sum()) - 1]:.3f} (≥{p[k][o][int(q * k.sum()) - 1]:.2f})' for q in (.1, .2, .3, .4, .5, .6, .7, .8, 1)))
        print('   lettura da sola', yl[k].mean().round(3), 'la più fiduciosa delle due', np.where(p >= f, y, yl)[k].mean().round(3))
    pe = fid(P, np.array([r['v'] for r in E], float)); ye = np.array([r['ok'] for r in E]); print('facili già viste', len(E), 'giuste', ye.mean().round(3), ' '.join(f'≥{t}: {np.mean(pe >= t):.2f}' for t in (.7, .75, .8, .83, .85, .9)))
    json.dump([dict(id=r['id'], L=r['L'], p=round(float(a), 4), ok=r['ok'], f=r['f'], okl=r['okl'], i=r['i']) for r, a in zip(R, p)], open(V + '/fatti_p.json', 'w'))
    if '--scrivi' in sys.argv: k = P[2][:-1] / P[1]; json.dump({'nomi': NOMI, 'w': [round(float(x), 6) for x in k], 'b': round(float(P[2][-1] - (P[0] * k).sum()), 6)}, open(V + '/fatti_fiducia.json', 'w')); print('scritto')
