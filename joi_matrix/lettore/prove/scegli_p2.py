# P2: domande umane di prova mai estratte prima. Tolte quelle della V1 e quelle di cui si sono letti gli errori dopo la prova della 6.5.8. Seme fisso, scelte senza guardarle. Uso: python3 scegli_p2.py -> v659/p2.json
import os, sys, json, gzip, pickle, random
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', 'vere', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import domande_vere as Q
from caratteristiche import gettoni
P = 'test'; g = random.Random(6591); MK = {}
for l in gzip.open(os.path.join(Q.V, 'mkqa', 'mkqa.jsonl.gz')): x = json.loads(l); MK[f"mk{x['example_id']}"] = x['answers']
R = [d for d in (json.loads(l) for l in open(os.path.join(Q.V, 'legate.jsonl'))) if d['p'] == P and any(r[0] in ('entity', 'date', 'number', 'number_with_unit', 'numerical') and r[1] is not None for r in d['ris'])]
LETTI = {x[2] for v in json.load(open(os.path.join(Q.V, 'fatti_test_vedi.json'))).values() for x in v}; VISTE = {d['id'] for d in json.load(open(os.path.join(Q.V, 'v1_test.json')))}
R = [d for d in R if d['id'] not in VISTE and not any(x in LETTI for x in d['q'].values())]; print('rimaste', len(R))
a, b = [d for d in R if d['f'] == 'mkqa'], [d for d in R if d['f'] == 'mintaka']; g.shuffle(a); g.shuffle(b); o = []
for L in Q.LG:
    nm = pickle.load(open(os.path.join(Q.W, f'nomi_{L}.pkl'), 'rb')); aa = [d for d in a if d['q'].get(L)][:60 if L != 'nl' else 120]; bb = [d for d in b if d['q'].get(L)][:60 if L != 'nl' else 0]
    for d in aa + bb:
        T, N = set(), []
        for r in d['ris']:
            if r[0] == 'entity' and r[1]:
                T |= {' '.join(gettoni(nm['lab'].get(r[1]) or ''))} | {k for k, z in (nm['k'].get(r[1]) or {}).items() if len(k) > 2}
            elif r[0] == 'date': T.add(str(r[1])[:4])
            elif r[1] is not None:
                try: N.append(float(str(r[1]).split()[0]))
                except ValueError: pass
        if d['f'] == 'mkqa':
            for r in MK[d['id']][L]: T |= {' '.join(gettoni(x)) for x in [r.get('text') or ''] + (r.get('aliases') or [])}
        T.discard('')
        if T or N: o.append({'id': d['id'], 'L': L, 'f': d['f'], 'q': d['q'][L], 'testi': sorted(T), 'numeri': N})
json.dump(o, open('/home/user/v659/p2.json', 'w'), ensure_ascii=False); print(len(o))
