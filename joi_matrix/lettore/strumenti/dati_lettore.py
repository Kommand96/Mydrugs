# Esempi per il lettore da Mintaka e MKQA (supervisione a distanza): domanda umana in sette lingue, brani inglesi delle entità nominate, posizioni della risposta. GPL-3.0.
# Uso: python3 dati_lettore.py  -> v659/gruppi.pkl  [{id, p, f, q, pos: [(titolo, brano, [(a, b)])], neg: [(titolo, brano)]}]
import os, sys, re, json, gzip, pickle, math, unicodedata, collections, random, multiprocessing as mp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'vere', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
from testi import Testi, brani; from legami import LG, V, W   # i collegamenti sono quelli larghi: python3 legami_larghi.py dom_tv.json leg/tv
MESI = 'January February March April May June July August September October November December'.split(); NUM = 'zero one two three four five six seven eight nine ten eleven twelve'.split()
def piatto(s): return ''.join((unicodedata.normalize('NFD', c)[0] if ord(c) > 127 else c) for c in s).lower().replace('’', "'")
def modi_data(s):
    m = re.match(r'(-?\d{1,4})(?:-(\d\d))?(?:-(\d\d))?', str(s)); 
    if not m: return []
    y, me, g = m.groups(); y = str(int(y.lstrip('-') or 0)); o = [y] if len(y) > 2 else []
    if me and 1 <= int(me) <= 12:
        n = MESI[int(me) - 1]; o.append(f'{n} {y}')
        if g and int(g): o += [f'{n} {int(g)}, {y}', f'{int(g)} {n} {y}']
    return o
def alias(d, MK, MI, lab, K):
    """(forme sicure, forme deboli: numeri piccoli)"""
    s, w = set(), set()
    for t, y in d['ris']:
        if y is None: continue
        if t == 'entity': s |= {lab.get(y) or ''} | {k for k in (K.get(y) or {}) if len(k) > 3}
        elif t == 'date': s |= set(modi_data(y))
        else:
            m = re.match(r'-?\d+(?:\.\d+)?', str(y))
            if m:
                x = float(m.group()); n = int(x) if x == int(x) else x
                if isinstance(n, int) and 0 <= n <= 12: w |= {str(n), NUM[n]}
                else: s |= {str(n)} | ({f'{n:,}'} if isinstance(n, int) and n > 999 else set())
    if d['f'] == 'mkqa': s |= {x for r in MK.get(d['id'], []) if r['type'] in ('entity', 'short_phrase', 'long_answer') for x in [r.get('text') or ''] + (r.get('aliases') or [])}
    elif MI.get(d['id']) and d['ris'] and d['ris'][0][0] == 'entity': s.add(MI[d['id']])
    return {piatto(x).strip() for x in s if len(x.strip()) > 1 and len(x) < 80}, {x for x in w}
def trova(b, al):
    if not al: return []
    p = piatto(b); o = [(m.start(), m.end()) for m in re.finditer(r'(?<![\w])(?:' + '|'.join(re.escape(x) for x in sorted(al, key=len, reverse=True)) + r')(?![\w])', p)] if len(p) == len(b) else []
    return o[:12]
PV = set("the a an of in is was and or to for on at by with what who when where which how many much did does do it he she that this are were be from as his her its their has have had".split())
par = lambda s: [w for w in re.findall(r'\w+', piatto(s)) if w not in PV]
def uno(x):
    d, al, w, E = x; pos, neg, vis = [], [], set(); q = collections.Counter(par(d['q']['en']))
    for r, e in enumerate(E):
        if e not in T: continue
        t, x = T.leggi(e); nt = set(par(t))
        for i, b in enumerate(brani(x[:9000])[:18]):
            if b in vis: continue
            vis.add(b); c = set(par(b)); s = sum(1 for k in q if k in c and k not in nt) + .3 * (r == 0) - .03 * i; sp = trova(b, al)
            if not sp and w and s >= 2: sp = trova(b, w)
            (pos if sp else neg).append((s, t, b, sp))
    pos.sort(key=lambda x: -x[0]); neg.sort(key=lambda x: -x[0]); return {'id': d['id'], 'p': d['p'], 'f': d['f'], 'q': d['q'], 'pos': [p[1:] for p in pos[:3]], 'neg': [n[1:3] for n in neg[:5] + neg[5::3][:3]]}
def inizia(): global T; T = Testi()
if __name__ == '__main__':
    X = [d for d in (json.loads(l) for l in open('/home/user/vere/legate.jsonl')) if d['p'] != 'test']; MK = {}; MI = {}
    for l in gzip.open('/home/user/vere/mkqa/mkqa.jsonl.gz'): x = json.loads(l); MK[f"mk{x['example_id']}"] = x['answers']['en']
    for s in ('train', 'dev'):
        for x in json.load(open(f'/home/user/vere/mintaka/{s}.json')): MI['mi' + x['id']] = x['answer']['mention']
    n = pickle.load(open(os.path.join(W, 'nomi_en.pkl'), 'rb')); C = {L: pickle.load(open(os.path.join(V, f'leg/tv_{L}.pkl'), 'rb')) for L in ('en', 'it', 'de')}; J = []
    for d in X:
        a, w = alias(d, MK, MI, n['lab'], n['k'])
        if not a and not w: continue
        v = collections.Counter()
        for L in C:
            for r, e in enumerate(C[L].get(d['id'], [])[:6]): v[e[0]] += (3 if L == 'en' else 1) / (1 + r)
        J.append((d, a, w, [e for e, _ in v.most_common(6)]))
    del n, C; print(len(J), flush=True)
    with mp.get_context("fork").Pool(3, inizia) as p: G = p.map(uno, J, chunksize=200)
    pickle.dump(G, open(os.path.join(V, 'gruppi.pkl'), 'wb'), 4); print(len(G), collections.Counter((g['p'], g['f'], bool(g['pos'])) for g in G)); g = random.Random(1)
    for x in g.sample([x for x in G if x['pos']], 8): t, b, sp = x['pos'][0]; print('-', x['q']['en'], '|', t, '|', [b[a:z] for a, z in sp][:3], '|', b[max(0, sp[0][0] - 80):sp[0][1] + 60])
