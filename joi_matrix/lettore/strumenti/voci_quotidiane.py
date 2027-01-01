# Voci di Wikipedia che mancavano alla banca delle conoscenze (sbadiglio, cipolla, daltonismo…): concetti comuni presenti in molte lingue, non persone, luoghi, opere. GPL-3.0.
# Fonte: wikimedia/wikipedia 20231101 (CC BY-SA 4.0), scaricata e letta qui un pezzo alla volta.
# Uso: python3 voci_quotidiane.py scarica [lingue]   -> v659/quot/<L>.jsonl.gz  {q, t, x}
#      python3 voci_quotidiane.py pagina [lingue]    -> v659/pagina/voci_<L>.bin.gz (indice per parole) e vocit_<L>.bin (testi in blocchi deflate)
import os, sys, re, json, gzip, time, pickle, collections, unicodedata, urllib.request
import numpy as np, pyarrow.parquet as pq
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from voci_inglesi import elenco, V, W, LG
SOGLIA = int(os.environ.get('JOI_QUOT', 26)); D = os.path.join(V, 'quot')
NOMI = [17, 569, 577, 175, 161, 57, 27, 495, 19, 131, 571, 1082, 106, 641, 286, 118, 123, 178, 264, 400, 449, 112, 580, 585, 276]      # chi ha queste relazioni è una persona, un luogo, un'opera, una squadra, un evento
CLASSI = [577, 47018901, 5, 4167410, 4167836, 13406463, 3186692, 29964144, 39911, 578, 14795564, 24925, 12308941, 11879590, 202444, 101352, 1361932, 3863, 318, 11266439, 20010800, 30432511, 14204246, 19887878, 8928, 523, 21199, 34770]      # anni, giorni, cognomi, categorie, modelli, asteroidi, costellazioni, numeri, lingue
def concetti():
    z = np.load(V + '/grafo.npz'); s, p, k, x = (z[c] for c in ('s', 'p', 'k', 'x')); noto = np.load(V + '/noto.npy'); lab = pickle.load(open(V + '/etichette_en.pkl', 'rb')); no = np.zeros(len(noto), bool); no[s[np.isin(p, NOMI)]] = True; no[s[np.isin(x, CLASSI) & (p == 31) & (k == 0)]] = True
    return {int(q) for q in np.flatnonzero(~no & (noto >= SOGLIA)) if ':' not in (lab.get(int(q)) or ':')}
def scarica(LL):
    os.makedirs(D, exist_ok=True); C = concetti(); print('concetti', len(C), flush=True)
    for L in LL:
        o1 = f'{D}/{L}.jsonl.gz'
        if os.path.exists(o1): continue
        t = pq.read_table(f'{W}/links_{L}.parquet', columns=['id', 'title']); T = {x: int(q[1:]) for q, x in zip(t['id'].to_pylist(), t['title'].to_pylist()) if q and q[0] == 'Q' and int(q[1:]) in C}; n = 0; del t
        with gzip.open(o1 + '.p', 'wt', compresslevel=4) as o:
            for i, u in enumerate(elenco('wikimedia/wikipedia', '20231101.' + L)):
                p = f'{D}/pezzo.parquet'
                for k in range(6):
                    try: urllib.request.urlretrieve(u, p); f = pq.ParquetFile(p); break
                    except Exception as e: err = e; time.sleep(4 * (k + 1))
                else: raise err
                for b in f.iter_batches(2048, columns=['title', 'text'], use_threads=False):
                    for j, x in enumerate(b.column(0).to_pylist()):
                        if x in T: o.write(json.dumps({'q': T[x], 't': x, 'x': b.column(1)[j].as_py()[:14000]}, ensure_ascii=False) + '\n'); n += 1
                os.remove(p)
        os.rename(o1 + '.p', o1); print(L, n, 'su', len(T), flush=True)
def paragrafi(x, tetto, F, buona, pulisci, FINE):
    """paragrafi puliti della voce, fino a tetto caratteri; il titolo della sezione resta davanti al suo primo paragrafo, fra i segni \u0002"""
    o, n, h = [], 0, ''
    for r in (y.strip() for y in pulisci(x).split('\n')):
        if not r: continue
        if len(r) < 70 and r[-1] not in '.:;,!?»)”"' and not re.match(r'^[-*•]', r):
            if FINE.match(r): break
            h = r; continue
        f = [y for y in F(r) if buona(y)]
        if not f: continue
        t = ' '.join(f); o.append(('\u0002' + h + '\u0002' if h else '') + '\u0003'.join(f)); h = ''; n += len(t)
        if n >= tetto: break
    return o, n
# ---------- indice per parole: la voce si trova con le parole della domanda, contate come fa BM25 ----------
SENZA = re.compile(r'[a-z0-9ß]+')
def piatto(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
def radice(w):
    """uguale a radice() in js/voci659.js"""
    if len(w) > 4: w = re.sub(r'(?:[aeiou]{1,2}|e?[ns]|er)$', '', w)
    elif len(w) == 4: w = re.sub(r'[aeios]$', '', w)
    return w[:7]
def radici(s): return [radice(w) for w in SENZA.findall(piatto(s)) if len(w) > 1]
def impronta(w):
    h = 2166136261
    for c in w: h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return h
def vari(x, b):
    while x > 127: b.append(x & 127 | 128); x >>= 7
    b.append(x)
def pulite(L, F, banca):
    """voci pulite, tenute da parte: la pulizia è la parte lenta"""
    f = f'{D}/{L}.pul.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    banca.FRANCESE = L == 'fr'; noto = np.load(V + '/noto.npy'); o = []
    for r in gzip.open(f'{D}/{L}.jsonl.gz', 'rt'):
        r = json.loads(r)
        if noto[r['q']] >= SOGLIA and ':' not in r['t']:
            p, n = paragrafi(banca.sgombra(r['x']), 14000, banca.frasi, banca.buona, banca.pulisci, banca.FINE)
            if n >= 250: o.append((r['q'], r['t'], p))
    pickle.dump(o, open(f, 'wb'), 4); return o
def pagina(LL):
    """per ogni lingua: pagina/voci_<L>.bin.gz (indice) e pagina/vocit_<L>.bin (testi in blocchi deflate)"""
    import zlib; sys.path[:0] = [os.path.join(QUI, '..', '..', y, 'strumenti') for y in ('sapere', 'sft', 'vere')]
    import banca as B; from esporta_fatti import testa, allinea
    T = [tuple(int(z) for z in y.split(':')) for y in os.environ.get('JOI_QUOT_TESTO', '50:9000,40:5000,26:2200').split(',')]; noto = np.load(V + '/noto.npy'); posto = {int(q): i for i, q in enumerate(np.load(V + '/scelte.npz')['E'])}
    for L in LL:
        R = []
        for q, t, p in pulite(L, B, B):
            tetto = next(b for a, b in T if noto[q] >= a); n, pp = 0, []
            for y in p:
                pp.append(y); n += len(y)
                if n >= tetto: break
            R.append((posto.get(q, 0xffffffff), q, t, pp))
        R.sort(key=lambda r: (r[0], r[1])); N = len(R); blo, pos, buf, l, G = [], [0], [], 0, []; per = {}; dl = np.zeros(N, '<u2'); tit = []
        def chiudi():
            nonlocal buf
            if buf: z = zlib.compressobj(9, zlib.DEFLATED, -15); d = z.compress('\u0001'.join(buf).encode()) + z.flush(); G.append(d); pos.append(pos[-1] + len(d)); buf = []
        for i, (e, q, t, p) in enumerate(R):
            if not buf: blo.append(i); l = 0
            y = '\n'.join([t] + p); buf.append(y); l += len(y); a = set(radici(re.sub(r'\(.*?\)', '', t))); tit.append(a); c = collections.Counter(w for x in p for w in radici(x)); dl[i] = min(65535, sum(c.values()))
            for w in a | set(c): per.setdefault(w, []).append((i, c.get(w, 0), w in a))
            if l > 110000: chiudi()
        chiudi(); blo.append(N); H, buono = {}, {}
        for w, v in per.items():
            if len(v) > .25 * N or len(v) == 1 and not v[0][2]: continue           # parole di tutti e parole di una voce sola
            h = impronta(w)
            if h in H: continue
            H[h] = v; buono[w] = np.log(1 + (N - len(v) + .5) / (len(v) + .5))
        hh = sorted(H); off = [0]; b = bytearray()
        for h in hh:
            u = -1
            for i, n, z in H[h]: vari((i - u) << 3 | z << 2 | (0 if n < 2 else 1 if n < 4 else 2 if n < 9 else 3), b); u = i
            off.append(len(b))
        tw = np.array([min(255, round(4 * sum(buono.get(w, 8) for w in a))) for a in tit], 'u1'); no = np.array([noto[r[1]] for r in R], 'u1'); pa = np.array(['(' in r[2] for r in R], 'u1')
        m = {'A': N, 'B': len(blo) - 1, 'H': len(hh), 'P': len(b), 'media': float(dl.mean())}; A = [np.array([r[0] for r in R], '<u4'), np.array(blo, '<u4'), np.array(pos, '<u4'), np.array(hh, '<u4'), np.array(off, '<u4'), dl, tw, no, pa, np.frombuffer(bytes(b), 'u1')]
        P = os.path.join(V, 'pagina'); z = gzip.compress(testa(m) + allinea(A), 9, mtime=0); open(f'{P}/voci_{L}.bin.gz', 'wb').write(z); open(f'{P}/vocit_{L}.bin', 'wb').write(b''.join(G)); print(L, N, 'voci; radici', len(hh), 'indice', round(len(z) / 1e6, 1), 'MB; testi', round(pos[-1] / 1e6, 1), 'MB', flush=True)
if __name__ == '__main__' and sys.argv[1] == 'pagina': pagina(sys.argv[2:] or LG)
elif __name__ == '__main__': scarica(sys.argv[2:] or [L for L in LG if L != 'en'] + ['en'])
