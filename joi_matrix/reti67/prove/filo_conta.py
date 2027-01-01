# conta gli esiti di filo_capo.js: python3 filo_conta.py uscita*.jsonl. GPL-3.0.
import sys, json, collections, math
R = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
for L in sorted({r['L'] for r in R}) + ['tutte']:
    X = [r for r in R if L in (r['L'], 'tutte')]; n = len(X); print(f'{L:6s} {n:5d} domande di seguito · giuste:', ' '.join(f"{k} {100 * sum(r[k]['ok'] for r in X) / n:5.1f}%" for k in ('prima', 'regola', 'filo', 'tetto')), '· risponde:', ' '.join(f"{k} {100 * sum(bool(r[k]['a']) for r in X) / n:4.0f}%" for k in ('prima', 'regola', 'filo', 'tetto')))
for a, b in (('prima', 'filo'), ('regola', 'filo')):
    g = sum(r[b]['ok'] > r[a]['ok'] for r in R); p = sum(r[b]['ok'] < r[a]['ok'] for r in R); m = g + p; print(f'{b} contro {a}: {g} guadagnate, {p} perse, p = {min(1, 2 * sum(math.comb(m, k) for k in range(max(g, p), m + 1)) / 2 ** m) if m else 1:.2g}')
