# Voci di Wikipedia che mancavano alla banca delle conoscenze (sbadiglio, cipolla, daltonismo…): concetti comuni presenti in molte lingue, non persone, luoghi, opere. GPL-3.0.
# Fonte: wikimedia/wikipedia 20231101 (CC BY-SA 4.0), scaricata e letta qui un pezzo alla volta.
# Uso: python3 voci_quotidiane.py scarica [lingue]   -> v659/quot/<L>.jsonl.gz  {q, t, x}
#      python3 voci_quotidiane.py pagina            -> v659/pagina/voci.bin.gz (indice) e voci_testi.bin (testi in blocchi deflate, sei lingue; l'inglese è già fra i brani)
import os, sys, re, json, gzip, time, pickle, urllib.request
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
def pagina():
    import zlib; sys.path[:0] = [os.path.join(QUI, '..', '..', y, 'strumenti') for y in ('sapere', 'sft', 'vere')]
    import banca as B; from esporta_fatti import testa, allinea
    minimo, tetto = int(os.environ.get('JOI_QUOT_MIN', 34)), int(os.environ.get('JOI_QUOT_TESTO', 3600)); noto = np.load(V + '/noto.npy'); posto = {int(q): i for i, q in enumerate(np.load(V + '/scelte.npz')['E'])}; m, A, G, a0 = {'L': {}}, [], [], 0
    for L in [y for y in LG if y != 'en']:
        B.FRANCESE = L == 'fr'; E, blo, pos, buf, l, R = [], [], [0.], [], 0, []
        for r in gzip.open(f'{D}/{L}.jsonl.gz', 'rt'):
            r = json.loads(r); q = r['q']
            if noto[q] >= minimo and q in posto and ':' not in r['t']:
                p, n = paragrafi(B.sgombra(r['x']), tetto, B.frasi, B.buona, B.pulisci, B.FINE)
                if n >= 250: R.append((posto[q], r['t'], p))
        R.sort()
        def chiudi():
            nonlocal buf
            if buf: z = zlib.compressobj(9, zlib.DEFLATED, -15); d = z.compress('\u0001'.join(buf).encode()) + z.flush(); G.append(d); pos.append(pos[-1] + len(d)); buf = []
        for i, (e, t, p) in enumerate(R):
            if not buf: blo.append(i); l = 0
            y = '\n'.join([t] + p); buf.append(y); E.append(e); l += len(y)
            if l > 110000: chiudi()
        chiudi(); blo.append(len(R)); m['L'][L] = {'A': len(R), 'B': len(blo) - 1, 'da': a0}; a0 += pos[-1]; A += [np.array(E, '<u4'), np.array(blo, '<u4'), np.array(pos, '<f8')]; print(L, len(R), 'voci', round(pos[-1] / 1e6, 1), 'MB', flush=True)
    P = os.path.join(V, 'pagina'); open(P + '/voci.bin.gz', 'wb').write(gzip.compress(testa(m) + allinea(A), 9, mtime=0)); open(P + '/voci_testi.bin', 'wb').write(b''.join(G)); print('testi', round(a0 / 1e6, 1), 'MB')
if __name__ == '__main__' and sys.argv[1] == 'pagina': pagina()
elif __name__ == '__main__': scarica(sys.argv[2:] or [L for L in LG if L != 'en'] + ['en'])
