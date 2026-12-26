# conta gli esiti di grafo_capo.js. GPL-3.0.   Uso: python3 grafo_conta.py uscita*
import sys, json, numpy as np
R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
def riga(X):
    n = len(X); o = f'{n:6d}'
    for k in ('seg', 'int'):
        ok = np.array([bool(x[k] and x[k]['ok']) for x in X]); sv = np.array([bool(x[k] and x[k]['sev']) for x in X]); p = np.array([x[k]['p'] if x[k] else 0 for x in X]); i = np.argsort(-p); pr = np.cumsum(ok[i]) / np.arange(1, n + 1); q = max([j + 1 for j in range(n) if pr[j] >= .7], default=0)
        o += f" | {k} giuste {100*ok.mean():5.1f}% severe {100*sv.mean():5.1f}% · con p≥.5: {100*(p>=.5).mean():4.0f}% di cui giuste {100*ok[p>=.5].mean() if (p>=.5).any() else 0:4.0f}% · a precisione 70: {100*q/n:4.0f}%"
    r = [x['ref'] for x in X if x['ref'] is not None]; return o + f" | fatti {100*np.mean([x['fs'][1] for x in X]):4.1f}/{100*np.mean([x['fi'][1] for x in X]):4.1f}% | cosa giusta {100*np.mean(r) if r else 0:3.0f}% lasciate {100*np.mean([x['ref'] is None for x in X]):3.0f}%"
for L in sorted({x['L'] for x in R}): print(L, riga([x for x in R if x['L'] == L]))
print('==', riga(R))
