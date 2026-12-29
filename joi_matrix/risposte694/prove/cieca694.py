#!/usr/bin/env python3
# Joi 6.9.4 — confronto alla cieca con la 6.9.3 sulle stesse conversazioni (PROTOCOLLO.md). GPL-3.0.
# Uso: cieca694.py foglio c_693.json c_694.json foglio.txt chiave.json [seme]
#      cieca694.py conta chiave.json voti.txt      voti.txt: «numero votoX votoY» con le lettere P (parla come una persona) e F (fatto inventato) attaccate al voto: «12 0PF 2»
import sys, json, random, re, collections
if sys.argv[1] == 'foglio':
    A, B = [[(c['nome'], x) for c in json.load(open(f))['R'] for x in c['passi'] if 'q' in x] for f in sys.argv[2:4]]; r = random.Random(int(sys.argv[6]) if len(sys.argv) > 6 else 694); assert len(A) == len(B); K = {}; ult = None
    with open(sys.argv[4], 'w') as f:
        for i, ((n, a), (_, b)) in enumerate(zip(A, B)):
            assert a['q'] == b['q']; g = r.random() < .5; ra, rb = a['r'][0], b['r'][0]; K[i] = dict(nome=n, X='694' if g else '693', uguale=ra == rb, q=a['q'], r693=ra, r694=rb, ramo=b['ramo']); X, Y = (rb, ra) if g else (ra, rb)
            f.write((f'\n## {n}\n' if n != ult else '') + f"{i} > {a['q']}\n" + (f"    = {X[:260]}\n" if ra == rb else f"    X {X[:260]}\n    Y {Y[:260]}\n")); ult = n
    json.dump(K, open(sys.argv[5], 'w'), ensure_ascii=False, indent=0); print(len(A), 'turni,', sum(k['uguale'] for k in K.values()), 'uguali')
else:
    K = json.load(open(sys.argv[2])); S = {'693': [], '694': []}; G = collections.defaultdict(list); segni = {'693': collections.Counter(), '694': collections.Counter()}
    for riga in open(sys.argv[3]):
        if not riga.strip() or riga[0] == '#': continue
        i, *V = riga.split(); k = K[i]; V = V * 2 if len(V) == 1 else V; a, b = (V[1], V[0]) if k['X'] == '694' else V
        for v, z in (('693', a), ('694', b)): S[v].append(int(z[0])); segni[v].update(z[1:]); segni[v]['P o F'] += len(z) > 1
        G[k['nome']].append(int(b[0]) - int(a[0]))
    assert len(S['693']) == len(K), (len(S['693']), len(K)); r = random.Random(1); C = list(G.values()); B = sorted(sum(map(sum, z)) / sum(map(len, z)) for z in ([r.choice(C) for _ in C] for _ in range(5000)))
    for v, s in S.items(): print('6.9.' + v[-1], 'media', round(sum(s) / len(s), 3), '· buone', s.count(2), 'passabili', s.count(1), 'fuori posto', s.count(0), 'su', len(s), '· segni', dict(segni[v]))
    d = sum(C, []); print('differenza', round(sum(d) / len(d), 3), 'intervallo 95% sulle conversazioni', [round(B[125], 3), round(B[4874], 3)], '· meglio', sum(x > 0 for x in d), 'peggio', sum(x < 0 for x in d)); print({k: round(sum(v) / len(v), 2) for k, v in G.items()})
