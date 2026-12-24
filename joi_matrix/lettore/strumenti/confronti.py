# Confronti fra due cose nominate («chi è più vecchio, A o B?»): quale relazione si guarda e in che verso lo impara un classificatore lineare dalle domande umane di Mintaka (CC BY 4.0). GPL-3.0.
# Uso: python3 confronti.py  -> misura sulla validazione, v659/confronti.pkl
import os, sys, re, json, pickle, collections
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
from caratteristiche import gettoni, caratteristiche
from schede import Grafo, V; from legami import LG
O = {'it': {'o', 'oppure', 'od'}, 'en': {'or'}, 'es': {'o', 'u'}, 'fr': {'ou'}, 'de': {'oder'}, 'nl': {'of'}, 'pt': {'ou'}}
D = 1 << 14
BUONE = set('t569 t570 t577 t571 inizio t582 durata vita q1082 q2046 q2044 q2048 q2043 q4511 q2049 q2142 q2130 q1113 q2437 q2067 q1128 q2250 n166 n40 n26 n1411 n54 n527 mandato primomandato i175 i161 i57 i50 i179 i166 i1346 i54 noto'.split())      # solo grandezze che ha senso confrontare
def quantita(G, q):
    """{nome: numero} di ciò che si può confrontare"""
    F = {}; per = collections.defaultdict(list)
    for i in G.fatti(q): per[int(G.p[i])].append(i)
    giorno = lambda i: (lambda v: v[1] * 372 + (v[2] or 6) * 31 + (v[3] or 15))(G.t[G.x[i]])
    for p in (569, 570, 577, 571, 580, 582, 585, 1619, 576, 1191, 575):
        ii = [i for i in per.get(p, []) if G.k[i] == 2]
        if ii: F['t%d' % p] = giorno(ii[0])
    F_in = next((F[k] for k in ('t577', 't571', 't580', 't585', 't569', 't1619', 't575') if k in F), None)
    if F_in is not None: F['inizio'] = F_in
    a, b = F.get('t580', F.get('t571')), F.get('t582', F.get('t576'))
    if a is not None and b is not None and b >= a: F['durata'] = b - a
    if 't569' in F and 't570' in F: F['vita'] = F['t570'] - F['t569']
    for p in (1082, 2046, 2044, 2048, 2043, 4511, 2049, 2142, 2130, 1113, 2437, 2067, 2052, 1128, 2139, 2386, 610, 2250, 1092, 2054, 2101, 2102, 1086, 1103, 1104, 2121, 3872):
        ii = [i for i in per.get(p, []) if G.k[i] == 1]
        if ii: F['q%d' % p] = G.t[G.x[ii[0]]][1]
    for p in (40, 26, 166, 1411, 800, 54, 527, 39, 710, 1923, 607, 1303, 355): 
        if p in per: F['n%d' % p] = len(per[p])
    # regni e mandati
    m = [(int(G.b[i]) if G.b[i] > -32768 else 2026) - int(G.a[i]) for i in per.get(39, []) if G.a[i] > -32768]
    if m: F['mandato'] = max(m); F['primomandato'] = min(int(G.a[i]) for i in per[39] if G.a[i] > -32768)
    inv = G.inversi(q); c = collections.Counter(G.p[inv[:200000]].tolist())
    for p in (161, 175, 57, 50, 179, 166, 54, 1346, 131, 178, 176, 286, 1441, 86): F['i%d' % p] = c.get(p, 0)
    F['noto'] = G.nota(q); return {k: v for k, v in F.items() if k in BUONE}
def confronto(L, g, E):
    """le due entità ai lati di «o»; E = [(entità, i, j, altro nome, notorietà)]"""
    for k in [k for k, w in enumerate(g) if w in O[L]][::-1]:
        a = [e for e in E if e[2] <= k and k - e[2] <= 2 or e[1] <= k and e[2] == k]; b = [e for e in E if e[1] > k and e[1] - k <= 3]
        if a and b: return k, a, b
    return None
def coppia(G, a, b):
    """la coppia più plausibile: stesso genere di cosa, nomi più lunghi, più note"""
    tp = {}
    def tipi(q):
        if q not in tp: tp[q] = {int(G.x[i]) for i in G.fatti(q) if G.p[i] == 31} | {int(G.x[i]) + (1 << 40) for i in G.fatti(q) if G.p[i] == 106}
        return tp[q]
    return max(((x, y) for x in a[:5] for y in b[:5] if x[0] != y[0]), key=lambda z: 3 * bool(tipi(z[0][0]) & tipi(z[1][0])) + .5 * (z[0][2] - z[0][1] + z[1][2] - z[1][1]) + .4 * np.log1p(z[0][4]) + .4 * np.log1p(z[1][4]) - .5 * (z[0][3] + z[1][3]), default=None)
def mascherata(g, x, y): 
    o = []
    for i, w in enumerate(g):
        if x[1] <= i < x[2] or y[1] <= i < y[2]:
            if i in (x[1], y[1]): o.append('xentx')
        else: o.append(w)
    return o
def dati(parti):
    G = Grafo(); R = collections.defaultdict(list); M = {}
    for s in ('train', 'dev'):
        for x in json.load(open(f'/home/user/vere/mintaka/{s}.json')): M['mi' + x['id']] = x
    X = [d for d in (json.loads(l) for l in open('/home/user/vere/legate.jsonl')) if d['p'] in parti and d['f'] == 'mintaka']; C = {}
    def qu(q):
        if q not in C: C[q] = quantita(G, q)
        return C[q]
    for L in LG:
        if L == 'nl': continue      # Mintaka non ha l'olandese
        E = pickle.load(open(os.path.join(V, f'leg/tv_{L}.pkl'), 'rb'))
        for d in X:
            if not d['q'].get(L): continue
            g = gettoni(d['q'][L])[:40]; EE = [(int(str(e[0]).lstrip('Q')),) + tuple(e[1:]) for e in E.get(d['id'], [])]; c = confronto(L, g, EE)
            if not c: continue
            z = coppia(G, c[1], c[2])
            if not z: continue
            x, y = z; gold = {int(r[1][1:]) for r in d['ris'] if r[0] == 'entity' and r[1]}; t = 1 if x[0] in gold else -1 if y[0] in gold else 0; a, b = qu(x[0]), qu(y[0]); R[d['p']].append({'L': L, 'id': d['id'], 'tipo': M[d['id']]['complexityType'], 'g': mascherata(g, x, y), 'x': x[0], 'y': y[0], 't': t, 'd': {k: float(np.sign(a[k] - b[k])) for k in a.keys() & b.keys() if a[k] != b[k]}})
    return R
def impara(R, passi=60, lr=.5, l2=2e-4):
    K = sorted({k for r in R for k in r['d']}); C = {(k, s): i for i, (k, s) in enumerate((k, s) for k in K for s in (1, -1))}; n = len(C); W = np.zeros((D, n), np.float32); B = np.zeros(n, np.float32); A2 = np.full((D, n), 1e-6, np.float32); Ab = np.full(n, 1e-6, np.float32); g = np.random.default_rng(1); T = []
    for r in R:
        if not r['t'] or not r['d']: continue
        f = np.unique(np.array(caratteristiche(' '.join(r['g'])), np.int64) % D); p = np.zeros(n, bool); s = np.zeros(n, bool)
        for k, v in r['d'].items():
            for se in (1, -1): i = C[k, se]; p[i] = True; s[i] = v * se == r['t']
        if s.any(): T.append((f, p, s))
    for e in range(passi):
        for i in g.permutation(len(T)):
            f, p, s = T[i]; u = 1 / np.sqrt(len(f)); z = W[f].sum(0) * u + B; z = z - z.max(); q = np.exp(z); q /= q.sum(); h = q * s; m = h.sum() + 1e-9; k = q * p; mk = k.sum() + 1e-9; d = k / mk - h / m
            gw = d * u; A2[f] += gw * gw; W[f] -= lr * gw / np.sqrt(A2[f]) + lr * l2 * W[f]; Ab += d * d; B -= lr * d / np.sqrt(Ab)
        lr *= .97
    return {'C': list(C), 'W': W, 'B': B}
def decide(M, r):
    if not r['d']: return 0, 0., None
    f = np.unique(np.array(caratteristiche(' '.join(r['g'])), np.int64) % D); z = M['W'][f].sum(0) / np.sqrt(len(f)) + M['B']; q = np.exp(z - z.max()); q /= q.sum(); s = sum(q[i] * r['d'].get(k, 0) * se for i, (k, se) in enumerate(M['C'])); u = sum(q[i] for i, (k, se) in enumerate(M['C']) if k in r['d']) + .05; s /= u; i = int(np.argmax([q[i] * (k in r['d']) for i, (k, se) in enumerate(M['C'])])); return (1 if s > 0 else -1), abs(float(s)), M['C'][i]
if __name__ == '__main__':
    R = dati(('train', 'val')); print({k: (len(v), sum(1 for r in v if r['t']), sum(1 for r in v if r['tipo'] == 'comparative')) for k, v in R.items()}); M = impara(R['train']); pickle.dump(M, open(os.path.join(V, 'confronti.pkl'), 'wb')); o = []
    for r in R['val']: t, s, c = decide(M, r); o.append((s, r['t'] == t, r['t'], r['L'], r['tipo'], c, ' '.join(r['g'])))
    o.sort(key=lambda x: -x[0]); n = len(o)
    for q in (.25, .5, .75, 1): k = int(n * q); print('le più sicure', k, 'precisione', round(np.mean([x[1] for x in o[:k]]), 3), 'soglia', round(o[k - 1][0], 3))
    for x in o[::max(1, n // 25)]: print(x)
