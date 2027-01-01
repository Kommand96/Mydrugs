# Banco di prova fuori dalla pagina: domanda -> entità e brani -> lettore -> risposta. Solo addestramento e validazione. GPL-3.0.
import os, sys, re, json, pickle, collections, time, unicodedata
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', 'motore'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import mini; from testi import Testi, brani, V; from addestra_trovatore import Cod; from dati_lettore import trova
class Banco:
    def __init__(s, trov, vett, lett=None):
        s.C = Cod(); s.M = mini.Mini(trov, 4); s.W = np.load(vett + '.npy').astype(np.float32); I = np.load(vett + '_id.npy'); s.q, s.i = I[:, 0], I[:, 1]; s.T = Testi(); o = np.argsort(s.q, kind='stable'); u, a = np.unique(s.q[o], return_index=True); s.pos = {int(q): o[x:y] for q, x, y in zip(u, a, np.append(a[1:], len(o)))}; s.noto = np.load(os.path.join(V, 'noto.npy')); s.cache = {}; s.L = mini.Mini(lett, 4) if lett else None
    def vettori(s, tt): v = np.concatenate(s.M.tanti([s.C.d(unicodedata.normalize('NFKC', t)) for t in tt], 1)); return v / np.linalg.norm(v, axis=1, keepdims=True)
    def brano(s, k):
        q = int(s.q[k]); 
        if q not in s.cache:
            if len(s.cache) > 20000: s.cache.clear()
            t, x = s.T.leggi(q); s.cache[q] = (t, brani(x[:9000]))
        t, b = s.cache[q]; return t, b[s.i[k]]
    def cerca(s, qv, E, n=20, alfa=(.0, .06, .012), libero=40):
        """[(punti, brano, posto dell'entità o -1, coseno)]"""
        c = {}
        for r, (e, i, j, ra, no) in enumerate(E):
            for k in s.pos.get(e, ()): 
                if k not in c: c[k] = r
        k1 = np.fromiter(c, np.int64, len(c)); s1 = s.W[k1] @ qv if len(k1) else np.zeros(0); o = {int(k): (float(x) + alfa[1] - alfa[2] * min(c[int(k)], 8), int(k), c[int(k)], float(x)) for k, x in zip(k1, s1)}
        if libero:
            z = s.W @ qv; t = np.argpartition(-z, libero)[:libero]
            for k in t:
                if int(k) not in o: o[int(k)] = (float(z[k]), int(k), -1, float(z[k]))
        return sorted(o.values(), reverse=True)[:n]
def richiamo(B, L, n=300, ks=(1, 3, 5, 10, 20), **kw):
    O = pickle.load(open(os.path.join(V, 'oro.pkl'), 'rb')); D = json.load(open('/home/user/vere/v1_val.json')); E = pickle.load(open(os.path.join(V, f'leg/tv_{L}.pkl'), 'rb')); ids = [d['id'] for d in D if d['L'] == L and d['id'] in O]; g = np.random.default_rng(5); al = [i for i, x in O.items() if x['p'] == 'val' and x['q'].get(L) and i not in set(ids)]; ids += list(g.choice(al, max(0, n - len(ids)), replace=False)); Q = B.vettori([O[i]['q'][L] for i in ids]); h = np.zeros(len(ks))
    for i, qv in zip(ids, Q):
        r = B.cerca(qv, E.get(i, []), max(ks), **kw); a = O[i]['a'] | O[i]['w']; t = [bool(trova(B.brano(x[1])[1], a)) for x in r]
        for c, k in enumerate(ks): h[c] += any(t[:k])
    return dict(zip(ks, (h / len(ids)).round(3).tolist()))
if __name__ == '__main__':
    B = Banco(sys.argv[1], sys.argv[2])
    for L in ('en', 'it', 'de', 'nl'):
        for nome, kw in (('entità e tutto', {}), ('solo entità', {'libero': 0}), ('solo ricerca libera', {'alfa': (0, -9, 0)})):
            print(L, nome, richiamo(B, L, **kw), flush=True)
