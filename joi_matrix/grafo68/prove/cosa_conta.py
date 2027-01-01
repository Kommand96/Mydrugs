# Joi 6.8 — la domanda completata nomina la cosa giusta? 6.7 e 6.8 appaiate, intervalli per ricampionamento delle conversazioni. GPL-3.0.   Uso: python3 cosa_conta.py 'uscite 6.8*' 'uscite 6.7*'
import sys, json, glob, random, collections
leggi = lambda g: {(x['id'], x['L']): x for f in glob.glob(g) for x in map(json.loads, open(f))}; A, B = leggi(sys.argv[1]), leggi(sys.argv[2]); random.seed(1); norma = lambda t: t.strip().rstrip('?').strip().lower()
for g in sorted({x['gruppo'] for x in A.values()}):
    U = collections.defaultdict(list)
    for k, x in A.items():
        if x['gruppo'] == g and k in B and 'cosa' in x: U[k[0].split('-')[0] + k[1]].append((x['cosa'], B[k]['cosa'], int(norma(x['t']) != norma(x['q'])), int(norma(B[k]['t']) != norma(x['q']))))
    K = list(U); R = [y for k in K for y in U[k]]; n = len(R); D = []
    for _ in range(2000): S = [y for k in random.choices(K, k=len(K)) for y in U[k]]; D.append(100 * sum(y[0] - y[1] for y in S) / len(S))
    D.sort(); m = lambda i: 100 * sum(y[i] for y in R) / n; print(f"{g}: {n} domande in {len(K)} conversazioni · nomina la cosa giusta {m(1):.1f}% → {m(0):.1f}% ({m(0)-m(1):+.1f} [{D[50]:+.1f}, {D[1949]:+.1f}]) · domande cambiate {m(3):.1f}% → {m(2):.1f}%")
