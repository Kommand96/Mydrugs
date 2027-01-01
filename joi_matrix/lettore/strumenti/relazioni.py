# Quali righe di scheda contengono la risposta, per ogni domanda di addestramento e validazione: uno o due passi dalle entità nominate. GPL-3.0.  Uso: python3 relazioni.py -> v659/relazioni.pkl
import os, sys, pickle, collections, multiprocessing as mp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from schede import Grafo, V; from dati_lettore import trova; from functools import lru_cache
@lru_cache(20000)
def righe(q): return G.righe(q)
def giusta(r, x):
    """la riga risponde? per entità si guarda il valore, altrimenti il testo"""
    p, t, sp = r
    if x['e']:
        for a, b, i in sp:
            if i >= 0 and ((int(G.s[i]) if p < 0 else int(G.x[i]) if G.k[i] == 0 else -1) in x['e'] or p == 161 and G.o[i] == 1 and int(G.n[i]) in x['e']): return True
        return False
    al = x['a'] or x['w']; return any(any(a < d and c < b for a, b, _ in sp) or True for c, d in trova(t, al)) if al else False
def uno(a):
    i, x, E = a; uno_, due = [], []
    for r, e in enumerate(E[:8]):
        for R in righe(e):
            if giusta(R, x): uno_.append((r, e, R[0]))
    if not uno_:
        for r, e in enumerate(E[:2]):
            for p, t, sp in righe(e):
                if len(sp) > 3 or p in (31, 17, -31, 27, 495, 106, 30, 641, 136): continue
                for _, _, f in sp:
                    if f < 0 or p > 0 and G.k[f] != 0: continue
                    e2 = int(G.s[f]) if p < 0 else int(G.x[f])
                    if e2 == e: continue
                    for R in righe(e2):
                        if giusta(R, x): due.append((r, e, p, e2, R[0]))
    return i, x['p'], x['f'], uno_, due[:40]
if __name__ == '__main__':
    G = Grafo().etichette(); O = pickle.load(open(os.path.join(V, 'oro.pkl'), 'rb')); C = {L: pickle.load(open(os.path.join(V, f'leg/tv_{L}.pkl'), 'rb')) for L in ('en', 'it', 'de')}; J = []
    for i, x in O.items():
        v = collections.Counter()
        for L in C:
            for r, e in enumerate(C[L].get(i, [])[:8]): v[e[0]] += (3 if L == 'en' else 1) / (1 + r)
        J.append((i, x, [e for e, _ in v.most_common(8)]))
    if len(sys.argv) > 1: J = J[::int(sys.argv[1])]
    with mp.get_context('fork').Pool(int(os.environ.get('JOI_P', 2))) as p: R = p.map(uno, J, chunksize=50)
    if len(sys.argv) < 2: pickle.dump(R, open(os.path.join(V, 'relazioni.pkl'), 'wb'), 4)
    c = collections.defaultdict(lambda: [0, 0, 0]); k = collections.Counter()
    for i, p, f, u, d in R: z = c[p, f]; z[0] += 1; z[1] += bool(u); z[2] += bool(u or d); k.update({x[2] for x in u})
    print({a: (n, round(b / n, 3), round(d / n, 3)) for a, (n, b, d) in c.items()}); print([(p, G and (G.lab.get(-abs(p)) or p), n) for p, n in k.most_common(70)])
