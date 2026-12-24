# Tabella dei fatti per la pagina, dai pezzi letti da wikidata.py (CC0). GPL-3.0.  Uso: python3 fatti.py tabella | nomi
#   tabella -> wd/tabella.pkl   (entità, proprietà, valori scelti: attuali, preferiti, i più recenti)      nomi -> wd/nomi_<L>.pkl (etichetta, altri nomi, chiavi normalizzate)
import os, sys, json, gzip, glob, re, collections, pickle, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
from caratteristiche import gettoni
V = os.environ.get('JOI_VERE', '/home/user/vere'); W = os.path.join(V, 'wd'); LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
ORA = set('P35 P6 P169 P488 P36 P38 P1308 P17 P37 P159 P127 P131 P30 P85 P26 P112'.split())            # si tolgono i valori con una data di fine
UNO = set('P1082 P2046 P2044 P2048 P2043 P4511 P2225 P569 P570 P571 P577 P585 P580 P582 P2101 P2102 P2054 P2067 P2052 P2250 P3063 P2076 P2146 P2120 P2386 P2583 P2437 P1113 P1619 P575 P246 P1086 P274 P225 P19 P20 P22 P25 P1120 P1101 P2049 P1181 P474 P2147'.split())
FUORI = set('P39 P921 P279 P2349 P2152 P1995 P3095 P1589 P2050 P1103 P195'.split()); MASSIMO = 8
def tabella():
    N = json.load(open(os.path.join(W, 'noto.json'))); F = collections.defaultdict(list)
    for p in sorted(glob.glob(os.path.join(W, 'fatti', '*.json.gz'))):
        for l in gzip.open(p, 'rt'):
            s, pr, v, r, q = json.loads(l)
            if pr not in FUORI: F[(s, pr)].append((v, r, q))
    T = {}; tolti = collections.Counter()
    for (s, pr), vv in F.items():
        if pr == 'P37':                                                  # lingue ufficiali solo in una parte del paese (P518): fuori
            vv = [x for x in vv if not x[2].get('P518')]
            if not vv: continue
        if pr in ORA:
            a = [x for x in vv if not x[2].get('P582')]
            if a and pr != 'P26': vv = a
        if any(x[1] == 2 for x in vv): vv = [x for x in vv if x[1] == 2]
        if pr == 'P1082': vv = sorted(vv, key=lambda x: x[2].get('P585') or '', reverse=True)
        elif pr in ('P569', 'P570', 'P571', 'P577', 'P585', 'P580', 'P582'):
            m = max(min(x[0][1] or 0, 11) for x in vv); vv = [x for x in vv if min(x[0][1] or 0, 11) == m]
            if pr == 'P577': vv = sorted(vv, key=lambda x: x[0][0])
        elif pr == 'P2046' : vv = sorted(vv, key=lambda x: x[2].get('P585') or '', reverse=True)
        elif pr == 'P1346' or pr == 'P31': vv = vv[-MASSIMO:]
        o = []
        for v, _, q in vv[:1 if pr in UNO else MASSIMO]:
            y = (q.get('P585') or '')[1:5] if pr == 'P1082' else ''
            if (v, y) not in o: o.append((v, y))
        T.setdefault(s, {})[pr] = o
    utili = {s: d for s, d in T.items() if set(d) - {'P31'}}; ent = sorted(utili, key=lambda s: (-N.get(s, 0), int(s[1:]))); val = {v for d in utili.values() for vv in d.values() for v, _ in vv if isinstance(v, str) and re.fullmatch(r'Q\d+', v)}
    ext = sorted(val - set(ent), key=lambda s: int(s[1:])); unita = collections.Counter(v[1] for d in utili.values() for vv in d.values() for v, _ in vv if isinstance(v, list) and len(v) == 2)
    pickle.dump({'ent': ent, 'extra': ext, 'fatti': utili, 'noto': N, 'unita': unita}, open(os.path.join(W, 'tabella.pkl'), 'wb'), 4)
    print('entità', len(ent), 'altri valori', len(ext), 'fatti', sum(len(v) for d in utili.values() for v in d.values())); print(unita.most_common(60))
def leggi(p, ids):
    import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
    t = pq.read_table(p, columns=['id', 'value']); t = t.filter(pc.is_in(t['id'], ids)); return zip(t['id'].to_pylist(), t['value'].to_pylist())
def nomi(L):
    import pyarrow as pa, pyarrow.parquet as pq
    T = pickle.load(open(os.path.join(W, 'tabella.pkl'), 'rb')); E = T['ent'] + T['extra']; ent = set(T['ent']); ids = pa.array(E + [p for p in {p for d in T['fatti'].values() for p in d}]); lab, ali = {}, collections.defaultdict(list); n = os.path.join(W, 'nomi')
    for x in ['mul', 'en', L]:
        for p in sorted(glob.glob(f'{n}/labels_{x}*.parquet')): lab.update(leggi(p, ids))
    mul = dict(leggi(f'{n}/labels_mul.parquet', ids))
    for x in [L, 'mul']:
        for p in sorted(glob.glob(f'{n}/aliases_{x}*.parquet')):
            for i, v in leggi(p, ids): ali[i].append(v)
    t = pq.read_table(os.path.join(W, f'links_{L}.parquet'), columns=['id', 'title']); tit = {i: re.sub(r'\s*\([^)]*\)\s*$', '', x) for i, x in zip(t['id'].to_pylist(), t['title'].to_pylist()) if i in ent}
    K = {}
    for i in T['ent']:
        s = {}
        for r, x in enumerate([lab.get(i), tit.get(i), mul.get(i)] + ali.get(i, [])[:14]):
            if not x or len(x) > 70: continue
            k = ' '.join(gettoni(x))
            if len(k) > 1 and k not in s: s[k] = 0 if r < 3 else 1               # 0 nome principale, 1 altro nome
        K[i] = s
    pickle.dump({'lab': {i: lab.get(i) or tit.get(i) for i in lab.keys() | tit.keys()}, 'k': K}, open(os.path.join(W, f'nomi_{L}.pkl'), 'wb'), 4); print(L, 'etichette', len(lab), 'chiavi', sum(len(x) for x in K.values()), flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'tabella': tabella()
    else:
        with mp.get_context('fork').Pool(2) as p: p.map(nomi, LG, chunksize=1)
