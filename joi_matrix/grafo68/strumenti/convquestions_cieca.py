# Joi 6.8 — ConvQuestions, parte di prova (Christmann e altri 2019, CC BY 4.0): conversazioni inventate da persone, in inglese, nel formato di prove/cieca.js. Le domande sì/no non hanno una risposta che si possa cercare: fuori. GPL-3.0.
# Fuori anche le conversazioni che hanno una domanda uguale a una dei dati di addestramento o sviluppo di ConvMix. L'unità per gli intervalli è la cosa di partenza: più persone hanno scritto conversazioni sulla stessa.
# Uso: python3 convquestions_cieca.py test_set_ALL.json cartella      scrive convq.json (tutte) e convq240.json (una domanda di seguito per 240 cose di partenza diverse, o quante ce ne sono, a giro)
import os, sys, json, re, random, pickle, glob, collections
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', 'vere', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import domande_vere as Q
from caratteristiche import gettoni
IN, U = sys.argv[1:3]; nm = pickle.load(open(os.path.join(Q.W, 'nomi_en.pkl'), 'rb')); norma = lambda t: ' '.join(gettoni(t)); g = random.Random(6802); viste = set()
for f in glob.glob('/home/user/v670/dati/convmix_dev/*ALL*.json') + glob.glob('/home/user/v670/dati/convmix_train*/*ALL*.json') + glob.glob('/home/user/v670/dati/convmix_train_en*.json'):
    for c in json.load(open(f)): viste |= {norma(q['question']) for q in c['questions'] if len(gettoni(q['question'])) >= 6}
assert viste; O = []; n = collections.Counter()
for c in json.load(open(IN)):
    s = c['seed_entity'].rstrip('/').split('/')[-1]; n['conversazioni'] += 1
    if any(norma(q['question']) in viste for q in c['questions']): n['conversazioni gia viste'] += 1; continue
    T = []
    for q in sorted(c['questions'], key=lambda q: q['turn']):
        t, N = set(), []
        for a in str(q['answer']).split(';'):
            a = a.strip(); e = re.search(r'\b(Q\d+)$', a); d = re.match(r'^(-?\d{4})-\d\d-\d\d', a)
            if e: t |= {norma(nm['lab'].get(e[1]) or '')} | {k for k, z in (nm['k'].get(e[1]) or {}).items() if len(k) > 2}
            elif d: t.add(d[1])
            elif re.fullmatch(r'\d{4}', a): t.add(a)
            elif re.fullmatch(r'-?[\d.,]+', a): N.append(float(a.replace(',', '')))
        if t and not re.search(r'\d{4}-\d\d', str(q['answer'])): t |= {norma(x) for x in str(q['answer_text']).split(';')}
        t = {x for x in t if x and x not in ('yes', 'no')}; n['domande'] += 1
        if t or N: O.append(dict(id=f"{s}-{c['conv_id']}.{q['turn']}@convq", L='en', q=q['question'], testi=sorted(t), numeri=N, gruppo='seguito' if T else 'prima', T=list(T)))
        else: n['senza risposta cercabile (si/no)'] += 1
        T.append(dict(q=q['question'], a=str(q['answer_text'])))
json.dump(O, open(f'{U}/convq.json', 'w'), ensure_ascii=False); S = collections.defaultdict(list)
for x in O:
    if x['gruppo'] == 'seguito': S[x['id'].split('-')[0]].append(x)
K = sorted(S); g.shuffle(K); X = []; [g.shuffle(S[k]) for k in K]
while len(X) < 240: X += [S[k].pop() for k in K if S[k]][:240 - len(X)]
json.dump(X, open(f'{U}/convq240.json', 'w'), ensure_ascii=False); print(dict(n), 'tenute', len(O), collections.Counter(x['gruppo'] for x in O), 'cose di partenza', len(K), 'campione', len(X))
