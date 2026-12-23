# Deposito dei testi inglesi per entità (un solo file, con indice) e brani. GPL-3.0.  Uso: python3 testi.py  -> v659/testi.bin, testi.pkl
import os, re, json, gzip, glob, pickle, zlib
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
    def __init__(s): s.i = pickle.load(open(os.path.join(V, 'testi.pkl'), 'rb')); s.f = open(os.path.join(V, 'testi.bin'), 'rb')
    def __contains__(s, q): return q in s.i
    def leggi(s, q):
        a, n, t = s.i[q]; return t, zlib.decompress(os.pread(s.f.fileno(), n, a)).decode()
if __name__ == '__main__':
    I = {}; a = 0; c = 0
    with open(os.path.join(V, 'testi.bin'), 'wb') as o:
        for p in sorted(glob.glob(os.path.join(V, 'wiki', 'en*.jsonl.gz'))):
            for l in gzip.open(p, 'rt'):
                d = json.loads(l)
                if d['q'] in I: continue
                x = pulisci(d['x'])
                if len(x) < 80: continue
                b = zlib.compress(x.encode(), 6); o.write(b); I[d['q']] = (a, len(b), d['t']); a += len(b); c += len(x)
    pickle.dump(I, open(os.path.join(V, 'testi.pkl'), 'wb'), 4); print(len(I), 'voci', a / 1e6, 'MB', c / 1e6, 'M caratteri')
