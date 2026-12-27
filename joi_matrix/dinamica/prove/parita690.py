# Dinamica fra moduli — riscrittura indipendente in Python (numpy, scipy) della popolazione semi-markoviana accoppiata, per controllare motore690.c. GPL-3.0.   Uso: python3 parita690.py a.json
import numpy as np, json, sys
from scipy import stats
from multiprocessing import Pool
DT = .02; T = {'fissi': stats.gamma(100, scale=.01), 'esponenziali': stats.expon(), 'pesanti': stats.lomax(1.5, scale=.5)}
def uno(x):
    t, K = x; g = np.random.default_rng(int(K * 10) + len(t)); a = np.arange(4000) * DT; h = -np.log(np.maximum(T[t].sf(a + DT), 1e-300) / np.maximum(T[t].sf(a), 1e-300)); h[T[t].sf(a) < 1e-7] = h[T[t].sf(a) >= 1e-7][-1]; R, N = 24, 200
    s = g.integers(0, 3, (R, N)); e = g.random((R, N)); v = 1 + .05 * g.standard_normal((R, N)); z = np.exp(2j * np.pi * np.arange(3) / 3); r = 0; c = 0
    for k in range(15000):
        f = np.stack([(s == j).mean(1) for j in range(3)], 1); w = np.exp(K * (np.take_along_axis(f, (s + 1) % 3, 1) - np.take_along_axis(f, s, 1))); via = g.random((R, N)) < 1 - np.exp(-h[np.minimum((e / DT).astype(int), 3999)] * v * w); s = np.where(via, (s + 1) % 3, s); e = np.where(via, 0, e + DT * v)
        if k >= 7500 and k % 5 == 4: r = r + np.abs(z[s].mean(1)); c += 1
    r = r / c; return t, K, float(r.mean()), float(r.std(ddof=1) / R ** .5)
if __name__ == '__main__':
    A = json.load(open(sys.argv[1])); mal = 0
    with Pool(3) as p:
        for t, K, m, e in p.imap(uno, [(t, K) for t in T for K in (0, 1, 2, 3)]): a, b = A[f'{t} {K}']; z = (a - m) / (b * b + e * e) ** .5; mal += abs(z) > 3; print(f'{t:13s} K {K}: motore {a:.4f} ± {b:.4f} · Python {m:.4f} ± {e:.4f} · z {z:+.1f}')
    print('UGUALI entro l’errore' if not mal else f'DIVERSI in {mal} casi')
