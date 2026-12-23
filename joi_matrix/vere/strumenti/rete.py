# Lettura a pezzi di un file remoto (HTTP Range), per scaricare solo le colonne che servono. GPL-3.0.
import urllib.request, io, time
from concurrent.futures import ThreadPoolExecutor
POOL = None
class Remoto(io.RawIOBase):
    cache = ()
    def anticipa(s, tratti, buco=400000):
        """unisce i tratti vicini e li scarica insieme: poche richieste grandi invece di tante piccole"""
        global POOL; POOL = POOL or ThreadPoolExecutor(6); u = []
        for a, n in sorted(tratti):
            if u and a - u[-1][1] <= buco: u[-1][1] = max(u[-1][1], a + n)
            else: u.append([a, a + n])
        s.cache = (); s.cache = tuple((a, d) for (a, _), d in zip(u, POOL.map(lambda t: s._leggi(*t), u)))
    def __init__(s, u, blocco=0):
        s.u, s.p, s.b = u, 0, 0; s.n = int(s._apri(urllib.request.Request(u, method='HEAD')).headers['Content-Length'])
    def _apri(s, r):
        for t in range(6):
            try: return urllib.request.urlopen(r, timeout=90)
            except Exception:
                if t == 5: raise
                time.sleep(2 ** t)
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.n + o; return s.p
    def read(s, k=-1):
        k = s.n - s.p if k < 0 else min(k, s.n - s.p)
        if k <= 0: return b''
        for a, d in s.cache:
            if a <= s.p and s.p + k <= a + len(d): r = d[s.p - a:s.p - a + k]; s.p += k; return r
        d = s._leggi(s.p, s.p + k); s.p += k; return d
    def _leggi(s, a, b):
        for t in range(6):
            try:
                d = s._apri(urllib.request.Request(s.u, headers={'Range': f'bytes={a}-{b - 1}'})).read(); assert len(d) == b - a; s.b += len(d); return d
            except Exception:
                if t == 5: raise
                time.sleep(2 ** t)
    def readinto(s, b): d = s.read(len(b)); b[:len(d)] = d; return len(d)
