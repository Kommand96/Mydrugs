# Tutte le domande di VALIDAZIONE (MKQA e Mintaka) in ogni lingua, nel formato delle prove finali e con la stessa regola. GPL-3.0.  Uso: python3 scegli_val.py -> v659/val_tutte.json
# metà «t» (per tarare) e metà «c» (per controllare): divise per domanda, così la stessa domanda in due lingue sta sempre dalla stessa parte
import os, sys, json, gzip, pickle, zlib, collections
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', x, 'strumenti') for x in ('vere', 'sft')]
import domande_vere as Q
from caratteristiche import gettoni
V = os.environ.get('JOI_V659', '/home/user/v659'); MK = {}
for l in gzip.open(os.path.join(Q.V, 'mkqa', 'mkqa.jsonl.gz')): x = json.loads(l); MK[f"mk{x['example_id']}"] = x['answers']
R = [d for d in (json.loads(l) for l in open(os.path.join(Q.V, 'legate.jsonl'))) if d['p'] == 'val' and any(r[0] in ('entity', 'date', 'number', 'number_with_unit', 'numerical') and r[1] is not None for r in d['ris'])]; o = []
for L in Q.LG:
    nm = pickle.load(open(os.path.join(Q.W, f'nomi_{L}.pkl'), 'rb'))
    for d in R:
        if not d['q'].get(L): continue
        T, N = set(), []
        for r in d['ris']:
            if r[0] == 'entity' and r[1]: T |= {' '.join(gettoni(nm['lab'].get(r[1]) or ''))} | {k for k, z in (nm['k'].get(r[1]) or {}).items() if len(k) > 2}
            elif r[0] == 'date': T.add(str(r[1])[:4])
            elif r[1] is not None:
                try: N.append(float(str(r[1]).split()[0]))
                except ValueError: pass
        if d['f'] == 'mkqa':
            for r in MK[d['id']][L]: T |= {' '.join(gettoni(x)) for x in [r.get('text') or ''] + (r.get('aliases') or [])}
        T.discard('')
        if T or N: o.append({'id': d['id'], 'L': L, 'f': d['f'], 'm': 'tc'[zlib.crc32(d['id'].encode()) & 1], 'q': d['q'][L], 'testi': sorted(T), 'numeri': N})
json.dump(o, open(os.path.join(V, 'val_tutte.json'), 'w'), ensure_ascii=False); print(len(o), collections.Counter((x['L'], x['f'], x['m']) for x in o))
# controllo: le domande in comune con v1_val.json devono avere le stesse risposte accettate
a = {(x['id'], x['L']): x for x in o}; b = json.load(open(os.path.join(Q.V, 'v1_val.json'))); print('uguali a v1_val', sum(a.get((x['id'], x['L']), {}).get('testi') == x['testi'] and a[x['id'], x['L']]['numeri'] == x['numeri'] for x in b), 'su', len(b))
