# Deposito dei testi inglesi per entità (con indice) e brani. GPL-3.0.  Uso: python3 testi.py  -> v659/testi/NNN.bin, testi.pkl
import os, re, json, gzip, glob, pickle, zlib, unicodedata, multiprocessing as mp
V = os.environ.get('JOI_V659', '/home/user/v659')
FR = re.compile(r'(?<=[.!?])\s+(?=[A-Z0-9"“(])')
CODA = re.compile(r'\n+(?:See also|References|External links|Notes|Further reading|Bibliography|Sources|Citations|Footnotes)\s*\n', re.I)
def pulisci(x):
    m = CODA.search(x); x = x[:m.start()] if m else x
    x = re.sub(r'\([^()]{0,8}\)|\(\s*[;,][^()]*\)', '', x); return re.sub(r'[ \t\u00a0]+', ' ', x).strip()
def brani(x, lim=600):
    """brani di circa cento parole, a confini di frase; il titoletto della sezione resta in testa al brano"""
    o, b = [], ''
    for par in x.split('\n'):
        par = par.strip()
        if not par: continue
        for f in FR.split(par):
            if b and len(b) + len(f) > lim: o.append(b); b = ''
            if len(f) > 2 * lim: f = f[:2 * lim]
            b += (' ' if b else '') + f
        if len(b) > lim * .75: o.append(b); b = ''
    if b: o.append(b)
    return o
class Testi:
    """deposito dei testi: chiave = numero dell'entità di Wikidata"""
    def __init__(s): s.i = pickle.load(open(os.path.join(V, 'testi.pkl'), 'rb')); s.f = {}
    def __contains__(s, q): return q in s.i
    def leggi(s, q):
        p, a, n, t = s.i[q][:4]
        if p not in s.f: s.f[p] = open(os.path.join(V, 'testi', f'{p:03d}.bin'), 'rb')
        return t, zlib.decompress(os.pread(s.f[p].fileno(), n, a)).decode()
def pezzo(p):
    k = int(os.path.basename(p)[:3]); I = {}; a = 0
    with open(os.path.join(V, 'testi', f'{k:03d}.bin'), 'wb') as o:
        for l in gzip.open(p, 'rt'):
            d = json.loads(l)
            if k >= 100 and d['q'] in GIA: continue
            x = unicodedata.normalize('NFKC', pulisci(d['x']))[:9600]
            if len(x) < 80: continue
            b = zlib.compress(x.encode(), 5); o.write(b); I[d['q']] = (k, a, len(b), unicodedata.normalize('NFKC', d['t']), d['n'], d['l']); a += len(b)
    return I
if __name__ == '__main__':
    os.makedirs(os.path.join(V, 'testi'), exist_ok=True); GIA = {}; P = sorted(glob.glob(os.path.join(V, 'voci', '*.jsonl.gz')))
    for gruppo in ([p for p in P if int(os.path.basename(p)[:3]) < 100], [p for p in P if int(os.path.basename(p)[:3]) >= 100]):      # prima l'edizione più recente, poi solo ciò che manca
        with mp.get_context('fork').Pool(4) as po:
            for i in po.imap_unordered(pezzo, gruppo): GIA.update({q: x for q, x in i.items() if q not in GIA})
        print(len(GIA), flush=True)
    pickle.dump(GIA, open(os.path.join(V, 'testi.pkl'), 'wb'), 4)
