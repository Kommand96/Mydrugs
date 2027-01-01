#!/usr/bin/env python3
# Joi 6.9.4 — esempi per il riconoscitore degli argomenti: pezzi di conversazione (Persona-Chat, Conversation Chronicles, SODA…, le stesse raccolte della 6.5.5) con le etichette deboli di regole694.py, traduzioni allineate frase per frase; più gli esempi a mano. GPL-3.0.
# Uso: python3 dati694.py cartella_traduzioni_a_mano uscita_dir lingua [per_classe]
import sys, os, json, random, collections, re
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [Q, os.path.join(Q, '..', '..', 'sinergia70', 'strumenti')]
from regole694 import etichetta, tutte; from esempi694 import esempi; from pezzi import pezzi
TR, OUT, L = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 130; r = random.Random(694); H = '/home/user/hannah/sft/'
C = [json.loads(x) for x in open(H + 'conversazioni.jsonl')]; T = {}
if L != 'en':
    for x in open(H + f'traduzioni_{L}.jsonl'): x = json.loads(x); T[x['en']] = x['t']
K, visti = collections.defaultdict(list), set()
for c in C:
    if c.get('split') != 'train' or c['fonte'] == 'prosocial': continue
    for _, t in c['turni']:
        a = pezzi(t); b = a if L == 'en' else pezzi(T.get(t) or '')
        if len(a) != len(b): continue
        for x, y in zip(a, b):
            n = len(x.split())
            if not 1 <= n <= 22 or y.lower() in visti or L != 'en' and x.endswith('?') != y.endswith('?'): continue
            e = etichetta(x); u = tutte(x)
            if e is None: e = 'racconto' if not x.endswith('?') and n >= 4 else None
            if e is None: continue
            visti.add(y.lower()); K[e].append((y, c['fonte'], 1. if len(u) <= 1 else .6))
R = []
for e in sorted(K):
    v = K[e]; r.shuffle(v); k = N * 4 if e == 'racconto' else N; F = collections.defaultdict(list); [F[x[1]].append(x) for x in v]; s = []
    while len(s) < k and any(F.values()):      # le raccolte in parti uguali
        for f in F:
            if F[f] and len(s) < k: s.append(F[f].pop())
    R += [dict(c=e, t=t, w=w, f='debole', l=L) for t, f, w in s]
M = {} if L == 'en' else json.load(open(f'{TR}/{L}.json'))
for e in esempi():
    t = e['t'] if e['l'] == L else M.get(e['t']) if e['l'] == 'en' else None
    if t:
        R.append(dict(c=e['c'], t=t, w=6., f='mano', l=L)); s = t.rstrip(' ?!.'); q = '?' if '?' in t else ''; R.append(dict(c=e['c'], t=s[0].upper() + s[1:] + (q or r.choice(['.', '!', ''])), w=4., f='mano', l=L))
NL = json.load(open(os.path.join(Q, '..', 'dati', 'sapere_nl.json'))) if L == 'nl' else {}; S = [x['q'].get(L) or NL.get(x['q'].get('en')) for x in json.load(open('/home/user/v659/coll_train.json'))]; S = [t for t in S if t]; r.shuffle(S); R += [dict(c='sapere', t=t, w=1., f='sapere', l=L) for t in S]
R += [dict(x, t=x['t'].rstrip(' ?？').replace('¿', '')) for x in R if x['t'].endswith('?') and len(x['t'].split()) > 2 and r.random() < .3]      # molti scrivono le domande senza punto interrogativo
json.dump(R, open(f'{OUT}/d_{L}.json', 'w'), ensure_ascii=False); q = collections.Counter(x['c'] for x in R); print(L, len(R), len(q), 'classi; le più povere', q.most_common()[-14:])
