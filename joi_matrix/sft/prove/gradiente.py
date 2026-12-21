# Controllo dei gradienti scritti a mano con differenze finite (float64).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'strumenti'))
import numpy as np, addestra as A, caratteristiche as C
testi_u = ['hi how are you', 'I missed you', 'what are you doing tonight?', 'my boss yelled at me', 'good morning']
testi_p = ['', 'hey love', '', 'oh no', 'hello']
testi_r = ['I am fine thanks', 'I missed you too', 'nothing much', 'that is awful', 'morning sunshine']
m = A.Modello(d=16, k=8, scala=5.0)
for n in ('E', 'Wu', 'Wp', 'Wr'): setattr(m, n, getattr(m, n).astype(np.float64))
Xu, Xp, Xr = C.matrice(testi_u), C.matrice(testi_p), C.matrice(testi_r)
dup = np.zeros((5, 5), bool); dup[0, 3] = dup[3, 0] = True
L, cols, Eb, dEb, gW = m.gradiente(Xu, Xp, Xr, dup)
eps = 1e-6; g = np.random.default_rng(0); err = []
for _ in range(20):
    j = g.integers(len(cols)); k = g.integers(16); row = cols[j]
    m.E[row, k] += eps; Lp = m.gradiente(Xu, Xp, Xr, dup)[0]; m.E[row, k] -= 2 * eps; Lm = m.gradiente(Xu, Xp, Xr, dup)[0]; m.E[row, k] += eps
    err.append(abs((Lp - Lm) / (2 * eps) - dEb[j, k]) / max(1e-8, abs(dEb[j, k]) + abs((Lp - Lm) / (2 * eps))))
for n in ('Wu', 'Wp', 'Wr'):
    W = getattr(m, n)
    for _ in range(10):
        a, b = g.integers(W.shape[0]), g.integers(W.shape[1])
        W[a, b] += eps; Lp = m.gradiente(Xu, Xp, Xr, dup)[0]; W[a, b] -= 2 * eps; Lm = m.gradiente(Xu, Xp, Xr, dup)[0]; W[a, b] += eps
        num = (Lp - Lm) / (2 * eps); err.append(abs(num - gW[n][a, b]) / max(1e-8, abs(num) + abs(gW[n][a, b])))
print('errore relativo massimo', max(err), 'OK' if max(err) < 1e-4 else 'ERRORE')
