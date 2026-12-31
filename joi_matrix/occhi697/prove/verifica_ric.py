#!/usr/bin/env python3
# La rete che riconosce le cose, su stanze mai usate (semi ≥ 9000).  python3 verifica_ric.py <pesi697.bin> <campioni.bin>
import sys, numpy as np
NI = 3462; w = np.fromfile(sys.argv[1], '<f4'); D = np.fromfile(sys.argv[2], '<f4'); D = D[:len(D) // (NI + 1) * (NI + 1)].reshape(-1, NI + 1); X, y = D[:, 1:], D[:, 0].astype(int); y = np.where((y < 0) | (y > 15), 15, y)
H = (96, 48); assert len(w) == 2 * NI + NI * 96 + 96 + 96 * 48 + 48 + 48 * 16 + 16
h1, h2 = H; p = 0
def prendi(n, f=None):
    global p; a = w[p:p + n]; p += n; return a if f is None else a.reshape(f)
mu, sg = prendi(NI), prendi(NI); A, a = prendi(NI * h1, (NI, h1)), prendi(h1); B, b = prendi(h1 * h2, (h1, h2)), prendi(h2); C, c = prendi(h2 * 16, (h2, 16)), prendi(16)
f = lambda z: np.maximum(z, 0)
Z = f(f(np.clip((X - mu) * sg, -6, 6) @ A + a) @ B + b) @ C + c; Z = np.exp(Z - Z.max(1, keepdims=True)); Z /= Z.sum(1, keepdims=True); k, q = Z.argmax(1), Z.max(1)
print(f'{len(y)} sguardi, rete {H}: giusti {100 * (k == y).mean():.1f} %; quando è sicura oltre il 50 % ({100 * (q > .5).mean():.0f} % dei casi): {100 * (k == y)[q > .5].mean():.1f} %; a caso {100 / 16:.0f} %, sempre la più comune {100 * np.bincount(y).max() / len(y):.0f} %')
