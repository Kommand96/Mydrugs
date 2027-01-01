# Controllo dei gradienti scritti a mano con le differenze finite (float64).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'strumenti'))
import numpy as np
from addestra_psi import ModelloPsi
g = np.random.default_rng(0); m = ModelloPsi.__new__(ModelloPsi); m.modo = 'B'; m.scala = 4.0   # con 20 e pesi a caso le probabilità scendono sotto l'1e-12 aggiunto nel logaritmo
for n in m.NOMI: setattr(m, n, g.standard_normal((7, 5)))
X = [g.standard_normal((6, 7)) for _ in range(4)]; dup = np.zeros((6, 6), bool); dup[1, 3] = dup[3, 1] = True
_, gW, gH = m.gradiente(X, dup); e = 1e-6; peg = 0
for n in m.NOMI:
    W = getattr(m, n)
    for i, j in [(0, 0), (3, 2), (6, 4)]:
        W[i, j] += e; a = m.gradiente(X, dup)[0]; W[i, j] -= 2 * e; b = m.gradiente(X, dup)[0]; W[i, j] += e
        peg = max(peg, abs((a - b) / (2 * e) - gW[n][i, j]))
for q in range(4):
    for i, j in [(0, 0), (1, 2), (3, 5)]:
        X[q][i, j] += e; a = m.gradiente(X, dup)[0]; X[q][i, j] -= 2 * e; b = m.gradiente(X, dup)[0]; X[q][i, j] += e
        peg = max(peg, abs((a - b) / (2 * e) - gH[q][i, j]))
print('errore massimo', peg); assert peg < 1e-5
