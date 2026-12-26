# Joi 6.8 — confronto appaiato 6.7 / 6.8 con intervalli per ricampionamento (le unità sono le conversazioni). GPL-3.0.   Uso: python3 cieca_conta.py 'uscite 6.8*' ['uscite 6.7*']
import sys, json, glob, random, collections
A = {(x['id'], x['L']): x for f in glob.glob(sys.argv[1]) for x in map(json.loads, open(f))}; B = {(x['id'], x['L']): x for f in glob.glob(sys.argv[2]) for x in map(json.loads, open(f))} if len(sys.argv) > 2 else {}
R = [(k, x['ora'], B[k]['ora'] if k in B else x.get('senza'), x, B.get(k)) for k, x in A.items() if k in B or 'senza' in x]; random.seed(1)
def riga(n, R):
    m = len(R); f = lambda v, j: 100 * sum(x[v]['ok'][j] for x in R) / m; e = lambda v: 100 * sum(x[v]['liv'] != 'tace' and not x[v]['ok'][0] for x in R) / m; s = lambda v: [x[v]['ok'][0] for x in R if x[v]['liv'] == 'sicura']; U = collections.defaultdict(list)
    for x in R: U[x[0][0].split('@')[0].rsplit('-', 1)[0] if '@' in x[0][0] else x[0][0]].append(x)
    K = list(U); D = []
    for _ in range(2000): S = [y for k in random.choices(K, k=len(K)) for y in U[k]]; D.append(100 * sum(y[1]['ok'][0] - y[2]['ok'][0] for y in S) / len(S))
    D.sort(); g = sum(x[1]['ok'][0] > x[2]['ok'][0] for x in R); p = sum(x[1]['ok'][0] < x[2]['ok'][0] for x in R); a, b = s(1), s(2)
    print(f"{n:14s} {m:5d} · giuste {f(2,0):5.1f}% → {f(1,0):5.1f}% (severe {f(2,1):4.1f} → {f(1,1):4.1f}) · differenza {f(1,0)-f(2,0):+.1f} [{D[50]:+.1f}, {D[1949]:+.1f}] · guadagnate {g} perse {p} · risposte sbagliate {e(2):4.1f}% → {e(1):4.1f}% · sicure {len(b)} ({100*sum(b)/max(1,len(b)):.0f}% giuste) → {len(a)} ({100*sum(a)/max(1,len(a)):.0f}%)")
for g in sorted({x[3]['gruppo'] for x in R}):
    X = [x for x in R if x[3]['gruppo'] == g]; riga(g, X)
    for l in sorted({x[0][1] for x in X}): riga('   ' + l, [x for x in X if x[0][1] == l])
    c = [(x[3]['cosa'], x[4]['cosa']) for x in X if x[4] and 'cosa' in x[3]]; c and print(f"   la domanda completata nomina la cosa giusta: {100*sum(b for _, b in c)/len(c):.1f}% → {100*sum(a for a, _ in c)/len(c):.1f}%")
