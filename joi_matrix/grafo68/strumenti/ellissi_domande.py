# Joi 6.8 — domande umane di MKQA e Mintaka (addestramento) con la risposta e le cose nominate, per ellissi.js. GPL-3.0.   Uso: python3 ellissi_domande.py cartella_righe uscita      legge tv_{train,dev}_{lingua}.jsonl
import sys, json, gzip
A, U = sys.argv[1:3]; M = {'mi' + x['id']: x for s in ('train', 'dev') for x in json.load(open(f'/home/user/vere/mintaka/{s}.json'))}; K = {}
for l in gzip.open('/home/user/vere/mkqa/mkqa.jsonl.gz', 'rt'): x = json.loads(l); K['mk' + str(x['example_id'])] = x['answers']
def risp(i, L):
    if i[:2] == 'mk': return ', '.join(str(y.get('text') or '') for y in K[i].get(L) or [])[:200]
    v = M[i]['answer'].get('answer') or []; return ', '.join(str((y.get('label') or {}).get(L) or (y.get('label') or {}).get('en') or '') if isinstance(y, dict) else str(y) for y in v)
for L in 'it en es fr de nl pt'.split():
    for s in ('train', 'dev'):
        with open(f'{U}/um_{s}_{L}.jsonl', 'w') as o:
            for l in open(f'{A}/tv_{s}_{L}.jsonl'):
                d = json.loads(l); d['a'] = risp(d['id'], L); d['e'] = [e['name'] for e in M[d['id']]['questionEntity'] if str(e.get('name', '')).startswith('Q')] if d['id'][:2] == 'mi' else []; o.write(json.dumps(d, ensure_ascii=False) + '\n')
