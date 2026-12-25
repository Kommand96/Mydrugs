# P5: domande umane di prova mai usate. 600 di Mintaka (CC BY 4.0; parte di prova, tolte P1, P2, P3 e P4), ognuna in una sola lingua, e 300 di Natural Questions Open (Google, CC BY-SA 3.0; parte di validazione), solo in inglese,
# tolte le 300 di P4 e le 124 che avevano tarato la fiducia dei fatti (quasi tutte quelle a cui rispondono i fatti: le 300 sono quindi un po' più difficili della media). Come lettore/prove/scegli_p4.py, altro seme, scelte senza guardarle.
# Uso: python3 scegli_p5.py <validation.parquet di nq_open> -> v660/p5.json
import os, sys, json, gzip, pickle, random, collections, re
import pyarrow.parquet as pq
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', 'vere', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import domande_vere as Q
from caratteristiche import gettoni
NM, NQ = 600, 300; g = random.Random(6605); V = '/home/user/v659'; via = {d['id'] for f in (os.path.join(Q.V, 'v1_test.json'), V + '/p2.json', V + '/p3.json', V + '/p4.json') for d in json.load(open(f))}
R = [d for d in (json.loads(l) for l in open(os.path.join(Q.V, 'legate.jsonl'))) if d['p'] == 'test' and d['f'] == 'mintaka' and d['id'] not in via and any(r[0] in ('entity', 'date', 'number', 'number_with_unit', 'numerical') and r[1] is not None for r in d['ris'])]
nomi = {L: pickle.load(open(os.path.join(Q.W, f'nomi_{L}.pkl'), 'rb')) for L in Q.LG}; o = []; giro = collections.Counter(); g.shuffle(R); k = 0
for d in R:
    if k >= NM: break
    L = min((x for x in Q.LG if d['q'].get(x)), key=lambda x: (giro[x], g.random())); T, N = set(), []; nm = nomi[L]
    for r in d['ris']:
        if r[0] == 'entity' and r[1]: T |= {' '.join(gettoni(nm['lab'].get(r[1]) or ''))} | {q for q, z in (nm['k'].get(r[1]) or {}).items() if len(q) > 2}
        elif r[0] == 'date': T.add(str(r[1])[:4])
        elif r[1] is not None:
            try: N.append(float(str(r[1]).split()[0]))
            except ValueError: pass
    T.discard('')
    if not (T or N): continue
    giro[L] += 1; k += 1; o.append({'id': d['id'], 'L': L, 'f': 'mintaka', 'q': d['q'][L], 'testi': sorted(T), 'numeri': N})
# Natural Questions Open: le risposte sono pezzi di testo. Le date valgono nei due ordini, i numeri scritti in cifre o in lettere fino a venti valgono come numeri
MESI = 'january february march april may june july august september october november december'.split(); LET = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
def chiavi(a):
    a = re.sub(r'\s*\([^)]*\)|\bUTC\b', ' ', a).strip(); w = gettoni(a); T, N = {' '.join(w)}, []; s = ' '.join(w); T.add(re.sub(r'^(the|a|an) ', '', s))
    m = re.search(r'\b(\d{1,2}) (%s) (\d{4})\b' % '|'.join(MESI), s) or re.search(r'\b(%s) (\d{1,2}) (\d{4})\b' % '|'.join(MESI), s)
    if m: x = m.groups(); gg, me, an = (x[0], x[1], x[2]) if x[0].isdigit() else (x[1], x[0], x[2]); T |= {f'{gg} {me} {an}', f'{me} {gg} {an}'}
    if re.fullmatch(r'\$?\s*[\d,]+(\.\d+)?', a) and not re.fullmatch(r'1\d{3}|20\d{2}', a): N.append(float(re.sub(r'[^\d.]', '', a)))
    if s in LET: N.append(float(LET[s])); T.add(str(LET[s]))
    return {t for t in T if t}, N
usate = {d['q'] for d in json.load(open(V + '/p4.json'))} | {d['q'] for d in (json.loads(l) for l in open(V + '/bis/buone3.jsonl')) if d['ins'] == 'nq'}
B = [x for x in pq.read_table(sys.argv[1]).to_pylist() if x['question'] not in usate]; g.shuffle(B)
for i, x in enumerate(B[:NQ]):
    T, N = set(), []
    for a in x['answer']: t, n = chiavi(a); T |= t; N += n
    o.append({'id': f'nqc{i}', 'L': 'en', 'f': 'nq', 'q': x['question'], 'testi': sorted(T), 'numeri': N})
json.dump(o, open('/home/user/v660/p5.json', 'w'), ensure_ascii=False); print(len(o), dict(giro), 'nq', sum(x['f'] == 'nq' for x in o), 'diverse', len({x['id'] for x in o}), 'Mintaka ancora da parte', len(R) - k, 'NQ ancora da parte', len(B) - NQ)
