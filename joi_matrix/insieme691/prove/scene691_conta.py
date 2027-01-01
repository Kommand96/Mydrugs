# Joi 6.9.1 — conta di scene691.js: 6.8 (r68), 6.9 (MOD=690) e 6.9.1 sulle stesse scene, con l'intervallo al 95% della differenza 6.9.1 − 6.9 ricampionando le frasi candidate. GPL-3.0.
# Uso: python3 scene691_conta.py cartella prefisso_690 prefisso_691        (i file sono cartella/prefisso_lingua.f32)
import json, sys, numpy as np
U, a, b = sys.argv[1:4]; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; C = [json.load(open(f'{U}/{b}_{l}.f32.json')) for l in LG]; me, TI = C[0]['meta'], C[0]['tipi']; k = {x: i for i, x in enumerate(me)}; c = lambda p: np.concatenate([np.fromfile(f'{U}/{p}_{l}.f32', np.float32).reshape(-1, len(me) + 35)[:, :len(me)] for l in LG]); A, B = c(a), c(b); assert (A[:, :3] == B[:, :3]).all()
F = np.unique([l + x[2] for l, d in zip(LG, C) for x in d['testi']], return_inverse=True)[1]; g = np.random.default_rng(3); t = B[:, k['tipo']]
def riga(n, m):
    x = [100 * D[m, k[q]].mean() for D, q in ((A, 'r68'), (A, 'decide'), (B, 'decide'))]; d = (B[m, k['decide']] - A[m, k['decide']]) * 100; f = np.unique(F[m], return_inverse=True)[1]; s, q = np.bincount(f, d), np.bincount(f); r = [(lambda w: s[w].sum() / q[w].sum())(g.integers(0, len(s), len(s))) for _ in range(2000)]; print(f'{n:34s} {x[0]:6.1f} {x[1]:6.1f} {x[2]:6.1f}   {x[2] - x[1]:+5.1f} [{np.quantile(r, .025):+.1f}; {np.quantile(r, .975):+.1f}]   ({m.sum()} scene, {len(s)} frasi)')
print(f'{"":34s}    6.8    6.9  6.9.1   6.9.1 − 6.9'); M = B[:, k['freddo']] == 0
for i, n in enumerate(TI): riga(n, t == i)
riga('sfogo dopo UNA sola frase', (t == 1) & (B[:, k['k']] == 1) & M); riga('cenno dopo UNA sola frase', (t == 3) & (B[:, k['k']] == 1) & M); riga('fuori, tutto insieme', t >= 4); riga('fuori, senza le frasi-cenno', (t >= 4) & (B[:, k['cenno']] < .5))
for i, l in enumerate(LG): riga('sfogo ' + l, (t == 1) & (B[:, k['lingua']] == i))
