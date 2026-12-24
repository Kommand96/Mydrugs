# Entità di Wikidata nominate nelle domande umane (addestramento e validazione), con gli stessi nomi che avrà la pagina. GPL-3.0.
# Uso: python3 legami.py  -> v659/legami_<L>.pkl  {id: [(entità, inizio, fine, altro nome?, notorietà)]}  (posizioni nei gettoni)
import os, sys, re, json, pickle, collections, multiprocessing as mp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', 'vere', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti'), os.path.join(QUI, '..', '..', 'sapere', 'strumenti')]
from caratteristiche import gettoni
V, W = os.environ.get('JOI_V659', '/home/user/v659'), os.path.join(os.environ.get('JOI_VERE', '/home/user/vere'), 'wd'); LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
apo = lambda w: re.sub(r"^\w{1,5}'(?=\w\w)", '', w)
def forme(g, i, j):
    """modi in cui i gettoni i..j possono essere un nome: com'è, senza articolo apostrofato, senza genitivo"""
    o = g[i:j]; return {' '.join(o), ' '.join([apo(o[0])] + o[1:]), ' '.join(o[:-1] + [re.sub(r"'s?$", '', o[-1])])} | ({re.sub(r"'s?$", '', apo(o[0]))} if j - i == 1 else set())
def scegli(C, vu, noto, massimo=12):
    """C: {(i, j): {entità: altro nome}}  -> le menzioni più lunghe prima; dentro la stessa, le più note"""
    o = []; visti = set()
    for (i, j), E in sorted(C.items(), key=lambda x: (x[0][0] - x[0][1], x[0][0])):
        for e, al in sorted(E.items(), key=lambda x: (x[1], -noto.get(x[0], 0)))[:4]:
            if e not in visti: visti.add(e); o.append((e, i, j, al, noto.get(e, 0)))
    dentro = lambda x: any(y[1] <= x[1] and x[2] <= y[2] and (y[2] - y[1]) > (x[2] - x[1]) for y in o)
    o.sort(key=lambda x: (dentro(x), -(x[2] - x[1]) * 3 - x[4] / 10 + 2 * x[3])); return o[:massimo]
def lavora(L):
    import domande_vere as Q, dati_sapere as D
    X = [d for d in (json.loads(l) for l in open(os.path.join(Q.V, 'legate.jsonl'))) if d['p'] != 'test' and d['q'].get(L)]; ng = collections.defaultdict(list); vu = set(D.vuote_domanda(L))
    for q, d in enumerate(X):
        g = gettoni(d['q'][L])[:40]
        for n in range(1, min(9, len(g)) + 1):
            for i in range(len(g) - n + 1):
                if all(apo(w) in vu or w in vu for w in g[i:i + n]) or n == 1 and re.fullmatch(r'\d{1,4}', g[i]): continue
                for z in forme(g, i, i + n):
                    if len(z) > 1: ng[z].append((q, i, i + n))
    K = pickle.load(open(os.path.join(W, f'nomi_{L}.pkl'), 'rb'))['k']; noto = json.load(open(os.path.join(W, 'noto.json'))); C = [collections.defaultdict(dict) for _ in X]
    for e, k in K.items():
        for x, r in k.items():
            for q, i, j in ng.get(x, ()): C[q][i, j][e] = min(C[q][i, j].get(e, 9), r)
    R = {d['id']: scegli(c, vu, noto) for d, c in zip(X, C)}; pickle.dump(R, open(os.path.join(V, f'legami_{L}.pkl'), 'wb'), 4); print(L, len(R), 'con almeno una entità', sum(map(bool, R.values())), flush=True)
if __name__ == '__main__':
    with mp.get_context('fork').Pool(2) as p: p.map(lavora, sys.argv[1:] or LG, chunksize=1)
