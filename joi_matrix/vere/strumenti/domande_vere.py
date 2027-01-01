# Domande di persone (MKQA, Mintaka) e modelli tradotti, con l'intenzione ricavata da Wikidata (supervisione a distanza). GPL-3.0.
#   python3 domande_vere.py modelli   -> vere/modelli.jsonl         python3 domande_vere.py lega -> vere/legate.jsonl
import os, sys, json, gzip, re, random, hashlib, pickle, collections, multiprocessing as mp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti'), os.path.join(QUI, '..', '..', 'sapere', 'strumenti')]
from caratteristiche import gettoni
import intenti as N
V = os.environ.get('JOI_VERE', '/home/user/vere'); W = os.path.join(V, 'wd'); LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; SEGNO = 'xentx'
def senza_apo(w): i = w.find("'"); return w[i + 1:] if 0 < i < 6 and i < len(w) - 2 else w
def parte(q): h = int(hashlib.sha1(q.encode()).hexdigest(), 16) % 100; return 'test' if h < 10 else 'val' if h < 20 else 'train'
def maschera(g, chiavi):
    """gettoni -> gettoni col nome dell'entità sostituito dal segno (il nome più lungo), o None"""
    for n in range(min(9, len(g)), 0, -1):
        for i in range(len(g) - n + 1):
            a = ' '.join(g[i:i + n]); b = ' '.join([senza_apo(g[i])] + g[i + 1:i + n]); c = ' '.join(g[i:i + n - 1] + [re.sub(r"'s?$", '', g[i + n - 1])])
            if a in chiavi or b in chiavi or c in chiavi: return g[:i] + [SEGNO] + g[i + n:]
    return None
def modelli():
    from traduci import Traduttore; from traduci_corpus import ritocca
    P = []; NM = {L: pickle.load(open(os.path.join(W, f'nomi_{L}.pkl'), 'rb')) for L in LG}; g = random.Random(658)
    for k, (_, tipo, mm) in N.I.items():
        for m in mm.split('|'):
            E = N.ESEMPI[tipo].split(); 
            for q in g.sample(E, min(6, len(E))):
                n = NM['en']['lab'].get(q)
                if n: P.append((k.strip(), q, m.replace('X', n)))
    o = open(os.path.join(V, 'modelli.jsonl'), 'w'); c = collections.Counter()
    for L in LG:
        T = None if L == 'en' else Traduttore(L, 2); tr = [p[2] for p in P] if L == 'en' else [ritocca(L, t) for t in T.traduci([p[2][0].upper() + p[2][1:] for p in P])]; visti = set()
        for (k, q, en), t in zip(P, tr):
            m = maschera(gettoni(t), NM[L]['k'].get(q, {}))
            if m and (k, tuple(m)) not in visti: visti.add((k, tuple(m))); o.write(json.dumps({'L': L, 'i': k, 'm': ' '.join(m), 't': t}, ensure_ascii=False) + '\n'); c[L] += 1
    print(len(P), dict(c))
def esempi():
    """[(id, parte, fonte, {lingua: domanda}, risposte, entità nominate o None)]"""
    out = []
    for l in gzip.open(os.path.join(V, 'mkqa', 'mkqa.jsonl.gz')):
        x = json.loads(l); a = x['answers']['en']; q = {L: (x['queries'].get(L) or '') for L in LG}; q['en'] = x['query']; out.append((f"mk{x['example_id']}", parte(x['query']), 'mkqa', q, [(r['type'], r.get('entity') or r['text']) for r in a], None))
    for s, p in (('train', 'train'), ('dev', 'val'), ('test', 'test')):
        for x in json.load(open(os.path.join(V, 'mintaka', s + '.json'))):
            q = {L: x['translations'].get(L) for L in LG if L not in ('en', 'nl')}; q['en'] = x['question']; a = x['answer']; t = a['answerType']; r = [('entity', y['name']) for y in a['answer'] or []] if t == 'entity' else [(t, y) for y in a['answer'] or []] if t in ('date', 'numerical') else []
            out.append(('mi' + x['id'], p, 'mintaka', q, r, [e['name'] for e in x['questionEntity'] if e['entityType'] == 'entity'] if x['complexityType'] == 'generic' else []))
    return out
def combacia(v, r):
    t, y = r
    if t == 'entity': return v == y
    if t == 'date' and isinstance(v, list) and len(v) == 3: s = str(y); return v[0][1:1 + len(s)] == s or v[0][1:5] == s[:4] and len(s) == 4
    if t.startswith('num') and isinstance(v, list) and len(v) == 2:
        try: a, b = float(v[0]), float(str(y).split()[0]); return abs(a - b) <= .02 * abs(b)
        except ValueError: return False
    return False
def lega():
    T = pickle.load(open(os.path.join(W, 'tabella.pkl'), 'rb')); F, noto = T['fatti'], T['noto']; EN = pickle.load(open(os.path.join(W, 'nomi_en.pkl'), 'rb'))['k']; ind = collections.defaultdict(list)
    for i, k in EN.items():
        for x, r in k.items(): ind[x].append((i, r))
    P2I = collections.defaultdict(list)
    for i in N.INT:
        for j, p in enumerate(N.PROP[i]): P2I[p].append((j, i))
    # quale intenzione, fra quelle con la stessa proprietà? la decidono i modelli inglesi: parole in comune
    par = collections.defaultdict(collections.Counter)
    for k, (_, _, mm) in N.I.items():
        for m in mm.split('|'): par[k.strip()].update(set(gettoni(m.replace('X', ' '))))
    df = collections.Counter(w for c in par.values() for w in c); X = esempi(); R = []; c = collections.Counter()
    for id_, pa, fo, q, ris, ent in X:
        g = gettoni(q['en']); cand = {}
        for n in range(min(8, len(g)), 0, -1):
            for i in range(len(g) - n + 1):
                for s in {' '.join(g[i:i + n]), ' '.join(g[i:i + n - 1] + [re.sub(r"'s?$", '', g[i + n - 1])])}:
                    for e, r in ind.get(s, ()):
                        if ent is None or e in ent: cand.setdefault(e, (n, i, noto.get(e, 0)))
        best = None
        for e, (n, i, no) in cand.items():
            m = [x for x in g[:i] + g[i + n:]]
            for p, vv in F[e].items():
                if p == 'P31' or not ris or not any(combacia(v, r) for v, _ in vv for r in ris): continue
                for j, it in P2I.get(p, ()):
                    s = sum(1 / df[w] for w in set(m) if w in par[it]); 
                    if s < .15: continue
                    s = (s - .3 * j, n, no)
                    if best is None or s > best[0]: best = (s, e, it, p)
        R.append({'id': id_, 'p': pa, 'f': fo, 'q': q, 'e': best and best[1], 'i': best[2] if best else None, 'ris': ris}); c[(fo, pa, 'legata' if best else 'no')] += 1
    with open(os.path.join(V, 'legate.jsonl'), 'w') as o:
        for r in R: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(dict(c)); print(collections.Counter(r['i'] for r in R if r['i']).most_common()); g = random.Random(1)
    for r in g.sample([r for r in R if r['i'] and r['p'] == 'train'], 25): print(r['i'], r['e'], '|', r['q']['en'], '|', r['q']['it'])
if __name__ == '__main__': {'modelli': modelli, 'lega': lega}[sys.argv[1]]()
