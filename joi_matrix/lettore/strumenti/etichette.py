# Etichette di Wikidata (CC0) per tutto ciò che compare nel grafo, e notorietà (quante Wikipedia ne parlano). GPL-3.0.  Uso: python3 etichette.py noto | <lingue…>  -> v659/etichette_<L>.pkl, v659/noto.npy
import os, sys, glob, pickle, re, json, time
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
V = os.environ.get('JOI_V659', '/home/user/v659'); W = '/home/user/vere/wd'; N = W + '/nomi'
def tutti():
    z = np.load(os.path.join(V, 'grafo.npz')); t = pickle.load(open(os.path.join(V, 'grafo_testi.pkl'), 'rb')); return np.unique(np.concatenate([z['s'], z['x'][z['k'] == 0], z['n'][np.isin(z['o'], (1, 3, 5))], np.array([x[2] for x in t if isinstance(x, tuple) and x[0] == 'q'], np.int64), np.load(os.path.join(V, 'entita.npy'))]))
def leggi(p, ids):
    f = pq.ParquetFile(p)
    for g in range(f.num_row_groups): t = f.read_row_group(g, columns=['id', 'value']); t = t.filter(pc.is_in(t['id'], ids)); yield from zip(t['id'].to_pylist(), t['value'].to_pylist())
def lingua(L, ids):
    d = {}
    for x in dict.fromkeys(['mul', 'en', L]):
        for p in sorted(glob.glob(f'{N}/labels_{x}*.parquet')):
            for i, v in leggi(p, ids): d[int(i[1:]) if i[0] == 'Q' else -int(i[1:])] = v
    pickle.dump(d, open(os.path.join(V, f'etichette_{L}.pkl'), 'wb'), 4); print(L, len(d), flush=True)
if __name__ == '__main__':
    a = tutti()
    if sys.argv[1] == 'noto':
        n = np.zeros(int(a.max()) + 2, np.int16); 
        for L in ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']: x = np.array([int(x[1:]) for x in pq.read_table(f'{W}/links_{L}.parquet', columns=['id'])['id'].to_pylist() if x and x[0] == 'Q'], np.int64); x = np.unique(x[x < len(n)]); n[x] += 1
        for q, c in json.load(open(W + '/noto.json')).items():
            if int(q[1:]) < len(n): n[int(q[1:])] = max(c, n[int(q[1:])])
        np.save(os.path.join(V, 'noto.npy'), n); print('noto', len(n), int((n > 0).sum()))
    else:
        ids = pa.array([f'Q{x}' for x in a.tolist()] + [f'P{i}' for i in range(1, 13500)]); [lingua(L, ids) for L in sys.argv[1:]]
