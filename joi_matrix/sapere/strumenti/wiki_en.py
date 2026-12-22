# La Wikipedia inglese dentro MixtureVitae-v1 è solo una parte: le voci di base che mancano (titolo in ConceptNet con almeno 2 sinonimi) vengono
# dalla copia ufficiale wikimedia/wikipedia 20231101.en (CC BY-SA 3.0, ammette la 4.0). Uso: python3 wiki_en.py  -> wiki/wiki-w<n>_en.jsonl.gz
import os, sys, re, json, gzip, pickle, time, urllib.request, multiprocessing as mp
import pyarrow.parquet as pq
V = os.environ.get('JOI_VITAE', '/home/user/vitae'); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flusso.py')).read()
exec('import re\n' + src[src.index('D={'):src.index('PAR=re.compile')]); PAR = re.compile(r'\s*\([^)]*\)\s*$')
def uno(i):
    amb, gr = pickle.load(open(os.path.join(V, 'ambiti_en.pkl'), 'rb')); p = os.path.join(V, f'w{i}.parquet'); n = 0
    for k in range(5):
        try: urllib.request.urlretrieve(f'https://huggingface.co/datasets/wikimedia/wikipedia/resolve/main/20231101.en/train-{i:05d}-of-00041.parquet', p); break
        except Exception as e: time.sleep(5 * (k + 1))
    with gzip.open(os.path.join(V, 'wiki', f'wiki-w{i}_en.jsonl.gz'), 'wt', compresslevel=2) as o:
        for b in pq.ParquetFile(p).iter_batches(4096, columns=['title', 'text']):
            for j, t in enumerate(b.column(0).to_pylist()):
                if gr.get(PAR.sub('', t).lower().replace(' ', '_'), 0) < 2: continue
                x = b.column(1)[j].as_py()
                if len(x) < 250: continue
                o.write(json.dumps({'t': t, 'c': 1 | (2 if D['en'].search(x[:260]) else 0), 'x': x[:7000]}, ensure_ascii=False) + '\n'); n += 1
    os.remove(p); print(i, n, flush=True); return n
if __name__ == '__main__':
    with mp.get_context('fork').Pool(4) as p: print('FINE', sum(p.imap_unordered(uno, range(41))))
