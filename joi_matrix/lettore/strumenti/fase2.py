# Dai brani che la pagina leggerebbe davvero (prove/esempi.js) agli esempi per il lettore: segna dove sta la risposta giusta. GPL-3.0.
# Uso: python3 fase2.py <esempi.jsonl> <uscita.pkl>     ogni riga: {id, L, q, pp: [(titolo, brano, [(a, b)], scheda?)]}
import os, sys, json, pickle, re, collections, unicodedata
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from testi import V
def piatto(s):
    """minuscole senza accenti, stessa lunghezza del testo di partenza"""
    o = []
    for c in s: d = ''.join(x for x in unicodedata.normalize('NFD', c) if not unicodedata.combining(x)).lower(); o.append(d if len(d) == 1 else c)
    return ''.join(o).replace('’', "'")
def campate(b, forme, esatte):
    p = piatto(b); o = []
    for f in sorted(forme | esatte, key=len, reverse=True):
        f = piatto(f).strip()
        if len(f) < 2 and not f.isdigit(): continue
        for m in re.finditer(r'(?<![\w.,])' + re.escape(f) + r'(?![\w]|[.,]\d)', p):
            if not any(m.start() < z and a < m.end() for a, z in o): o.append((m.start(), m.end()))
    return sorted(o)[:6]
def segna(r, o):
    pp, n = [], 0
    for p in r['pp']:
        if p['k']:                                                          # scheda: vale il fatto con l'entità giusta, o il numero giusto
            e = [(a, z) for a, z, q, rel in p['sp'] if q and q in o['e']]; s = e if e or o['e'] else [(a, z) for a, z, q, rel in p['sp'] if any(a <= x and y <= z for x, y in campate(p['b'], o['a'], o['w']))]
        else: s = campate(p['b'], o['a'], o['w'])
        n += bool(s); pp.append((p['t'], p['b'], s, p['k']))
    return pp, n
if __name__ == '__main__':
    O = pickle.load(open(os.path.join(V, 'oro.pkl'), 'rb')); U = []; c = collections.Counter()
    for l in open(sys.argv[1]):
        r = json.loads(l); o = O.get(r['id'])
        if not o: continue
        pp, n = segna(r, o); k = (o['p'], o['f'], r['L']); c[k] += 1; c[k + ('c’è',)] += n > 0; c[k + ('scheda',)] += any(x[2] and x[3] for x in pp); c[k + ('testo',)] += any(x[2] and not x[3] for x in pp); U.append({'id': r['id'], 'L': r['L'], 'q': r['q'], 'p': o['p'], 'pp': pp})
    pickle.dump(U, open(sys.argv[2], 'wb'), 4)
    for k in sorted(x for x in c if len(x) == 3): print(*k, c[k], {y: round(c[k + (y,)] / c[k], 3) for y in ('c’è', 'scheda', 'testo')})
