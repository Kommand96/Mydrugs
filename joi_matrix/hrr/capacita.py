# Capacità misurata di una HRR (Plate): k coppie ruolo⊛valore sovrapposte in un vettore di d componenti,
# rilettura con il ruolo inverso (involuzione) e pulizia fra N simboli. Si cerca il k massimo con il 99% di riletture giuste.
import numpy as np, json, sys
rng = np.random.default_rng(0)
def vec(n, d): return rng.normal(0, 1 / np.sqrt(d), (n, d))
def conv(a, b): return np.fft.irfft(np.fft.rfft(a) * np.fft.rfft(b), n=a.shape[-1])
def inv(a): return np.concatenate([a[..., :1], a[..., :0:-1]], axis=-1)
def prova(d, k, N, reps=3):
    ok = tot = 0
    for _ in range(reps):
        V = vec(N, d); R = vec(k, d)
        f = rng.integers(0, N, k)
        T = conv(R, V[f]).sum(0)
        q = conv(inv(R), T[None, :])
        ok += (np.argmax(q @ V.T, 1) == f).sum(); tot += k
    return ok / tot
res = []
for N in (1000, 10000, 100000):
    for d in (256, 512, 1024, 2048, 4096):
        lo, hi = 1, 4 * d
        while hi - lo > max(1, lo // 50):
            mid = (lo + hi) // 2
            if prova(d, mid, N) >= 0.99: lo = mid
            else: hi = mid
        res.append(dict(N=N, d=d, k99=lo, c=d / (lo * np.log(N))))
        print(res[-1], flush=True)
json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else 'capacita.json', 'w'), indent=1)
