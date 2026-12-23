# Testi e vettori per la pagina. GPL-3.0.
# Uso: python3 esporta_testi.py scegli            -> v659/brani_scelti.pkl  (voci e quanti brani di ognuna, entro il bilancio)
#      python3 esporta_testi.py codifica <trovatore.bin>   -> v659/vett.npy (a pezzi: si può interrompere e riprendere)
#      python3 esporta_testi.py pagina            -> v659/pagina/vettori.bin.gz, testi.bin
import os, sys, time, json, pickle, zlib, gzip
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', 'motore')] + [os.path.join(QUI, '..', '..', x, 'strumenti') for x in ('vere', 'sft', 'sapere')]
from testi import Testi, brani, V
P = os.path.join(V, 'pagina'); BILANCIO = float(os.environ.get('JOI_TESTI_M', 480)) * 1e6                    # caratteri di testo in tutto
# risposte per 10.000 voci secondo la notorietà (righe) e la lunghezza della voce inglese (colonne), e quota di risposte a ogni profondità: misurate sull'addestramento con densita.py
FN, FL = [0, 8, 14, 22, 30, 40, 50, 9999], [0, 3000, 8000, 20000, 50000, 1e9]
DENS = np.array([[3.3, 13.1, 28.8, 58.8, 60], [3.9, 30, 40, 70, 100], [5, 34, 106, 237, 300], [5, 44, 151, 358, 681], [16.5, 57, 231, 719, 1057], [60, 84, 375, 1118, 2229], [150, 270, 867, 2709, 8380]])
PROF = np.array([.42, .15, .10, .065, .045, .035, .027, .022, .02, .02, .017, .014, .013, .013, .012, .011, .01, .008])
def scegli():
    T = Testi(); noto = np.load(os.path.join(V, 'noto.npy')); c = np.load(os.path.join(V, 'scelte.npz')); posto = {int(q): i for i, q in enumerate(c['E'])}; Q = [q for q, x in T.i.items() if q in posto and '(disambiguation)' not in x[3]]; no = noto[Q]; l = np.array([T.i[q][5] for q in Q]); d = DENS[np.digitize(no, FN) - 1, np.digitize(l, FL) - 1]
    nb = np.clip(np.ceil(np.minimum(l, 9600) / 560), 1, len(PROF)).astype(int); v = d[:, None] * PROF[None]; v[np.arange(len(PROF))[None] >= nb[:, None]] = 0; o = np.argsort(-v, axis=None); cu = np.cumsum(v.ravel()[o]); tot = float((d[:, None] * PROF[None]).sum()); print({m: round(float(cu[min(len(cu) - 1, int(m * 1e6 / 545))]) / tot, 3) for m in (200, 300, 400, 500, 700, 1000)}, 'quota delle risposte per milioni di caratteri')
    k = np.zeros(len(Q), int); np.add.at(k, o[:int(BILANCIO / 545)] // len(PROF), 1); R = {}; car = n = 0
    for q, m in zip(Q, k):
        if m: b = brani(T.leggi(q)[1])[:m]; R[posto[q]] = (q, len(b)); car += sum(map(len, b)); n += len(b)
    pickle.dump(dict(sorted(R.items())), open(os.path.join(V, 'brani_scelti.pkl'), 'wb'), 4); print('voci', len(R), 'brani', n, 'caratteri', round(car / 1e6), 'M')
def codifica(mod):
    from addestra_trovatore import Cod; import mini
    R = pickle.load(open(os.path.join(V, 'brani_scelti.pkl'), 'rb')); T = Testi(); C = Cod(); M = mini.Mini(mod, 4); D = os.path.join(V, 'vett'); os.makedirs(D, exist_ok=True); it = list(R.items()); t0 = time.time(); n = 0
    for k in range(0, len(it), 4000):
        f = os.path.join(D, f'{k:07d}.npy')
        if os.path.exists(f): continue
        X = []
        for i, (q, m) in it[k:k + 4000]: t, x = T.leggi(q); X += [C.p(t, b) for b in brani(x)[:m]]
        v = np.concatenate(M.tanti(X, 1)); v /= np.linalg.norm(v, axis=1, keepdims=True); np.save(f, v.astype(np.float16)); n += len(X); print(k, len(it), round(n / (time.time() - t0)), 'al secondo', flush=True)
def pagina():
    import torch; from esporta_fatti import testa, allinea
    R = pickle.load(open(os.path.join(V, 'brani_scelti.pkl'), 'rb')); T = Testi(); D = os.path.join(V, 'vett'); W = np.concatenate([np.load(os.path.join(D, f)) for f in sorted(os.listdir(D))]).astype(np.float32); n, dim = W.shape; S = int(os.environ.get('JOI_PQ', 48)); K = 256; s = dim // S; g = np.random.default_rng(3); X = torch.tensor(W[g.choice(n, min(n, 120000), replace=False)]); A = torch.tensor(W); C = np.zeros((K, dim), np.float32); cod = np.zeros((n, S), np.uint8)
    for j in range(S):                                                     # quantizzazione a prodotti: K centri per ogni gruppo di dimensioni
        x = X[:, j * s:j * s + s]; c = x[:K].clone()
        for _ in range(14):
            d = (c ** 2).sum(1)[None] - 2 * x @ c.T; a = d.argmin(1); m = torch.zeros_like(c).index_add_(0, a, x); q = torch.bincount(a, minlength=K).float(); c = torch.where(q[:, None] > 0, m / q.clamp(min=1)[:, None], x[torch.randint(len(x), (K,))])
        C[:, j * s:j * s + s] = c.numpy(); y = A[:, j * s:j * s + s]; cod[:, j] = np.concatenate([((c ** 2).sum(1)[None] - 2 * y[i:i + 100000] @ c.T).argmin(1).numpy() for i in range(0, n, 100000)])
    ric = np.concatenate([C[cod[:2000, j]][:, j * s:j * s + s] for j in range(S)], 1); print('coseno dopo la compressione', float(((ric * W[:2000]).sum(1) / np.linalg.norm(ric, axis=1)).mean()))
    ini = np.concatenate([[0], np.cumsum([m for _, m in R.values()])]); assert ini[-1] == n; blo, pos, B, buf, a0 = [], [0.], [], [], 0
    def chiudi():
        nonlocal buf
        if buf: z = zlib.compressobj(9, zlib.DEFLATED, -15); d = z.compress('\u0001'.join(buf).encode()) + z.flush(); B.append(d); pos.append(pos[-1] + len(d)); buf = []
    l = 0
    for i, (q, m) in enumerate(R.values()):
        if not buf: blo.append(i); l = 0
        t, x = T.leggi(q); y = '\n'.join([t] + brani(x)[:m]); buf.append(y); l += len(y)
        if l > 130000: chiudi()
    chiudi(); open(os.path.join(P, 'testi.bin'), 'wb').write(b''.join(B)); blo.append(len(R)); b = testa({'n': n, 'dim': dim, 'S': S, 'K': K, 'A': len(R), 'B': len(B)}) + allinea([C.astype('<f4'), ini.astype('<u4'), np.array(list(R), '<u4'), np.array(blo, '<u4'), np.array(pos, '<f8'), cod]); open(os.path.join(P, 'vettori.bin.gz'), 'wb').write(gzip.compress(b, 6, mtime=0)); print('testi', pos[-1] / 1e6, 'MB in', len(B), 'blocchi; vettori', os.path.getsize(os.path.join(P, 'vettori.bin.gz')) / 1e6, 'MB')
if __name__ == '__main__':
    if sys.argv[1] == 'scegli': scegli()
    elif sys.argv[1] == 'codifica': codifica(sys.argv[2])
    else: pagina()
