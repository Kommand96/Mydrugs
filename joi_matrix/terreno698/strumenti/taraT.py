# taratura del cammino sui pendii: strategia evolutiva a covarianza diagonale. uso: taraT.py <seme> <generazioni> <uscita.json> [partenza.json]
import numpy as np, subprocess, sys, os, time, json, re
from concurrent.futures import ThreadPoolExecutor
NOMI = [('GIN_ARR',.25,.12,.05,.8),('GIN_FINE',.3,.12,.05,.8),('ALTO_T',.25,.1,.1,.8),('PENDE',.05,.07,0,.5),('PENDE_S',1.5,1,0,4),('PIEGA_B',.4,.3,-.5,2),('PIEGA_T',.6,.5,-.5,3),('ANCA_T',4,2.5,.5,20),('FUORI',.35,.15,0,1),('FUORI_DA',.1,.05,0,.3),('SALE',.4,.1,.15,.6),('TARDI',.05,.05,0,.25),
 ('D_TP',.3,.15,-.25,1),('D_TD',.3,.15,-.12,1),('D_ALZA',0,.012,-.02,.08),('D_LARGA',0,.015,-.05,.08),('D_KP',0,.2,-.6,1),('D_PREC',0,.4,-.8,3),('D_KD',0,.15,-.3,.8),('D_ROT',0,.01,-.03,.05),('D_LU',-.1,.15,-.6,.5)]
PISTE = [(8,0,0),(12,0,2),(16,0,0),(20,0,0),(10,90,1),(14,-90,0),(12,45,0),(15,-135,2),(6,20,3),(25,180,0)]      # gradi, verso, materiale
x0 = np.array([n[1] for n in NOMI]); s0 = np.array([n[2] for n in NOMI]); lo = np.array([n[3] for n in NOMI]); hi = np.array([n[4] for n in NOMI]); D = len(NOMI); PROG = os.environ.get('PROG', '/dev/shm/tmp/pendT')
def corri(a):
    x, (g, v, mt) = a; env = dict(os.environ); env.update({n[0]: f'{u:.5g}' for n, u in zip(NOMI, x)})
    try:
        t = subprocess.run([PROG, str(g), str(v), str(mt), '.3', '.6', '0', '.15', '.1'], env=env, capture_output=True, text=True, timeout=70).stdout
        m = re.search(r'strada .*?: (\w+) +([\d.]+) s, manca ([\d.]+), passi (\d+)/(\d+), +(\d+) W', t)
        if not m: return (0., 0, 2000.)
        ok = m[1] == 'ok'; return (1. if ok else min(1, int(m[4]) / max(int(m[5]), 1)) * .8, ok, float(m[6]))
    except Exception: return (0., 0, 2000.)
def valuta(X):
    with ThreadPoolExecutor(int(os.environ.get('NP', 4))) as ex: R = np.array(list(ex.map(corri, [(x, p) for x in X for p in PISTE])), float).reshape(len(X), len(PISTE), 3)
    return -(R[:, :, 0].mean(1) + .5 * R[:, :, 1].mean(1) - np.minimum(R[:, :, 2], 1500).mean(1) / 3000), R
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); G = int(sys.argv[2]); L = 10; M = 5; w = np.log(M + .5) - np.log(np.arange(1, M + 1)); w /= w.sum(); mu = 1 / (w ** 2).sum(); m = np.zeros(D); C = np.ones(D); sig = .6; ps = pc = np.zeros(D); cs = (mu + 2) / (D + mu + 5); ds = 1 + cs; cc = 4 / (D + 4); c1 = 2 / ((D + 1.3) ** 2 + mu) * (D + 2) / 3; cm = min(1 - c1, 2 * (mu - 2 + 1 / mu) / ((D + 2) ** 2 + mu) * (D + 2) / 3); chi = np.sqrt(D) * (1 - 1 / (4 * D))
    if len(sys.argv) > 4: j = json.load(open(sys.argv[4])); m = (np.array([j['media'][j['nomi'].index(n[0])] if n[0] in j['nomi'] else n[1] for n in NOMI]) - x0) / s0; sig = .4
    f, R = valuta([np.clip(x0 + m * s0, lo, hi)]); print('inizio', round(f[0], 4), R[0, :, 1].astype(int), flush=True); best = (f[0], np.clip(x0 + m * s0, lo, hi))
    for g in range(G):
        z = rng.standard_normal((L, D)); y = z * np.sqrt(C); X = np.clip(x0 + (m + sig * y) * s0, lo, hi); t = time.time(); f, R = valuta(X); o = np.argsort(f); yb = (((X[o[:M]] - x0) / s0 - m) / sig * w[:, None]).sum(0); mv = m; m = m + sig * yb
        ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * mu) * yb / np.sqrt(C); pc = (1 - cc) * pc + np.sqrt(cc * (2 - cc) * mu) * yb; C = (1 - c1 - cm) * C + c1 * pc ** 2 + cm * (w[:, None] * (((X[o[:M]] - x0) / s0 - mv) / sig) ** 2).sum(0); sig *= np.exp(cs / ds * (np.linalg.norm(ps) / chi - 1))
        if f[o[0]] < best[0]: best = (f[o[0]], X[o[0]])
        print(g, 'migliore', round(f[o[0]], 4), R[o[0], :, 1].astype(int), 'media', round(f.mean(), 4), [int(r[:, 1].sum()) for r in R], 'sigma', round(sig, 3), f'{time.time() - t:.0f}s', flush=True); json.dump({'migliore': best[1].tolist(), 'f': best[0], 'media': np.clip(x0 + m * s0, lo, hi).tolist(), 'nomi': [n[0] for n in NOMI]}, open(sys.argv[3], 'w'))
