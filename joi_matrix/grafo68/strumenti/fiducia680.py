# Joi 6.8 — quanto fidarsi della riga del grafo, e quando preferirla ai fatti e alla lettura: regressione logistica con validazione incrociata per domanda (le sette lingue della stessa domanda stanno insieme). GPL-3.0.
# Uso: python3 fiducia680.py uscita.json insieme1.jsonl …
import sys, json, zlib, numpy as np, collections
OUT = sys.argv[1]; R = [json.loads(l) for f in sys.argv[2:] for l in open(f)]; lo = lambda p: float(np.log(np.clip(p, .003, .997) / (1 - np.clip(p, .003, .997))))
NOMI = ['lo_p', 'p', 'nessuna', 'seguito', 'lo_v1', 'uno', 'log_nv', 'tutti', 'log_p_p2', 'letto', 'f_letto', 'd_accordo', 'accordo_f', 'contro_f', 'vicino', 'fatti_si', 'fatti_no_f', 'sa', 'co', 'noto']
def indizi(x):
    """gli stessi, nello stesso ordine, di js/grafo680.js: fiducia()"""
    g = x['grafo']; fl = x['meta']['l'] or 0; ff = x['meta']['f'] or 0; ac = g['ac'] + [0] * 3; return [lo(g['p']), g['p'], g['n'], g['s'], float(np.log(max(g['v1'], .01))) if g['nv'] > 1 else 0, float(g['nv'] == 1), float(np.log1p(min(80, g['nv']))), float(g['nv'] <= 3), float(np.log((g['p'] + 1e-4) / (g['p2'] + 1e-4))), float(bool(fl)), fl, float(ac[0] == 1), fl * (ac[0] == 1), fl * (ac[0] == -1), float(ac[0] != 1 and 1 in ac[1:3]), float(g['af'] == 1), ff * (g['af'] == -1), x['sa'], x['co'], g['no'] / 57]
X = [x for x in R if x['grafo']]; V = np.array([indizi(x) for x in X]); Y = np.array([x['grafo']['ok'][1] for x in X], float); rel = collections.Counter(x['grafo']['r'] for x in X); RL = [r for r, n in rel.most_common(60) if n >= 25]; O = np.array([[float(x['grafo']['r'] == r) for r in RL] for x in X]); W = np.array([{'umane': 1., 'ellissi': 2., 'convmix': 2.}[x['gruppo']] for x in X])
grp = np.array([zlib.crc32(x['id'].split('@')[0].split('-')[0 if x['gruppo'] == 'convmix' else -1].encode()) % 5 for x in X])
def adatta(V, O, Y, W, l1=1., l2=6.):
    mu, sd = V.mean(0), V.std(0) + 1e-6; A = np.concatenate([np.ones((len(V), 1)), (V - mu) / sd, O], 1); P = np.concatenate([[1e-3], np.full(V.shape[1], l1), np.full(O.shape[1], l2)]); w = np.zeros(A.shape[1])
    for _ in range(30): p = 1 / (1 + np.exp(-A @ w)); g = A.T @ (W * (p - Y)) + P * w; H = (A * (W * p * (1 - p) + 1e-6)[:, None]).T @ A + np.diag(P); d = np.linalg.solve(H, g); w -= d
    return mu, sd, w
def usa(m, V, O): mu, sd, w = m; return 1 / (1 + np.exp(-(np.concatenate([np.ones((len(V), 1)), (V - mu) / sd, O], 1) @ w)))
P = np.zeros(len(X))
for k in range(5): m = adatta(V[grp != k], O[grp != k], Y[grp != k], W[grp != k]); P[grp == k] = usa(m, V[grp == k], O[grp == k])
print(len(R), 'domande', len(X), 'con una riga', len(RL), 'relazioni; taratura (attesa / vera):', [(round(float(P[s].mean()), 2), round(float(Y[s].mean()), 2), int(s.sum())) for a, b in ((0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, .85), (.85, 1.01)) for s in [(P >= a) & (P < b)] if s.any()])
pos = {id(x): i for i, x in enumerate(X)}
def esito(XX, tace, marg=0):
    o = collections.Counter()
    for x in XX:
        f = x['fine']; pf = f['f'] if f else 0; i = pos.get(id(x)); pg = P[i] if i is not None else 0; o['n'] += 1; o['prima'] += bool(f and f['ok'][1]); o['prima_l'] += bool(f and f['ok'][0]); o['prima_no'] += bool(f and not f['ok'][0]); s = x['grafo'] if pg >= tace and pg > pf + marg else f; o['dopo'] += bool(s and s['ok'][1]); o['dopo_l'] += bool(s and s['ok'][0]); o['dopo_no'] += bool(s and not s['ok'][0]); o['cambia'] += s is not f; o['persa'] += bool(s is not f and f and f['ok'][1] and not s['ok'][1]); o['presa'] += bool(s is not f and s['ok'][1] and not (f and f['ok'][1]))
    n = o['n']; return f"{n:5d} · prima severe {100*o['prima']/n:5.1f}% larghe {100*o['prima_l']/n:5.1f}% sbagliate {100*o['prima_no']/n:5.1f}% → dopo severe {100*o['dopo']/n:5.1f}% larghe {100*o['dopo_l']/n:5.1f}% sbagliate {100*o['dopo_no']/n:5.1f}% · cambiate {o['cambia']} (prese {o['presa']}, perse {o['persa']})"
for g in ('umane', 'ellissi', 'convmix'):
    XX = [x for x in R if x['gruppo'] == g]
    if XX: [print(g, 'da', t, esito(XX, t)) for t in (.1, .2, .3)]
u = np.argsort(-P); pr = np.cumsum(Y[u]) / np.arange(1, len(u) + 1); print('sicura (precisione ≥ 90%): soglia', [round(float(P[u[max(np.nonzero(pr >= z)[0], default=0)]]), 3) for z in (.9, .85, .8)], 'domande', [int(max(np.nonzero(pr >= z)[0], default=-1) + 1) for z in (.9, .85, .8)])
m = adatta(V, O, Y, W); mu, sd, w = m; b = float(w[0] - (w[1:1 + len(mu)] * mu / sd).sum()); K = dict(nomi=NOMI, b=round(b, 5), w=[round(float(x), 5) for x in w[1:1 + len(mu)] / sd], rel={str(r): round(float(x), 4) for r, x in zip(RL, w[1 + len(mu):])}); json.dump(K, open(OUT, 'w')); print({n: round(float(x), 2) for n, x in zip(NOMI, w[1:1 + len(mu)])})
