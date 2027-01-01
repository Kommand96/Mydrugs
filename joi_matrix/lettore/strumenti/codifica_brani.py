# Sceglie i brani che entrano nella pagina e ne calcola i vettori con il motore a 8 bit (lo stesso della pagina). GPL-3.0.
# Uso: python3 codifica_brani.py <trovatore.bin> <uscita> [parte n]  -> <uscita>.npy (float16), <uscita>_id.npy (voce, posto)
import os, sys, time, pickle
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', 'motore')]
from testi import Testi, brani, V; from addestra_trovatore import Cod; import mini
def quanti(n):
    """brani per voce secondo la notorietà: misurato sull'addestramento, il 92% delle risposte sta nei primi undici, l'89% nelle voci con almeno 30 lingue"""
    return 12 if n >= 30 else 8 if n >= 22 else 5 if n >= 14 else 3 if n >= 8 else 2
def codifica(M, C, coppie): v = np.concatenate(M.tanti([C.p(t, b) for t, b in coppie], 1)).astype(np.float32); return v / np.linalg.norm(v, axis=1, keepdims=True)
if __name__ == '__main__':
    T = Testi(); noto = np.load(os.path.join(V, 'noto.npy')); C = Cod(); M = mini.Mini(sys.argv[1], 4); Q = sorted(T.i, key=lambda q: -int(noto[int(str(q).lstrip('Q'))])); o, I = [], []; t0 = time.time(); u = sys.argv[2]; n = 0
    for k in range(0, len(Q), 1000):
        cc = []
        for q in Q[k:k + 1000]:
            t, x = T.leggi(q); z = int(str(q).lstrip('Q'))
            for i, b in enumerate(brani(x[:9000])[:quanti(int(noto[z]))]): cc.append((t, b)); I.append((z, i))
        o.append(codifica(M, C, cc).astype(np.float16)); n += len(cc)
        if k % 10000 == 0: print(k, n, round(n / (time.time() - t0)), 'al secondo', flush=True)
    np.save(u + '.npy', np.concatenate(o)); np.save(u + '_id.npy', np.array(I, np.int64)); print('FATTO', n)
