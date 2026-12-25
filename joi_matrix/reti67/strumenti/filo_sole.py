# domande che si reggono da sole, per insegnare al filo a non riscriverle: di conoscenza (MKQA e Mintaka, le stesse di addestramento del cancello della 6.5.9) e rivolte a Joi (conversazioni di addestramento della 6.5.5, tradotte). GPL-3.0.
# Uso: python3 filo_sole.py cartella      scrive sole_{lingua}_{train,dev}.json nel formato di ConvMix, una domanda per conversazione
import sys, json, random; sys.path.insert(0, '/home/user/mydrugs/joi_matrix/lettore/strumenti'); import cancello as K
r = random.Random(670); V = K.V; D = json.load(open(V + '/dom_tv.json')); fuori = {x['id'] for f in ('val_tutte.json', 'p2.json') for x in json.load(open(f'{V}/{f}'))} | {x['id'] for x in json.load(open('/home/user/vere/v1_test.json'))}
si = [x for x in D if x['id'] not in fuori and len(x['q']) >= 7]; r.shuffle(si); no = {s: K.chiacchiere(a, n, r) for s, a, n in (('train', 'train', 700), ('dev', 'val', 250))}
for L in K.LL:
    for s, a, b in (('train', 0, 700), ('dev', 700, 950)):
        Q = [(x['q'][L], 'sa') for x in si[a:b] if x['q'].get(L)] + [(q, 'chi') for l, q, _ in no[s] if l == L and len(q.split()) <= 18]; json.dump([dict(conv_id=i, domain=d, questions=[dict(question_id=f'{d}{i}', question=(q if q.rstrip().endswith('?') else q.rstrip() + '?'), completed=q, entities=[], answers=[], answer_text='')]) for i, (q, d) in enumerate(Q)], open(f'{sys.argv[1]}/sole_{L}_{s}.json', 'w'), ensure_ascii=False); print(L, s, len(Q), Q[0], Q[-1])
