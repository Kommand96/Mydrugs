# taratura del cammino: strategia evolutiva a covarianza diagonale su piste miste
import numpy as np, subprocess, sys, os, time, json
from concurrent.futures import ThreadPoolExecutor
NOMI = [('KF',.5,.25,0,1.2),('KY',.1,.2,0,1),('LONTANI',.10,.012,.08,.14),('AE',.1,.04,0,.25),('AP',.4,.25,0,1.2),(0,.2,.03,.12,.32),(1,.6,.05,.45,.8),(14,.157,.015,.13,.21),(33,.03,.012,0,.06),(18,.944,.6,.1,30),(16,3.61,1.5,.5,12),(17,1.77,1,.2,8),(20,.005,.006,-.01,.03),(32,30,15,0,90),(21,.6,.2,0,1.2),(5,3,1,.5,6),(36,1,.3,.4,3)]
PISTE = ["c 22 .1 .2","c 22 .1 -.2","c 9 0 .15","c 9 0 -.15","c 18 .2 .15","c 18 .2 -.15","c 16 .25 .03","1.5 0 .22 .2","-1.5 .8 .22 .2","0 1.5 .22 .2","1 1 .22 .2","-1.2 -1.5 .25 .2"]
x0 = np.array([n[1] for n in NOMI]); s0 = np.array([n[2] for n in NOMI]); lo = np.array([n[3] for n in NOMI]); hi = np.array([n[4] for n in NOMI]); D = len(NOMI)
def corri(a):
    x, p = a; env = dict(os.environ); env['PARS'] = ','.join(f'{n[0]}={v:.5g}' for n, v in zip(NOMI, x) if isinstance(n[0], int)); env.update({n[0]: f'{v:.5g}' for n, v in zip(NOMI, x) if isinstance(n[0], str)})
    try: r = [float(t) for t in subprocess.run(['/dev/shm/tmp/pista', p], env=env, capture_output=True, text=True, timeout=90).stdout.split()]; return r if len(r) == 4 else [0, 0, -.5, 0]
    except Exception: return [0, 0, -.5, 0]
def valuta(X):
    with ThreadPoolExecutor(4) as ex: R = np.array(list(ex.map(corri, [(x, p) for x in X for p in PISTE]))).reshape(len(X), len(PISTE), 4)
    return -(R[:, :, 0].mean(1) + .5 * R[:, :, 1].mean(1) - .5 * R[:, :, 2].mean(1)), R
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); G = int(sys.argv[2]); L = 8; M = 4; w = np.log(M + .5) - np.log(np.arange(1, M + 1)); w /= w.sum(); mu = 1 / (w ** 2).sum(); m = np.zeros(D); C = np.ones(D); sig = .5; ps = pc = np.zeros(D); cs = (mu + 2) / (D + mu + 5); ds = 1 + cs; cc = 4 / (D + 4); c1 = 2 / ((D + 1.3) ** 2 + mu) * (D + 2) / 3; cm = min(1 - c1, 2 * (mu - 2 + 1 / mu) / ((D + 2) ** 2 + mu) * (D + 2) / 3); chi = np.sqrt(D) * (1 - 1 / (4 * D)); best = (9, None)
    f, R = valuta([x0]); print('inizio', round(f[0], 4), int(R[0, :, 1].sum()), '/12', R[0, :, 1].astype(int), flush=True); best = (f[0], x0)
    for g in range(G):
        z = rng.standard_normal((L, D)); y = z * np.sqrt(C); X = np.clip(x0 + (m + sig * y) * s0, lo, hi); t = time.time(); f, R = valuta(X); o = np.argsort(f); yb = (((X[o[:M]] - x0) / s0 - m) / sig * w[:, None]).sum(0); m = m + sig * yb
        ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * mu) * yb / np.sqrt(C); pc = (1 - cc) * pc + np.sqrt(cc * (2 - cc) * mu) * yb; C = (1 - c1 - cm) * C + c1 * pc ** 2 + cm * (w[:, None] * (((X[o[:M]] - x0) / s0 - m) / sig + yb) ** 2).sum(0); sig *= np.exp(cs / ds * (np.linalg.norm(ps) / chi - 1))
        if f[o[0]] < best[0]: best = (f[o[0]], X[o[0]])
        print(g, 'migliore', round(f[o[0]], 4), int(R[o[0], :, 1].sum()), 'media', round(f.mean(), 4), [int(r[:, 1].sum()) for r in R], 'sigma', round(sig, 3), f'{time.time() - t:.0f}s', flush=True); json.dump({'migliore': best[1].tolist(), 'f': best[0], 'media': np.clip(x0 + m * s0, lo, hi).tolist(), 'nomi': [str(n[0]) for n in NOMI]}, open('/home/user/v697/taraP.json', 'w'))
