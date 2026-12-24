# P3: domande umane di prova mai usate, tutte diverse, ognuna in una sola lingua. A differenza di P2 non si toglie nulla oltre a P1 e P2: chi ha un fatto della 6.5.8 resta (segnato «fatto», e «letta» se ne ho letto l'errore nella 6.5.8).
# Seme fisso, scelte senza guardarle. Uso: python3 scegli_p3.py [quante di Mintaka] -> v659/p3.json
import os, sys, json, gzip, pickle, random, collections
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', 'vere', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import domande_vere as Q
from caratteristiche import gettoni
NM = int(sys.argv[1]) if len(sys.argv) > 1 else 850; g = random.Random(6593); MK = {}
for l in gzip.open(os.path.join(Q.V, 'mkqa', 'mkqa.jsonl.gz')): x = json.loads(l); MK[f"mk{x['example_id']}"] = x['answers']
via = {d['id'] for f in (os.path.join(Q.V, 'v1_test.json'), '/home/user/v659/p2.json') for d in json.load(open(f))}
R = [d for d in (json.loads(l) for l in open(os.path.join(Q.V, 'legate.jsonl'))) if d['p'] == 'test' and d['id'] not in via and any(r[0] in ('entity', 'date', 'number', 'number_with_unit', 'numerical') and r[1] is not None for r in d['ris'])]
righe = [x for v in json.load(open(os.path.join(Q.V, 'fatti_test_vedi.json'))).values() for x in v]; FA, LE = {x[2] for x in righe}, {x[2] for x in righe if not x[0]}; nomi = {L: pickle.load(open(os.path.join(Q.W, f'nomi_{L}.pkl'), 'rb')) for L in Q.LG}
o = []; giro = collections.Counter()
for f, n in (('mkqa', 10**9), ('mintaka', NM)):
    A = [d for d in R if d['f'] == f]; g.shuffle(A); k = 0
    for d in A:
        if k >= n: break
        L = min((x for x in Q.LG if d['q'].get(x)), key=lambda x: (giro[f, x], g.random())); T, N = set(), []; nm = nomi[L]        # la lingua meno usata finora, così sono pari
        for r in d['ris']:
            if r[0] == 'entity' and r[1]: T |= {' '.join(gettoni(nm['lab'].get(r[1]) or ''))} | {q for q, z in (nm['k'].get(r[1]) or {}).items() if len(q) > 2}
            elif r[0] == 'date': T.add(str(r[1])[:4])
            elif r[1] is not None:
                try: N.append(float(str(r[1]).split()[0]))
                except ValueError: pass
        if f == 'mkqa':
            for r in MK[d['id']][L]: T |= {' '.join(gettoni(x)) for x in [r.get('text') or ''] + (r.get('aliases') or [])}
        T.discard('')
        if not (T or N): continue
        giro[f, L] += 1; k += 1; o.append({'id': d['id'], 'L': L, 'f': f, 'q': d['q'][L], 'testi': sorted(T), 'numeri': N, 'fatto': int(any(q in FA for q in d['q'].values())), 'letta': int(any(q in LE for q in d['q'].values()))})
json.dump(o, open('/home/user/v659/p3.json', 'w'), ensure_ascii=False); print(len(o), dict(giro), 'con fatto', sum(x['fatto'] for x in o), 'lette', sum(x['letta'] for x in o), 'diverse', len({x['id'] for x in o}))
