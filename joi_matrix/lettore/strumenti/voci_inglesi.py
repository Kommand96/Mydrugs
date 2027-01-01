# Testi delle voci inglesi di Wikipedia (CC BY-SA 4.0; edizioni del 20/11/2023 e del 1/3/2022) per le entità note in più lingue. GPL-3.0.
# Uso: python3 voci_inglesi.py [processi]  -> v659/voci/NNN.jsonl.gz  {t, q, n: lingue, l: lunghezza intera, x: testo fino a 12000 caratteri}
import os, sys, json, gzip, time, urllib.request, multiprocessing as mp
import numpy as np, pyarrow.parquet as pq
V = os.environ.get('JOI_V659', '/home/user/v659'); W = '/home/user/vere/wd'; HF = 'https://huggingface.co/'; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
def elenco(r, c): return [f'{HF}datasets/{r}/resolve/main/{x["path"]}' for x in json.load(urllib.request.urlopen(f'{HF}api/datasets/{r}/tree/main/{c}', timeout=60)) if x['path'].endswith('.parquet')]
def titoli():
    n = np.zeros(160_000_000, np.int8)
    for L in LG: x = np.unique(np.array([int(x[1:]) for x in pq.read_table(f'{W}/links_{L}.parquet', columns=['id'])['id'].to_pylist() if x and x[0] == 'Q'], np.int64)); n[x[x < len(n)]] += 1
    n[np.load(os.path.join(V, 'entita.npy'))] |= 16                                    # già nel grafo
    t = pq.read_table(f'{W}/links_en.parquet', columns=['id', 'title']); o = {}
    for q, x in zip(t['id'].to_pylist(), t['title'].to_pylist()):
        if q and q[0] == 'Q' and int(q[1:]) < len(n) and n[int(q[1:])] >= 2: o[x] = (int(q[1:]), int(n[int(q[1:])]))
    return o
def uno(a):
    i, u = a; o1 = f'{V}/voci/{i:03d}.jsonl.gz'
    if os.path.exists(o1): return 0
    p = f'{V}/voci/{i}.parquet'; n = 0
    for k in range(6):
        try: urllib.request.urlretrieve(u, p); f = pq.ParquetFile(p); break
        except Exception as e: err = e; time.sleep(4 * (k + 1))
    else: raise err
    with gzip.open(o1 + '.p', 'wt', compresslevel=3) as o:
        for b in f.iter_batches(4096, columns=['title', 'text']):
            for j, t in enumerate(b.column(0).to_pylist()):
                q = T.get(t)
                if not q: continue
                x = b.column(1)[j].as_py()
                if q[1] < 16 and len(x) < 6000 * (4 - min(q[1], 3)): continue                       # poco nota: solo se la voce inglese è lunga
                o.write(json.dumps({'t': t, 'q': q[0], 'n': q[1] & 15, 'l': len(x), 'x': x[:12000]}, ensure_ascii=False) + '\n'); n += 1
    os.rename(o1 + '.p', o1); os.remove(p); print(i, n, flush=True); return n
if __name__ == '__main__':
    os.makedirs(V + '/voci', exist_ok=True); T = titoli(); print(len(T), flush=True); E = [(i, u) for i, u in enumerate(elenco('wikimedia/wikipedia', '20231101.en'))] + [(100 + i, u) for i, u in enumerate(elenco('legacy-datasets/wikipedia', 'data/20220301.en'))]
    with mp.get_context('fork').Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as p: print('FINE', sum(p.imap_unordered(uno, E)))
