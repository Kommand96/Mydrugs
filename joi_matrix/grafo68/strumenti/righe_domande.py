# Joi 6.8 — domande intere con la risposta, per righe_estrai.js: ConvMix (CC BY 4.0, anche tradotto), Mintaka (CC BY 4.0) e MKQA (CC BY-SA 3.0), solo parti di addestramento e di sviluppo. GPL-3.0.
# Uso: python3 righe_domande.py cartella      scrive {cm,tv,va}_{train,dev}_{lingua}.jsonl
import sys, json, gzip, re, random
U = sys.argv[1]; LL = 'it en es fr de nl pt'.split(); C = '/home/user/v670/dati'; V = '/home/user/v659'
def oro(A):
    g, y, n = [], [], []
    for a in A:
        i, t = str(a.get('id') or ''), str(a.get('label') or ''); m = re.match(r'^(-?\d{4})-\d\d-\d\d', i)
        if m: y.append(int(m[1]))
        elif re.match(r'^Q\d+$', i): g.append(i)
        if re.match(r'^[\d.,]+$', t):
            z = float(t.replace(',', '') or 0) if t.replace(',', '').replace('.', '', 1).isdigit() else None
            if z is not None: n.append(z); y += [int(z)] if 1000 <= z <= 2100 and z == int(z) else []
    return g, y, n
for L in LL:
    for s in ('train', 'dev'):
        f = f'{C}/convmix_{s}/{s}_set_ALL.json' if L == 'en' else f'{C}/convmix_{s}_{L}.json'; o = open(f'{U}/cm_{s}_{L}.jsonl', 'w'); k = 0
        for c in json.load(open(f)):
            for i, q in enumerate(c['questions']):
                t = q.get('completed') or (q['question'] if i == 0 else ''); g, y, n = oro(q['answers'])
                if t and (g or y or n): o.write(json.dumps(dict(id=q['question_id'], q=t, g=g, y=y, n=n), ensure_ascii=False) + '\n'); k += 1
        print(L, s, k)
R = {}
for s in ('train',):
    for x in json.load(open(f'/home/user/vere/mintaka/{s}.json')):
        a = x['answer']; v = a.get('answer') or []; g, y, n = [], [], []; t = a.get('answerType')
        for z in v:
            if isinstance(z, dict) and z.get('name'): g.append(z['name'])
            elif t == 'date' and re.match(r'^-?\d{4}', str(z)): y.append(int(str(z)[:4]))
            elif t in ('numerical', 'date') and isinstance(z, (int, float)) and not isinstance(z, bool): n.append(float(z)); y += [int(z)] if 1000 <= z <= 2100 else []
        if t != 'boolean': R['mi' + x['id']] = (g, y, n)
for l in gzip.open('/home/user/vere/mkqa/mkqa.jsonl.gz', 'rt'):
    x = json.loads(l); g, y, n = [], [], []
    for a in x['answers']['en']:
        if a.get('entity'): g.append(a['entity'])
        if a['type'] in ('date', 'number', 'number_with_unit') and a.get('text'):
            m = re.match(r'^(\d{4})(?:-\d\d-\d\d)?$', str(a['text']))
            if m: y.append(int(m[1]))
            else:
                m = re.match(r'^-?[\d.]+', str(a['text']).replace(',', ''))
                if m and m[0].count('.') < 2 and m[0] not in ('.', '-'): n.append(float(m[0]))
    R['mk' + str(x['example_id'])] = (g, y, n)
fuori = {x['id'] for f in ('p2.json', 'p3.json', 'p4.json') for x in json.load(open(f'{V}/{f}'))} | {x['id'] for x in json.load(open('/home/user/vere/v1_test.json'))}; va = {x['id'] for x in json.load(open(V + '/val_tutte.json'))}
D = [x for x in json.load(open(V + '/dom_tv.json')) if x['id'] in R and x['id'] not in fuori and any(R[x['id']])]; print(len(D), 'umane, di cui per lo sviluppo', sum(x['id'] in va for x in D))
for L in LL:
    A, B = open(f'{U}/tv_train_{L}.jsonl', 'w'), open(f'{U}/tv_dev_{L}.jsonl', 'w')
    for x in D:
        if x['q'].get(L): g, y, n = R[x['id']]; (B if x['id'] in va else A).write(json.dumps(dict(id=x['id'], q=x['q'][L], g=g, y=y, n=n), ensure_ascii=False) + '\n')
