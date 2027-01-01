# Joi 6.8 — domande di sviluppo per insieme.js: umane intere (MKQA e Mintaka di sviluppo), di seguito ricavate da quelle, di seguito di ConvMix (sviluppo). GPL-3.0.   Uso: python3 insieme_domande.py uscita.json quante_umane quante_ellissi quante_convmix [seme]
import sys, json, re, random, unicodedata
OUT, NU, NE, NC = sys.argv[1], *map(int, sys.argv[2:5]); random.seed(int(sys.argv[5]) if len(sys.argv) > 5 else 1); V = json.load(open('/home/user/v659/val_tutte.json')); O = []; F = {}
for x in V: F.setdefault((x['id'], x['L']), x)
tok = lambda s: re.sub(r'\s+', ' ', re.sub(r"[^\w' ]", ' ', s.lower().replace('’', "'"))).strip()
def chiave(q):
    t, n = [], []
    for a in q['answers']:
        i, l = str(a.get('id') or ''), str(a.get('label') or ''); m = re.match(r'^(-?\d{4})-\d\d-\d\d', i)
        if m: t.append(m[1]); continue
        if l: t.append(tok(l))
        if re.match(r'^\d[\d.,]*$', l) and l.replace(',', '').replace('.', '', 1).isdigit(): n.append(float(l.replace(',', '')))
    return t + [tok(x) for x in str(q.get('answer_text') or '').split(', ') if x and len(q['answers']) > 1] + ([tok(q['answer_text'])] if q.get('answer_text') and len(q['answers']) == 1 and not re.match(r'^(yes|no)$', tok(q['answer_text'])) else []), n
for L in 'it en es fr de nl pt'.split():
    X = [x for x in V if x['L'] == L]; random.shuffle(X); O += [dict(id=x['id'], L=L, q=x['q'], testi=x['testi'], numeri=x['numeri'], gruppo='umane') for x in X[:NU]]
    for nome, f, N in (('ellissi', f'/home/user/v680/filo/umane_{L}_dev.json', NE), ('convmix', '/home/user/v670/dati/convmix_dev/dev_set_ALL.json' if L == 'en' else f'/home/user/v670/dati/convmix_dev_{L}.json', NC)):
        Y = []
        for c in json.load(open(f)):
            T = []
            for i, q in enumerate(c['questions']):
                if i and (q['answers'] or q.get('id')):
                    v = F.get((q.get('id'), L)); t, n = (v['testi'], v['numeri']) if v else chiave(q)
                    if t or n: Y.append(dict(id=str(q['question_id']) + '@' + nome, L=L, q=q['question'], testi=t, numeri=n, gruppo=nome, T=list(T), c=q.get('completed')))
                T.append(dict(q=q['question'], a=q.get('answer_text') or ''))
        random.shuffle(Y); O += Y[:N]
random.shuffle(O); json.dump(O, open(OUT, 'w'), ensure_ascii=False); import collections; print(len(O), collections.Counter((x['gruppo']) for x in O)); print(json.dumps(O[0], ensure_ascii=False)[:500])
