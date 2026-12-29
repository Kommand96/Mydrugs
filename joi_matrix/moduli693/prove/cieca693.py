#!/usr/bin/env python3
# Confronto alla cieca 6.9.2 / 6.9.3 sulle stesse conversazioni: mescola le due versioni (foglio) e poi conta i voti. GPL-3.0.
# Uso: cieca693.py foglio r692.json r693.json foglio.txt chiave.json [seme]      un turno per volta: la risposta di base di ognuna; i messaggi in più dei moduli a parte, perché svelano la versione
#      cieca693.py conta chiave.json voti.json                                   voti: {"0": [voto X, voto Y], …} da 0 (fuori tema) a 2 (adatta)
import sys, json, random
if sys.argv[1] == 'foglio':
    A, B = json.load(open(sys.argv[2]))['R'], json.load(open(sys.argv[3]))['R']; r = random.Random(int(sys.argv[6]) if len(sys.argv) > 6 else 693); B = [(c['nome'], x) for c in B for x in c['passi'] if 'q' in x]; assert len(A) == len(B); K, uguali = {}, 0
    with open(sys.argv[4], 'w') as f:
        for i, (a, (n, b)) in enumerate(zip(A, B)):
            assert a['q'] == b['q']; ra, rb = a['r'], b['r'][0]; g = r.random() < .5; K[i] = dict(nome=n, X='693' if g else '692', uguale=ra == rb, extra=b['r'][1:], q=a['q']); uguali += ra == rb; X, Y = (rb, ra) if g else (ra, rb)
            f.write(f"{i} [{n}] {a['q']}\n" + (f"    = {X}\n" if ra == rb else f"    X {X}\n    Y {Y}\n"))
    json.dump(K, open(sys.argv[5], 'w'), ensure_ascii=False, indent=0); print(len(A), 'turni,', uguali, 'uguali,', sum(len(k['extra']) for k in K.values()), 'messaggi in più')
else:
    K, V = json.load(open(sys.argv[2])), json.load(open(sys.argv[3])); S = {'692': [], '693': []}
    for i, (x, y) in V.items(): k = K[i]; S[k['X']].append(x); S['692' if k['X'] == '693' else '693'].append(y)
    d = [b - a for a, b in zip(S['692'], S['693'])]; r = random.Random(1); B = sorted(sum(r.choice(d) for _ in d) / len(d) for _ in range(5000))
    for v, s in S.items(): print(v, 'media', round(sum(s) / len(s), 3), 'adatte', sum(x == 2 for x in s), 'fuori tema', sum(x == 0 for x in s), 'su', len(s))
    print('differenza 6.9.3 − 6.9.2', round(sum(d) / len(d), 3), 'intervallo 95%', [round(B[125], 3), round(B[4874], 3)], 'meglio', sum(x > 0 for x in d), 'peggio', sum(x < 0 for x in d))
