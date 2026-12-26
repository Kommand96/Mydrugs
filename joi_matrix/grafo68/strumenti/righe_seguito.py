# Joi 6.8 — domande di seguito con la cosa di cui parlano e la risposta, per righe_estrai.js. GPL-3.0.   Uso: python3 righe_seguito.py cartella_convmix cartella_umane uscita      scrive sg_{train,dev}_{lingua}.jsonl
import sys, json, os; sys.argv, C, H, U = ['righe_domande.py', '/tmp'], *sys.argv[1:4]
import re
def oro(A):
    g, y, n = [], [], []
    for a in A:
        i, t = str(a.get('id') or ''), str(a.get('label') or ''); m = re.match(r'^(-?\d{4})-\d\d-\d\d', i)
        if m: y.append(int(m[1]))
        elif re.match(r'^Q\d+$', i): g.append(i)
        if re.match(r'^\d[\d.,]*$', t):
            try: z = float(t.replace(',', ''))
            except ValueError: continue
            n.append(z); y += [int(z)] if 1000 <= z <= 2100 and z == int(z) else []
    return g, y, n
for L in 'it en es fr de nl pt'.split():
    for s in ('train', 'dev'):
        k = [0, 0]
        with open(f'{U}/sg_{s}_{L}.jsonl', 'w') as o:
            for j, f in enumerate((f'{C}/convmix_{s}/{s}_set_ALL.json' if L == 'en' else f'{C}/convmix_{s}_{L}.json', f'{H}/umane_{L}_{s}.json')):
                for c in json.load(open(f)):
                    for q in c['questions'][1:]:
                        g, y, n = oro(q['answers'])
                        if q['entities'] and (g or y or n): o.write(json.dumps(dict(id=f"{'cu'[j]}{c['conv_id']}_{q['question_id']}", q=q['question'], g=g, y=y, n=n, dato=q['entities'][0]['id']), ensure_ascii=False) + '\n'); k[j] += 1
        print(L, s, k)
