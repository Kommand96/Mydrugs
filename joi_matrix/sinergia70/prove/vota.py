#!/usr/bin/env python3
# Foglio per il voto alla cieca: A e B in ordine casuale, chiave a parte. GPL-3.0.   Uso: vota.py foglio 700.json 692.json foglio.txt chiave.json | vota.py conta voti.txt chiave.json
import sys, json, random
if sys.argv[1] == 'foglio':
    X, Y = (json.load(open(f))['R'] for f in sys.argv[2:4]); r = random.Random(77); K = []; o = open(sys.argv[4], 'w')
    for i, (x, y) in enumerate(zip(X, Y)):
        assert x['q'] == y['q']; giro = r.random() < .5; a, b = (y, x) if giro else (x, y); u = x['r'] == y['r']; K.append(dict(i=i, A='692' if giro else '700', B='700' if giro else '692', uguali=u, L=x['L'], f=x['f']))
        t = ' '.join(x['q'].split())[:230]; o.write(f"{i} [{x['L']}] {t}\n   {'=' if u else 'A'} {' '.join(a['r'].split())[:230]}\n" + ('' if u else f"   B {' '.join(b['r'].split())[:230]}\n"))
    json.dump(K, open(sys.argv[5], 'w')); print(len(K), 'uguali', sum(k['uguali'] for k in K))
else:
    K = json.load(open(sys.argv[3])); V = {int(p[0]): p[1] for p in (l.split() for l in open(sys.argv[2]) if l.strip())}; R = dict(v700=[], v692=[]); T = []
    for k in K:
        v = V[k['i']]; a, b = int(v[0]), int(v[-1]); x, y = (a, b) if k['A'] == '700' else (b, a); R['v700'].append(x); R['v692'].append(y); T.append((k, x, y))
    m = lambda z: sum(z) / len(z); riga = lambda n, z: print(f"{n:16s} n {len(z):3d}  7.0 media {m([x for _, x, _ in z]):.2f} fuori {m([x == 0 for _, x, _ in z]):.0%} adatte {m([x == 2 for _, x, _ in z]):.0%}   6.9.2 media {m([y for _, _, y in z]):.2f} fuori {m([y == 0 for _, _, y in z]):.0%} adatte {m([y == 2 for _, _, y in z]):.0%}   meglio {sum(x > y for _, x, y in z)} peggio {sum(x < y for _, x, y in z)}")
    riga('tutti', T); riga('diverse', [t for t in T if not t[0]['uguali']]); [riga(L, [t for t in T if t[0]['L'] == L]) for L in ('it', 'en', 'es', 'fr', 'de', 'nl', 'pt')]; [riga(f, [t for t in T if t[0]['f'] == f]) for f in ('wild', 'msc')]
    r = random.Random(1); B = sorted(m([(lambda t: t[1] - t[2])(r.choice(T)) for _ in T]) for _ in range(4000)); print('differenza', round(m([x - y for _, x, y in T]), 3), 'intervallo 95%', round(B[100], 3), round(B[3899], 3))
