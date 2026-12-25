# Joi 6.7 — catene di domande intere vere (MKQA e Mintaka di addestramento, con le risposte), ogni tanto una rivolta a Joi: per insegnare al filo a non legare una domanda a quella di prima solo perché viene dopo. GPL-3.0.
# Metà delle catene resta su un argomento solo (gli argomenti di Mintaka): sono le più facili da confondere.   Uso: python3 filo_catene.py cartella      scrive catene_{lingua}_{train,dev}.json nel formato di ConvMix
import sys, json, random, gzip, glob, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lettore', 'strumenti')); import cancello as K
r = random.Random(6701); V = K.V; D = json.load(open(V + '/dom_tv.json')); fuori = {x['id'] for f in ('val_tutte.json', 'p2.json', 'p3.json', 'p4.json') for x in json.load(open(f'{V}/{f}'))} | {x['id'] for x in json.load(open('/home/user/vere/v1_test.json'))} | {x['id'] for x in json.load(open('/home/user/v660/p5.json'))}
R, TEMA = {}, {}
for x in json.load(open('/home/user/vere/mintaka/train.json')):
    a = x['answer']; i = 'mi' + x['id']; TEMA[i] = x['category']; v = a.get('answer') or []; R[i] = lambda L, a=a, v=v: ', '.join(str((y.get('label') or {}).get(L) or (y.get('label') or {}).get('en') or '') if isinstance(y, dict) else str(y) for y in v) or str(a.get('mention') or '')
for l in gzip.open('/home/user/vere/mkqa/mkqa.jsonl.gz', 'rt'): x = json.loads(l); a = x['answers']; R['mk' + str(x['example_id'])] = lambda L, a=a: ', '.join(str(y.get('text') or '') for y in a.get(L) or [])[:200]
D = [x for x in D if x['id'] not in fuori and x['id'] in R]; r.shuffle(D); print(len(D), 'domande con risposta'); chi = {s: K.chiacchiere(a, n, r) for s, a, n in (('train', 'train', 700), ('dev', 'val', 250))}; Q_ = lambda q: q if q.rstrip().endswith('?') else q.rstrip() + '?'
for L in K.LL:
    X = [x for x in D if x['q'].get(L)]; mk = [x for x in X if x['id'][:2] == 'mk']; mi = [x for x in X if x['id'][:2] == 'mi']; p = 0
    for s, da, n in (('train', 0, 600), ('dev', 600, 100)):
        c = [q for l, q, _ in chi[s] if l == L and len(q.split()) <= 18]; O = []; tm = {}
        for x in mi[da * 3:(da + n) * 3]: tm.setdefault(TEMA[x['id']], []).append(x)
        gruppi = [v[i:i + 6] for v in tm.values() for i in range(0, len(v) - 5, 6)]; mis = mk[da * 6:(da + n) * 6]; gruppi += [mis[i:i + 6] for i in range(0, len(mis) - 5, 6)][:n - len(gruppi)]; r.shuffle(gruppi)
        for i, g in enumerate(gruppi):
            qs = [dict(question_id=f'{i}-{k}', question=Q_(x['q'][L]), completed='', entities=[], answers=[], answer_text=R[x['id']](L)) for k, x in enumerate(g)]
            if c and i % 2: qs.insert(r.randrange(1, 6), dict(question_id=f'{i}-c', question=r.choice(c), completed='', entities=[], answers=[], answer_text=''))
            O.append(dict(conv_id=i, domain='catena', questions=qs))
        json.dump(O, open(f'{sys.argv[1]}/catene_{L}_{s}.json', 'w'), ensure_ascii=False); print(L, s, len(O), 'catene', sum(len(o['questions']) for o in O), 'domande;', O[1]['questions'][0]['question'], '→', O[1]['questions'][0]['answer_text'])
