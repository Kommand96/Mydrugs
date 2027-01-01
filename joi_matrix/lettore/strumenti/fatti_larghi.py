# Fatti di Wikidata (CC0) per molte più entità e relazioni della 6.5.8, con i qualificatori che servono (ruolo interpretato, ordine, opera premiata, date). GPL-3.0.
# Uso: python3 fatti_larghi.py [processi]  -> v659/fatti/NN.jsonl.gz
import os, sys, json, gzip, time, collections, multiprocessing as mp
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', '..', 'vere', 'strumenti'))
from rete import Remoto; from wikidata import PROP, COL, HF
V = os.environ.get('JOI_V659', '/home/user/v659'); W = '/home/user/vere/wd'; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
ALTRE = ('P54 P69 P527 P463 P179 P361 P674 P1441 P607 P710 P155 P156 P108 P102 P264 P272 P162 P58 P413 P641 P118 P115 P286 P1411 P551 P749 P355 P452 P1056 P144 P4969 P364 P407 P840 P915 P451 P3373 P1038 P3448 P101 P412 P1303 P737 '
         'P241 P598 P410 P1196 P119 P172 P140 P1559 P1477 P742 P1449 P1350 P1351 P2130 P2142 P2769 P123 P437 P400 P408 P1435 P149 P177 P137 P931 P200 P201 P205 P206 P4552 P59 P376 P397 P1191 P8345 P1434 P793 P1444 P1427 P1344 P1923 P991 '
         'P726 P541 P1365 P1366 P629 P747 P175 P676 P1877 P658 P406 P3301 P449 P1431 P371 P2348 P135 P88 P941 P1542 P1478 P780 P924 P2293 P1060 P1557 P163 P237 P94 P1546 P1906 P1313 P194 P122 P2184 P35 P1448 P2561 P1705 P1549 P2521 P1622 P610 P2927 P3000 P2048 P1538 P2196 P2139 P2295 P1128 P3602 P2389 P859 P1716 P121 P3764 P516 P617 P729 P730').split()
Q = {'P585', 'P580', 'P582', 'P642', 'P518', 'P2076', 'P1552', 'P453', 'P4633', 'P1545', 'P1686', 'P1365', 'P1366', 'P768', 'P2868', 'P3831', 'P407', 'P291'}
C2 = COL + ['qualifiers.list.element.value.list.element.datavalue.datavalue__string']; PP = pa.array(sorted(set(PROP) | set(ALTRE)))
def entita():
    p = os.path.join(V, 'entita.npy')
    if not os.path.exists(p):
        a, n = np.unique(np.concatenate([np.unique(np.array([int(x[1:]) for x in pq.read_table(f'{W}/links_{L}.parquet', columns=['id'])['id'].to_pylist() if x and x[0] == 'Q'], np.int64)) for L in LG]), return_counts=True)
        np.save(p, np.unique(np.concatenate([a[n >= 4], np.array([int(x[1:]) for x in json.load(open(f'{W}/entita.json'))], np.int64)])))
    return np.load(p)
def pezzo(i):
    dest = os.path.join(V, 'fatti', f'{i:02d}.jsonl.gz')
    if os.path.exists(dest): return i, 0, 0
    f = Remoto(f'{HF}wikidata-claims/resolve/main/all/part-{i:02d}-of-86.parquet'); p = pq.ParquetFile(f); n = 0; t0 = time.time()
    with gzip.open(f'{dest}.{os.getpid()}.tmp', 'wt', compresslevel=2) as o:
        for g in range(p.num_row_groups):
            r = p.metadata.row_group(g); cc = [r.column(i) for i in range(r.num_columns)]; f.anticipa([(c.dictionary_page_offset or c.data_page_offset, c.total_compressed_size) for c in cc if any(c.path_in_schema == x or c.path_in_schema.startswith(x + '.') for x in C2)])
            t = p.read_row_group(g, columns=C2, use_threads=False); t = t.filter(pc.and_(pc.is_in(t['id'], S), pc.and_(pc.is_in(t['property'], PP), pc.and_(pc.equal(t['snaktype'], 'value'), pc.not_equal(t['rank'], 'deprecated')))))
            for r in t.to_pylist():
                d = r['datavalue']; k = r['datavalue_type']; pr = d.get('precision') or {}; pr = pr.get('precision__integer') if isinstance(pr, dict) else pr
                v = d['id'] if k == 'wikibase-entityid' else [d['amount'], (d['unit'] or '').rsplit('/', 1)[-1]] if k == 'quantity' else [d['time'], pr, (d['calendarmodel'] or '').rsplit('/', 1)[-1]] if k == 'time' else d['text'] if k == 'monolingualtext' else d['datavalue__string']
                if v is None: continue
                q = {}
                for e in r['qualifiers'] or []:
                    if e['key'] in Q:
                        x = [(y['datavalue'] or {}).get('time') or (y['datavalue'] or {}).get('id') or (y['datavalue'] or {}).get('datavalue__string') for y in e['value'] or []]
                        if x and x[0]: q[e['key']] = x[0] if len(x) == 1 else x[:4]
                o.write(json.dumps([r['id'], r['property'], v, 2 if r['rank'] == 'preferred' else 1, q], ensure_ascii=False, separators=(',', ':')) + '\n'); n += 1
    os.replace(f'{dest}.{os.getpid()}.tmp', dest); print(i, n, 'fatti', round(f.b / 1e6), 'MB', round(time.time() - t0), 's', flush=True); return i, n, f.b
if __name__ == '__main__':
    os.makedirs(os.path.join(V, 'fatti'), exist_ok=True); S = pa.array([f'Q{x}' for x in entita().tolist()]); print(len(S), 'entità', len(PP), 'relazioni', flush=True)
    with mp.get_context('fork').Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as p: r = list(p.imap_unordered(pezzo, range(86)[::-1 if len(sys.argv) > 2 else 1]))
    print('FATTO', sum(x[1] for x in r))
