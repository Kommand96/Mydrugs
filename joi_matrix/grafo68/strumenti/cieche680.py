# Joi 6.8 — le domande della prova cieca: Mintaka (Amazon, CC BY 4.0), parte di prova, solo domande mai usate in nessuna fase (tolte P1, P2, P3, P4), tradotte da traduttori in sei lingue (il nederlandese in Mintaka non c'è). Seme fisso, scelte senza guardarle. GPL-3.0.
# Uso: python3 cieche680.py cartella quante_intere quante_di_seguito      scrive intere.json (domande intere) e, con ellissi.js, seguito.json (domande di seguito)
import os, sys, json, pickle, random, collections, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', 'vere', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import domande_vere as Q
from caratteristiche import gettoni
U, NI, NS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(U, exist_ok=True); g = random.Random(6801); V = '/home/user/v659'; LG = [L for L in ('it', 'en', 'es', 'fr', 'de', 'pt')]
via = {d['id'] for f in (os.path.join(Q.V, 'v1_test.json'), V + '/p2.json', V + '/p3.json', V + '/p4.json', V + '/val_tutte.json') for d in json.load(open(f))}
R = [d for d in (json.loads(l) for l in open(os.path.join(Q.V, 'legate.jsonl'))) if d['p'] == 'test' and d['f'] == 'mintaka' and d['id'] not in via and any(r[0] in ('entity', 'date', 'number', 'number_with_unit', 'numerical') and r[1] is not None for r in d['ris'])]
M = {'mi' + x['id']: x for x in json.load(open('/home/user/vere/mintaka/test.json'))}; nomi = {L: pickle.load(open(os.path.join(Q.W, f'nomi_{L}.pkl'), 'rb')) for L in LG}; g.shuffle(R); I, S, giro = [], {L: [] for L in LG}, collections.Counter()
for d in R:
    L = min((x for x in LG if d['q'].get(x)), key=lambda x: (giro[x], g.random())); T, N, G, Y = set(), [], [], []; nm = nomi[L]; testo = []
    for r in d['ris']:
        if r[0] == 'entity' and r[1]: la = nm['lab'].get(r[1]) or ''; T |= {' '.join(gettoni(la))} | {q for q, z in (nm['k'].get(r[1]) or {}).items() if len(q) > 2}; G.append(r[1]); testo.append(la)
        elif r[0] == 'date': T.add(str(r[1])[:4]); Y.append(int(str(r[1])[:4])); testo.append(str(r[1])[:4])
        elif r[1] is not None:
            try: N.append(float(str(r[1]).split()[0])); testo.append(str(r[1]))
            except ValueError: pass
    T.discard('')
    if not (T or N): continue
    giro[L] += 1; v = dict(id=d['id'], L=L, q=d['q'][L], testi=sorted(T), numeri=N, gruppo='intere')
    if len(I) < NI: I.append(v)
    else: S[L].append((v, dict(id=d['id'], q=d['q'][L], g=[x for x in G], y=Y, n=N, a=', '.join(testo), e=[e['name'] for e in M[d['id']]['questionEntity'] if str(e.get('name', '')).startswith('Q')])))
json.dump(I, open(f'{U}/intere.json', 'w'), ensure_ascii=False); O = []
for L in LG:
    open(f'{U}/base_{L}.jsonl', 'w').write(''.join(json.dumps(b, ensure_ascii=False) + '\n' for _, b in S[L])); r = subprocess.run(['node', os.path.join(QUI, 'ellissi.js'), f'{U}/base_{L}.jsonl', L, f'{U}/ell_{L}.json', '68'], capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != 'VEDI'}); assert r.returncode == 0, r.stderr[-500:]
    K = {b['id']: v for v, b in S[L]}; X = []
    for c in json.load(open(f'{U}/ell_{L}.json')):
        T = []
        for i, q in enumerate(c['questions']):
            if i: v = K[q['id']]; X.append(dict(id=str(c['conv_id']) + '-' + str(i) + '@s' + L, L=L, q=q['question'], testi=v['testi'], numeri=v['numeri'], gruppo='seguito', T=list(T), c=q['completed'], ent=[e['id'] for e in q['entities']]))
            T.append(dict(q=q['question'], a=q['answer_text']))
    g.shuffle(X); O += X[:NS // len(LG)]
g.shuffle(O); json.dump(O, open(f'{U}/seguito.json', 'w'), ensure_ascii=False); print(len(R), 'domande libere;', len(I), 'intere', len(O), 'di seguito', collections.Counter(x['L'] for x in O))
