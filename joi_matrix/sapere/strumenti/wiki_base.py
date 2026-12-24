# MixtureVitae-v1 contiene solo una parte di Wikipedia. Le voci di base che mancano (titolo collegato in ConceptNet) vengono dalle copie
# wikimedia/wikipedia 20231101 (sette lingue) e, per l'inglese, anche legacy-datasets/wikipedia 20220301.en: nella prima mancano «Water», «Heart», «Tornado»…
# Entrambe CC BY-SA 3.0, che ammette la 4.0. Uso: python3 wiki_base.py  -> wiki/wiki-w<n>_<lingua>.jsonl.gz
import os, sys, re, json, gzip, pickle, time, urllib.request, multiprocessing as mp
import pyarrow.parquet as pq
V = os.environ.get('JOI_VITAE', '/home/user/vitae'); src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flusso.py')).read()
exec('import re\n' + src[src.index('D={'):src.index('PAR=re.compile')]); PAR = re.compile(r'\s*\([^)]*\)\s*$'); HF = 'https://huggingface.co/'
def elenco(rep, cart):
    return [f'{HF}datasets/{rep}/resolve/main/{x["path"]}' for x in json.load(urllib.request.urlopen(f'{HF}api/datasets/{rep}/tree/main/{cart}', timeout=60)) if x['path'].endswith('.parquet')]
def uno(a):
    L, i, u = a; o1 = os.path.join(V, 'wiki', f'wiki-w{i}_{L}.jsonl.gz')
    if os.path.exists(o1): return 0
    amb, gr = pickle.load(open(os.path.join(V, f'ambiti_{L}.pkl'), 'rb')); p = os.path.join(V, f'w{L}{i}.parquet'); n = 0; minimo = 2 if L == 'en' else 1
    for k in range(6):
        try: urllib.request.urlretrieve(u, p); f = pq.ParquetFile(p); break
        except Exception as e: err = e; time.sleep(5 * (k + 1))
    else: raise err
    with gzip.open(o1 + '.parziale', 'wt', compresslevel=2) as o:
        for b in f.iter_batches(4096, columns=['title', 'text']):
            for j, t in enumerate(b.column(0).to_pylist()):
                if gr.get(PAR.sub('', t).lower().replace(' ', '_'), 0) < minimo: continue
                x = b.column(1)[j].as_py()
                if len(x) < 250: continue
                o.write(json.dumps({'t': t, 'c': 1 | (2 if D[L].search(x[:260]) else 0), 'x': x[:7000]}, ensure_ascii=False) + '\n'); n += 1
    os.rename(o1 + '.parziale', o1); os.remove(p); print(L, i, n, flush=True); return n
if __name__ == '__main__':
    T = [('en', i, u) for i, u in enumerate(elenco('wikimedia/wikipedia', '20231101.en'))] + [('en', 100 + i, u) for i, u in enumerate(elenco('legacy-datasets/wikipedia', 'data/20220301.en'))]
    for L in ('it', 'es', 'fr', 'de', 'nl', 'pt'): T += [(L, i, u) for i, u in enumerate(elenco('wikimedia/wikipedia', '20231101.' + L))]
    print(len(T), 'file', flush=True)
    with mp.get_context('fork').Pool(4) as p: print('FINE', sum(p.imap_unordered(uno, T)))
