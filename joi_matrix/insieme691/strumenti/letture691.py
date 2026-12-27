# Joi 6.9.1 — le due letture nuove: «cenno» (cenni_addestra.py) e «resta nell'ascolto?», una regressione logistica su ciò che i moduli e la conversazione sanno. Addestrate su «train», soglia su «val». GPL-3.0.
# Uso: python3 letture691.py cartella_scene cenni.npz uscita.bin [errori_ammessi] [solo_cenni]
import numpy as np, json, sys
from scipy.optimize import minimize
U, CE, OUT = sys.argv[1:4]; AMM = float(sys.argv[4]) if len(sys.argv) > 4 else .085; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; c = np.load(CE); NR = 35
def scrivi(m, s, w): np.concatenate([c['m'], c['s'], c['w'], m, s, w]).astype(np.float32).tofile(OUT)
def carica(s, d=''):
    C = json.load(open(f'{U}/{d}{s}_it.f32.json')); return C['meta'], C['tipi'], np.concatenate([np.fromfile(f'{U}/{d}{s}_{l}.f32', np.float32).reshape(-1, len(C['meta']) + NR) for l in LG]).astype(np.float64)
def tab(d, Z, k, TI, nome):      # le frasi «fuori» che da sole non dicono niente (cenni) non contano come errori: dipendono dal discorso
    r = [100 * d[(Z[:, k['tipo']] == t) & ((t < 4) | ~NODI)].mean() for t in range(len(TI))]; print(f'{nome:26s}' + ' '.join(f'{x:6.1f}' for x in r) + f' | a torto {np.mean(r[4:]):5.1f}', flush=True); return r
if len(sys.argv) > 5: scrivi(np.zeros(NR), np.ones(NR), np.zeros(NR + 1)); sys.exit()
if __name__ == '__main__':
    me, TI, A = carica('train'); _, _, B = carica('val'); k = {x: i for i, x in enumerate(me)}; n = len(me)
    # i cenni chiari hanno già la loro lettura e gli sfoghi sopra soglia aprono da soli; i cenni incerti contano poco (a peso pieno toglievano 2-3 punti agli sfoghi)
    ok = (A[:, k['apre']] == 0) & (A[:, k['cenno']] < .8); X, y, t = A[ok, n:], A[ok, 0], A[ok, k['tipo']]; w = np.zeros(len(y))
    for a in np.unique(t): w[t == a] = (2 if TI[int(a)] in ('seguito', 'sfogo') else .3 if TI[int(a)] == 'cenno' else 1) / (t == a).sum()
    for a in (0, 1): w[y == a] /= 2 * w[y == a].sum()
    m, s = X.mean(0), X.std(0) + 1e-3; D = np.c_[(X - m) / s, np.ones(len(X))]
    def f(b): z = D @ b; return (w * (np.logaddexp(0, z) - y * z)).sum() + 1e-4 * (b[:-1] ** 2).sum(), D.T @ (w * (1 / (1 + np.exp(-z)) - y)) + 2e-4 * np.r_[b[:-1], 0]
    b = minimize(f, np.zeros(D.shape[1]), jac=True, method='L-BFGS-B', options=dict(maxiter=500)).x; dai = lambda Z: np.c_[(Z[:, n:] - m) / s, np.ones(len(Z))] @ b
    print(' ' * 26 + ' '.join(x[:6].rjust(6) for x in TI)); V = carica('val', 'v690_')[2]; NODI = B[:, k['cenno']] >= .5; assert (V[:, :2] == B[:, :2]).all(); tab(V[:, k['r68']], V, k, TI, '6.8 (P di seguito)'); tab(V[:, k['decide']], V, k, TI, '6.9')
    z = dai(B); apre = B[:, k['apre']] == 1; cen = (B[:, k['cenno']] >= .5) & ~apre; dec = lambda q: np.where(apre, 1, np.where(cen, B[:, k['freddo']] == 0, z >= q)).astype(float); torto = lambda q: np.mean([dec(q)[(B[:, k['tipo']] == a) & ~NODI].mean() for a in range(4, 9)])
    for e in (.07, .08, .09, .10, .12): q = min(np.linspace(-4, 5, 901), key=lambda q: abs(torto(q) - e)); tab(dec(q), B, k, TI, f'6.9.1 soglia {q:.2f}')
    q = min(np.linspace(-4, 5, 901), key=lambda q: abs(torto(q) - AMM)); b[-1] -= q; scrivi(m, s, b); print('scritta la soglia per', AMM)
