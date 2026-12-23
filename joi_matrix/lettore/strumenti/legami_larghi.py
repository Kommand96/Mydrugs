# Entità nominate nelle domande, cercate fra i nomi di tutte le entità del grafo e delle voci (non solo quelle della 6.5.8). GPL-3.0.
# I nomi inglesi valgono in ogni lingua (titoli di film, persone), con un rango peggiore. Uso: python3 legami_larghi.py <file domande jsonl/json> <uscita> [lingue…]
# domande: [{id, q: {lingua: testo}}] -> <uscita>_<L>.pkl {id: [(entità, inizio, fine, rango, notorietà)]}; rango: 0 nome nella lingua, 1 altro nome, 2 nome inglese, 3 altro nome inglese
import os, sys, re, json, glob, pickle, collections, multiprocessing as mp
import numpy as np, pyarrow.parquet as pq
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI] + [os.path.join(QUI, '..', '..', x, 'strumenti') for x in ('vere', 'sft', 'sapere')]
from caratteristiche import gettoni; from legami import forme, apo, LG; from testi import V
W = '/home/user/vere/wd'; N = W + '/nomi'
def leggi(p, buone):
    f = pq.ParquetFile(p)
    for g in range(f.num_row_groups):
        t = f.read_row_group(g, columns=['id', 'value'], use_threads=False)
        for i, v in zip(t['id'].to_pylist(), t['value'].to_pylist()):
            if i[0] == 'Q' and v and len(v) <= 70:
                q = int(i[1:])
                if q < len(buone) and buone[q]: yield q, v
def ordina(C, noto, massimo=16):
    """{(i, j): {entità: rango}} -> le più plausibili: menzioni lunghe, nomi principali, cose note"""
    o = {}
    for (i, j), E in C.items():
        m = max(int(noto[e]) for e in E)
        for e, r in E.items(): s = 1.2 * (j - i) - .8 * r + 1.0 * np.log1p(int(noto[e])) - .3 * np.log1p(m); o[e] = max(o.get(e, (-99,)), (s, e, i, j, r, int(noto[e])))
    L = sorted(o.values(), reverse=True); ris = []; conta = collections.Counter()
    for s, e, i, j, r, n in L:                                            # una menzione tutta dentro un'altra più lunga vale meno
        if any(a <= i and j <= b and b - a > j - i for a, b in C): s -= 2.0
        ris.append((s, e, i, j, r, n))
    ris.sort(reverse=True); fin = []
    for s, e, i, j, r, n in ris:
        if conta[i, j] < 4: conta[i, j] += 1; fin.append((e, i, j, r, n))
    return fin[:massimo]
def lavora(L):
    import dati_sapere as D
    X = [d for d in DOM if d['q'].get(L)]; ng = collections.defaultdict(list); vu = set(D.vuote_domanda(L)); buone = np.load(os.path.join(V, 'buone.npy')); noto = np.load(os.path.join(V, 'noto.npy')); noto = np.pad(noto, (0, max(0, len(buone) - len(noto))))
    for q, d in enumerate(X):
        g = gettoni(d['q'][L])[:40]
        for n in range(1, min(9, len(g)) + 1):
            for i in range(len(g) - n + 1):
                if all(apo(w) in vu or w in vu for w in g[i:i + n]) or n == 1 and re.fullmatch(r'\d{1,3}', g[i]): continue
                for z in forme(g, i, i + n):
                    if len(z) > 1: ng[z].append((q, i, i + n))
    C = [collections.defaultdict(dict) for _ in X]
    def metti(q, v, r):
        for q2, i, j in ng.get(' '.join(gettoni(v)), ()):
            c = C[q2][i, j]; c[q] = min(c.get(q, 9), r)
    par = lambda k, x: sorted(glob.glob(f'{N}/{k}_{x}*.parquet'))
    for r, k, x in [(0, 'labels', L), (1, 'aliases', L), (0, 'labels', 'mul'), (1, 'aliases', 'mul')] + ([(2, 'labels', 'en'), (3, 'aliases', 'en')] if L != 'en' else []):
        for p in par(k, x):
            for q, v in leggi(p, buone): metti(q, v, r)
    for x, r in [(L, 0)] + ([('en', 2)] if L != 'en' else []):
        t = pq.read_table(f'{W}/links_{x}.parquet', columns=['id', 'title'])
        for b in t.to_batches(200000):
            for i, v in zip(b.column(0).to_pylist(), b.column(1).to_pylist()):
                if i and i[0] == 'Q' and v and int(i[1:]) < len(buone) and buone[int(i[1:])]: metti(int(i[1:]), re.sub(r'\s*\([^)]*\)\s*$', '', v), r)
    R = {d['id']: ordina(c, noto) for d, c in zip(X, C)}; pickle.dump(R, open(f'{USC}_{L}.pkl', 'wb'), 4); print(L, len(R), 'con entità', sum(map(bool, R.values())), flush=True)
if __name__ == '__main__':
    DOM = json.load(open(sys.argv[1])); USC = sys.argv[2]
    with mp.get_context('fork').Pool(int(os.environ.get('JOI_P', 2))) as p: p.map(lavora, sys.argv[3:] or LG, chunksize=1)
