# Verifica dei gradienti scritti a mano (differenze finite in doppia precisione)
import os, sys, numpy as np, scipy.sparse as sp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'strumenti'))
from addestra_sapere import Modello, NOMI
g = np.random.default_rng(0); m = Modello.__new__(Modello); m.scala = 7.0; m.W = {n: g.normal(size=(9, 6)) for n in NOMI}; B = 8; peggio = 0
for vuoti in ((), (2, 4), (1, 4, 5)):
    H = [None if i in vuoti else g.normal(size=(B, 9)) for i in range(6)]; dup = np.zeros((B, B), bool); dup[1, 3] = dup[3, 1] = True; L, gW, gH = m.gradiente(H, dup); e = 1e-6
    for i, n in enumerate(NOMI):
        if H[i] is None: continue
        for A, G in ((m.W[n], gW[n]), (H[i], gH[i])):
            for _ in range(6):
                p = tuple(g.integers(s) for s in A.shape); o = A[p]; A[p] = o + e; a = m.gradiente(H, dup)[0]; A[p] = o - e; b = m.gradiente(H, dup)[0]; A[p] = o; peggio = max(peggio, abs((a - b) / 2 / e - G[p]) / max(1e-3, abs(G[p])))
print('errore relativo massimo', peggio); sys.exit(peggio > 1e-4)
