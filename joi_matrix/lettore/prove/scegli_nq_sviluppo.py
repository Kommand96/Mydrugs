# Le domande di Natural Questions Open (Google, CC BY-SA 3.0) che non sono in P4: dati di sviluppo, si possono guardare. Uso: python3 scegli_nq_sviluppo.py <validation.parquet> <p4.json> <uscita.jsonl>
import os, sys, json, re, ast
import pyarrow.parquet as pq
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
from caratteristiche import gettoni
src = open(os.path.join(QUI, 'scegli_p4.py'), encoding='utf-8').read(); i = src.index('MESI = '); j = src.index('B = pq.read_table'); exec(src[i:j])      # stesse chiavi di P4
via = {x['q'] for x in json.load(open(sys.argv[2])) if x['f'] == 'nq'}; o = []; B = pq.read_table(sys.argv[1]).to_pylist()
for i, x in enumerate(B):
    if x['question'] in via: continue
    T, N = set(), []
    for a in x['answer']: t, n = chiavi(a); T |= t; N += n
    o.append({'id': f'nqs{i}', 'L': 'en', 'ins': 'nq', 'q': x['question'], 'testi': sorted(T), 'numeri': N})
open(sys.argv[3], 'w').write('\n'.join(json.dumps(x, ensure_ascii=False) for x in o) + '\n'); print(len(via), 'in P4;', len(o), 'di sviluppo')
