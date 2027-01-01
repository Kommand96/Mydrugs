# Porta nella pagina il grafo largo dei fatti e i nomi in sette lingue (Wikidata, CC0). GPL-3.0.  Uso: python3 esporta_grafo.py scegli | grafo | nomi [lingue]   -> v659/pagina/*.bin.gz, v659/scelte.npz
# I nomi inglesi sono comuni a tutte le lingue; per ogni altra lingua si scrivono solo quelli diversi.
import os, sys, re, json, glob, gzip, pickle, collections, multiprocessing as mp
import numpy as np, pyarrow.parquet as pq
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI] + [os.path.join(QUI, '..', '..', x, 'strumenti') for x in ('vere', 'sft', 'sapere')]
from caratteristiche import fnv, gettoni; from esporta_fatti import testa, allinea, U, UI, UL; from schede import NOMI, INV, FUORI, LUNGHI, DATA_DI, V; from legami import LG
W = '/home/user/vere/wd'; N = W + '/nomi'; P = os.path.join(V, 'pagina'); scrivi = lambda n, b: (open(os.path.join(P, n), 'wb').write(gzip.compress(b, 9, mtime=0)), print(n, round(os.path.getsize(os.path.join(P, n)) / 1e6, 1), 'MB', len(b) / 1e6, flush=True))
# per le entità poco note si tengono solo le relazioni che le persone chiedono (misurato sull'addestramento con utili.py)
UTILI = {175, 39, 527, 674, 179, 800, 161, 57, 577, 86, 50, 138, 162, 1346, 6, 35, 463, 361, 26, 40, 22, 25, 793, 144, 4969, 155, 156, 276, 54, 166, 1411, 112, 58, 170, 8345, 1441, 840, 178, 176, 61, 118, 286, 115, 159, 710, 607, 495, 127, 749, 571, 580, 582, 585, 31, 1113, 2437}
SOTTO = 7
def scegli():
    z = np.load(os.path.join(V, 'grafo.npz')); s, p, k, x, n, o = (z[c] for c in ('s', 'p', 'k', 'x', 'n', 'o')); noto = np.load(os.path.join(V, 'noto.npy')); lab = pickle.load(open(os.path.join(V, 'etichette_en.pkl'), 'rb')); L = np.zeros(len(noto), bool); q = np.array([i for i in lab if 0 <= i < len(noto)], np.int64); L[q] = True
    # comuni, specie, asteroidi, galassie poco noti: fuori
    noia = {484170, 16521, 3863, 318, 15284, 262166, 747074, 532, 1115575, 2039348, 3184121, 486972, 1549591, 4167410, 4167836, 13406463, 667509, 203300, 5084, 123964505, 67206691, 523, 13442814, 7318358, 101352, 202444, 11266439, 70208, 498162, 2154519, 1134686, 640364, 21672098, 2074737, 3558970, 1500350, 13100073, 27676428, 24764}
    brutti = np.unique(s[(p == 31) & (k == 0) & np.isin(x, list(noia))]); ut = np.zeros(14000, bool); ut[list(UTILI)] = True; fu = np.zeros(14000, bool); fu[[f for f in FUORI if f != 131]] = True; b = np.zeros(len(noto), bool); b[brutti] = True
    ok = L[s] & ~fu[p] & ((noto[s] >= 14) | (noto[s] >= SOTTO) & ~b[s] | ~b[s] & ut[p]); ok &= (k != 0) | (x < len(noto)) & L[np.minimum(x, len(noto) - 1)]
    sv = noto[s] < SOTTO; solo31 = np.ones(len(noto), bool); solo31[s[ok & (p != 31)]] = False; ok &= ~(sv & solo31[s]); i = np.flatnonzero(ok); su = np.unique(s[i]); og = np.unique(np.concatenate([x[i][k[i] == 0], n[i][np.isin(o[i], (1, 3, 5))]])); og = og[(og < len(noto))]; og = og[L[og]]; t = np.unique(np.concatenate([su, og])); ord_ = np.lexsort((t, -noto[t].astype(int))); E = t[ord_]
    S = np.zeros(len(noto), bool); S[su] = True; E = np.concatenate([E[S[E]], E[~S[E]]]); print('fatti', len(i), 'soggetti', len(su), 'con etichetta', len(E)); np.savez(os.path.join(V, 'scelte.npz'), i=i, E=E, ns=len(su)); print('noto >= 7:', int((noto[su] >= 7).sum()))
def grafo():
    c = np.load(os.path.join(V, 'scelte.npz')); I, E, ns = c['i'], c['E'], int(c['ns']); z = np.load(os.path.join(V, 'grafo.npz')); T = pickle.load(open(os.path.join(V, 'grafo_testi.pkl'), 'rb')); noto = np.load(os.path.join(V, 'noto.npy')); ix = np.full(len(noto), -1, np.int64); ix[E] = np.arange(len(E)); lab = pickle.load(open(os.path.join(V, 'etichette_en.pkl'), 'rb'))
    s, p, k, x, a, b, n, o = (z[q][I] for q in 's p k x a b n o'.split()); s = ix[s]; g = np.argsort(s, kind='stable'); s, p, k, x, a, b, n, o = (v[g] for v in (s, p, k, x, a, b, n, o)); R = [int(q) for q, _ in collections.Counter(p.tolist()).most_common()]; assert len(R) < 256; ri = np.zeros(14000, np.uint8); ri[R] = np.arange(len(R)); X = np.zeros(len(x), np.int64); e = k == 0; X[e] = ix[x[e]]; Q, D, ST = {}, {}, {}
    un, ul = {}, []; via = np.zeros(len(x), bool)
    for j in np.flatnonzero(~e):
        t = T[x[j]]
        if k[j] == 1:
            u = f'Q{t[2]}' if t[2] else '1'; v = t[1]
            if u in U: m, f, sh = U[u]; v = float(f'{v * f + sh:.4g}') if f != 1 or sh else v
            else: m = '§' + (lab.get(t[2]) or '')
            if m not in un: un[m] = len(ul); ul.append(m)
            X[j] = Q.setdefault((v, un[m]), len(Q))
        elif k[j] == 2: X[j] = D.setdefault(t[1:], len(D)); via[j] = abs(t[1]) > 2e9
        else: X[j] = ST.setdefault(t.replace('\n', ' '), len(ST))
    hn = (o > 0) & ((~np.isin(o, (1, 3, 5))) | (ix[np.clip(n, 0, len(ix) - 1)] >= 0)); nn = np.array([ix[n[j]] if o[j] in (1, 3, 5) else ST.setdefault(T[n[j]].replace('\n', ' '), len(ST)) for j in np.flatnonzero(hn)], np.int64); o = np.where(hn, o, 0); t = ~via; cu = np.concatenate([[0], np.cumsum(t)]); off = cu[np.searchsorted(s, np.arange(ns + 1))]; ni = cu[np.flatnonzero(hn)]; Q, D = list(Q), list(D)
    assert len(ul) < 65536; m = {'N': ns, 'M': len(E), 'F': int(t.sum()), 'Q': len(Q), 'D': len(D), 'G': len(ni), 'rel': R, 'nomi': {str(r): NOMI.get(r) or lab.get(-r) or str(r) for r in R}, 'inv': {str(r): INV[r] for r in R if r in INV}, 'fuori': [f for f in FUORI], 'lunghi': {str(a): b for a, b in LUNGHI.items()}, 'dataDi': list(DATA_DI), 'unita': ul}
    st = '\n'.join(ST).encode(); m['S'] = len(st); A = [np.array(off, '<u4'), np.array(X[t], '<u4'), np.array([q[0] for q in Q], '<f8'), np.array(E, '<u4'), np.array([max(-2000000000, min(2000000000, d[0])) for d in D], '<i4'), np.array(ni, '<u4'), np.array(nn, '<u4'), np.array([d[1] * 100 + d[2] for d in D], '<u2'), np.array([q[1] for q in Q], '<u2'), np.array(a[t], '<i2'), np.array(b[t], '<i2'), ri[p[t]], (k | o << 2)[t].astype(np.uint8), np.array([min(d[3], 11) for d in D], 'u1'), np.minimum(noto[E], 255).astype(np.uint8)]
    scrivi('grafo.bin.gz', testa(m) + allinea(A) + st)
def righe(p, buone, solo=None):
    f = pq.ParquetFile(p)
    for g in range(f.num_row_groups):
        t = f.read_row_group(g, columns=['id', 'value'], use_threads=False)
        for i, v in zip(t['id'].to_pylist(), t['value'].to_pylist()):
            if i[0] == 'Q' and v and len(v) <= 90:
                q = int(i[1:])
                if q < len(buone) and buone[q] >= 0: yield int(buone[q]), v
par = lambda k, x: sorted(glob.glob(f'{N}/{k}_{x}*.parquet'))
def raccogli(L, ix, ns, noto, E):
    """etichetta e altri nomi nella lingua L (senza ripieghi)"""
    lab, al = {}, collections.defaultdict(list)
    for p in par('labels', L): lab.update(righe(p, ix))
    for p in par('aliases', L):
        for i, v in righe(p, ix):
            if i < ns and noto[E[i]] >= 7 and len(al[i]) < 14: al[i].append(v)
    t = pq.read_table(f'{W}/links_{L}.parquet', columns=['id', 'title'])
    for b in t.to_batches(200000):
        for q, v in zip(b.column(0).to_pylist(), b.column(1).to_pylist()):
            if q and q[0] == 'Q' and v and int(q[1:]) < len(ix) and 0 <= ix[int(q[1:])] < ns: al[int(ix[int(q[1:])])].insert(0, ('t', re.sub(r'\s*\([^)]*\)\s*$', '', v)))
    return lab, al
chiave = lambda v: ' '.join(gettoni(v)); fiume = re.compile(r'^(?:rio|fiume|fleuve|riviere) (.{4,})$|^(.{4,}) river$')
def chiavi(i, lab, al):
    o = {}
    for v, r in ([(lab, 0)] if lab else []) + [(v[1], 0) if isinstance(v, tuple) else (v, 1) for v in al]:
        if len(v) > 70: continue
        k = chiave(v)
        if len(k) > 1 and k not in o: o[k] = r
        m = fiume.match(k)
        if m: o.setdefault(m[1] or m[2], 1)
    return o
def nomi(L):
    import dati_sapere as S
    c = np.load(os.path.join(V, 'scelte.npz')); E, ns = c['E'], int(c['ns']); noto = np.load(os.path.join(V, 'noto.npy')); ix = np.full(len(noto), -1, np.int64); ix[E] = np.arange(len(E)); en = pickle.load(open(os.path.join(V, 'etichette_en.pkl'), 'rb')); base = os.path.join(V, 'nomi_comuni.pkl')
    if L == 'en':
        lab, al = raccogli('en', ix, ns, noto, E); mul, am = raccogli_mul(ix, ns, noto, E); K = {}
        for i in range(ns):
            o = chiavi(i, en.get(int(E[i])), al.get(i, []) + am.get(i, []))
            if i in mul: o.setdefault(chiave(mul[i]), 0)
            K[i] = o
        pickle.dump(K, open(base, 'wb'), 4); tt = [(en.get(int(q)) or '').replace('\n', ' ') for q in E]
    else:
        C = pickle.load(open(base, 'rb')); lab, al = raccogli(L, ix, ns, noto, E); K = {}; tt = []
        for i in range(ns):
            o = chiavi(i, lab.get(i), al.get(i, [])); c = C[i]; K[i] = {k: r for k, r in o.items() if not (k in c and (c[k] == r or c[k] == 0))}      # già fra i nomi comuni con lo stesso rango
        tt = [('' if lab.get(i) == en.get(int(q)) else (lab.get(i) or '')).replace('\n', ' ') for i, q in enumerate(E)]
    R = sorted((fnv(k), fnv('z|' + k) & 0xffff, i, r) for i, o in K.items() for k, r in o.items()); te = '\n'.join(tt).encode()
    scrivi(f'nomi_{L}.bin.gz', testa({'n': len(R), 'testo': len(te), 'vuote': sorted(S.vuote_domanda(L))}) + allinea([np.array([x[0] for x in R], '<u4'), np.array([x[2] | x[3] << 31 for x in R], '<u4'), np.array([x[1] for x in R], '<u2')]) + te); print(L, 'chiavi', len(R), 'etichette proprie', sum(map(bool, tt)), flush=True)
def raccogli_mul(ix, ns, noto, E):
    lab, al = {}, collections.defaultdict(list)
    for p in par('labels', 'mul'): lab.update(righe(p, ix))
    for p in par('aliases', 'mul'):
        for i, v in righe(p, ix):
            if i < ns and len(al[i]) < 8: al[i].append(v)
    return lab, al
if __name__ == '__main__':
    os.makedirs(P, exist_ok=True); c = sys.argv[1]
    if c == 'scegli': scegli()
    elif c == 'grafo': grafo()
    else:
        l = sys.argv[2:] or LG
        if 'en' in l: nomi('en')
        with mp.get_context('fork').Pool(2) as p: p.map(nomi, [x for x in l if x != 'en'], chunksize=1)
