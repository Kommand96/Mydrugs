# V1: domande di persone vere (parti di prova di MKQA e Mintaka) da porre alla pagina, con le risposte accettate in ogni lingua. Scelte a caso (seme fisso), senza guardarle. Uso: python3 scegli_v1.py [val] -> vere/v1.json
import os, sys, json, gzip, pickle, random
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import domande_vere as Q
from caratteristiche import gettoni
P = sys.argv[1] if len(sys.argv) > 1 else 'test'; g = random.Random(6581); MK = {}
for l in gzip.open(os.path.join(Q.V, 'mkqa', 'mkqa.jsonl.gz')): x = json.loads(l); MK[f"mk{x['example_id']}"] = x['answers']
R = [d for d in (json.loads(l) for l in open(os.path.join(Q.V, 'legate.jsonl'))) if d['p'] == P and any(r[0] in ('entity', 'date', 'number', 'number_with_unit', 'numerical') and r[1] is not None for r in d['ris'])]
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
json.dump(o, open(os.path.join(Q.V, f'v1_{P}.json'), 'w'), ensure_ascii=False); print(len(o), o[0], o[-1])
