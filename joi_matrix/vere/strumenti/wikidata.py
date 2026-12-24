# Fatti di Wikidata (CC0) per le entità presenti in tutte e sette le Wikipedia di Joi o nella banca della 6.5.7. GPL-3.0.
# Legge solo le colonne utili delle tabelle permutans/wikidata-* su Hugging Face. Uso: python3 wikidata.py entita | fatti | nomi
import os, sys, json, gzip, re, collections, time, multiprocessing as mp
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from rete import Remoto
V = os.environ.get('JOI_VERE', '/home/user/vere'); W = os.path.join(V, 'wd'); LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; HF = 'https://huggingface.co/datasets/permutans/'
PROP = ('P31 P279 P36 P1376 P1082 P2046 P17 P38 P37 P30 P35 P6 P610 P2044 P131 P571 P47 P2043 P4511 P2225 P474 P85 P569 P570 P19 P20 P509 P106 P26 P40 P22 P25 P27 P2048 P166 P800 P50 P57 P86 P577 P175 P161 '
        'P170 P2437 P1113 P136 P276 P195 P246 P1086 P274 P2101 P2102 P2054 P2067 P61 P1181 P2052 P2250 P3063 P2076 P2146 P2120 P2386 P2583 P225 P1034 P398 P112 P169 P159 P580 P582 P585 P1346 P1120 P1101 P84 P1619 P575 P2349 P2049 P1589 '
        'P2050 P462 P186 P403 P885 P495 P127 P176 P178 P488 P1308 P39 P2147 P138 P1103 P2283 P366 P828 P780 P2176 P1995 P3095 P2152 P921').split()
def entita():
    C = collections.Counter(); T = {}
    for L in LG:
        t = pq.read_table(os.path.join(W, f'links_{L}.parquet'), columns=['id', 'title']); C.update(t['id'].to_pylist())
        d = dict(zip(t['title'].to_pylist(), t['id'].to_pylist())); b = json.loads(gzip.open(f'/home/user/vitae/esportato/banca_{L}.json.gz').read())['a']; T[L] = [d.get(x[0]) for x in b]
    S = {k for k, v in C.items() if v == 7} | {q for l in T.values() for q in l if q}; json.dump(T, open(os.path.join(W, 'banca_q.json'), 'w')); json.dump(sorted(S), open(os.path.join(W, 'entita.json'), 'w')); print('entità', len(S))
COL = ['id', 'snaktype', 'property', 'rank', 'datavalue.id', 'datavalue.datavalue__string', 'datavalue.precision', 'datavalue.text', 'datavalue.amount', 'datavalue.unit', 'datavalue.time', 'datavalue.calendarmodel', 'datavalue_type', 'qualifiers.list.element.key', 'qualifiers.list.element.value.list.element.datavalue.time', 'qualifiers.list.element.value.list.element.datavalue.id']
def pezzo(i):
    dest = os.path.join(W, 'fatti', f'{i:02d}.json.gz')
    if os.path.exists(dest): return i, 0, 0
    S = pa.array(json.load(open(os.path.join(W, 'entita.json')))); PP = pa.array(PROP); f = Remoto(f'{HF}wikidata-claims/resolve/main/all/part-{i:02d}-of-86.parquet'); p = pq.ParquetFile(f); n = 0; t0 = time.time()
    with gzip.open(dest + '.tmp', 'wt', compresslevel=3) as o:
        for g in range(p.num_row_groups):
            r = p.metadata.row_group(g); cc = [r.column(i) for i in range(r.num_columns)]; f.anticipa([(c.dictionary_page_offset or c.data_page_offset, c.total_compressed_size) for c in cc if any(c.path_in_schema == x or c.path_in_schema.startswith(x + '.') for x in COL)])
            t = p.read_row_group(g, columns=COL, use_threads=False); m = pc.and_(pc.is_in(t['id'], S), pc.and_(pc.is_in(t['property'], PP), pc.and_(pc.equal(t['snaktype'], 'value'), pc.not_equal(t['rank'], 'deprecated')))); t = t.filter(m)
            for r in t.to_pylist():
                d = r['datavalue']; k = r['datavalue_type']; pr = d.get('precision') or {}; pr = pr.get('precision__integer') if isinstance(pr, dict) else pr
                v = d['id'] if k == 'wikibase-entityid' else [d['amount'], (d['unit'] or '').rsplit('/', 1)[-1]] if k == 'quantity' else [d['time'], pr, (d['calendarmodel'] or '').rsplit('/', 1)[-1]] if k == 'time' else d['text'] if k == 'monolingualtext' else d['datavalue__string']
                if v is None: continue
                q = {}
                for e in r['qualifiers'] or []:
                    if e['key'] in ('P585', 'P580', 'P582', 'P642', 'P518', 'P2076', 'P1552'):
                        x = [(y['datavalue'] or {}).get('time') or (y['datavalue'] or {}).get('id') for y in e['value'] or []]; q[e['key']] = x[0] if x else None
                o.write(json.dumps([r['id'], r['property'], v, 2 if r['rank'] == 'preferred' else 1, q], ensure_ascii=False) + '\n'); n += 1
    os.replace(dest + '.tmp', dest); print(i, n, 'fatti', round(f.b / 1e6), 'MB', round(time.time() - t0), 's', flush=True); return i, n, f.b
def fatti():
    os.makedirs(os.path.join(W, 'fatti'), exist_ok=True)
    with mp.get_context('spawn').Pool(int(os.environ.get('JOI_P', 6))) as p: r = list(p.imap_unordered(pezzo, range(86)))
    print('FATTO', sum(x[1] for x in r))
if __name__ == '__main__': {'entita': entita, 'fatti': fatti}[sys.argv[1]]()
