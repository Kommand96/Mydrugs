# Classificatore delle emozioni (GoEmotions, 27 più «neutro») in sette lingue: regressione logistica a più etichette sulle caratteristiche hash della 6.5.5,
# più uno strato denso sui vettori del codificatore. Gradienti a mano (numpy). Uso: python3 emozioni.py [--lingue it,en] [--prova] [--epoche n]
# Taratura (soglie, classi ammesse) sulla validazione; con --prova calcola la prova finale (una volta sola).
import os, sys, json, argparse, time
import numpy as np, scipy.sparse as sp, multiprocessing as mp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
from caratteristiche import caratteristiche, D
from emozioni_dati import CLASSI, G as CART
LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; K = len(CLASSI)
def csr(tt):
    F = [np.asarray(caratteristiche(t), np.int64) % D for t in tt]; n = np.array([len(f) for f in F]); ptr = np.r_[0, np.cumsum(n)]
    return sp.csr_matrix((np.repeat(1 / np.sqrt(np.maximum(n, 1)), n).astype(np.float32), np.concatenate(F).astype(np.int32), ptr), shape=(len(F), D))
def leggi(L):
    R = [json.loads(l) for l in open(os.path.join(CART, L + '.jsonl'))]; o = {}
    for p in ('train', 'validation', 'test'):
        r = [x for x in R if x['p'] == p]; Y = np.zeros((len(r), K), np.float32)
        for i, x in enumerate(r): Y[i, x['e']] = 1
        o[p] = (csr([x['t'] for x in r]), Y)
    return L, o
def f1(P, Y, s):
    H = P >= s; tp = (H & (Y > 0)).sum(0); return 2 * tp / np.maximum(H.sum(0) + Y.sum(0), 1)
def soglie(P, Y):
    u = np.arange(.02, .9, .01); F = np.array([f1(P, Y, x) for x in u]); return u[F.argmax(0)]
sig = lambda z: 1 / (1 + np.exp(-np.clip(z, -30, 30)))
class Modello:
    """z = X·W + relu(X·E·A)·B + b   con E = vettori addestrati del codificatore (fissi)"""
    def __init__(s, E, h=256, seme=658):
        g = np.random.default_rng(seme); s.E = E; d = E.shape[1]
        s.p = {'W': np.zeros((D, K), np.float32), 'A': g.normal(0, d ** -.5, (d, h)).astype(np.float32), 'B': np.zeros((h, K), np.float32), 'b': np.full(K, -3, np.float32)}; s.m = {k: (np.zeros_like(v), np.zeros_like(v)) for k, v in s.p.items()}; s.t = 0
    def avanti(s, X, g=None):
        h = np.asarray(X @ s.E) * 4; a = np.maximum(h @ s.p['A'], 0)
        if g is not None: a = a * (g.random(a.shape) < .5) * 2
        return h, a, np.asarray(X @ s.p['W']) + a @ s.p['B'] + s.p['b']
    def passo(s, X, Y, lr, l2, g):
        h, a, z = s.avanti(X, g); e = (sig(z) - Y) / len(Y); q = s.p; G = {'B': a.T @ e, 'b': e.sum(0), 'A': h.T @ ((e @ q['B'].T) * (a > 0))}; s.t += 1
        c = np.unique(X.indices); Xc = sp.csr_matrix((X.data, np.searchsorted(c, X.indices), X.indptr), shape=(X.shape[0], len(c))); G['W'] = np.asarray(Xc.T @ e) + l2 * q['W'][c]
        for k in q:
            i = c if k == 'W' else slice(None); m, v = s.m[k]; m[i] = .9 * m[i] + .1 * G[k]; v[i] = .999 * v[i] + .001 * G[k] ** 2
            q[k][i] -= (lr * (1 if k == 'W' else .15)) * (m[i] / (1 - .9 ** s.t)) / (np.sqrt(v[i] / (1 - .999 ** s.t)) + 1e-8)
    def prob(s, X): return np.concatenate([sig(s.avanti(X[i:i + 4096])[2]) for i in range(0, X.shape[0], 4096)])
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--lingue', default=','.join(LG)); ap.add_argument('--epoche', type=int, default=4); ap.add_argument('--lr', type=float, default=.01); ap.add_argument('--l2', type=float, default=1e-6); ap.add_argument('--prova', action='store_true'); ap.add_argument('--out', default='emozioni.npz'); a = ap.parse_args(); LL = a.lingue.split(',')
    with mp.get_context('fork').Pool(3) as p: R = dict(p.map(leggi, LL, chunksize=1))
    E = np.load(os.environ.get('JOI_CODIFICATORE', '/home/user/vere/modello_umane.npz'))['E']; g = np.random.default_rng(658); m = Modello(E); best = -1; t0 = time.time(); tot = a.epoche * sum(len(R[L]['train'][1]) // 256 for L in LL); k = 0
    for ep in range(a.epoche):
        B = [(L, i) for L in LL for i in np.array_split(g.permutation(len(R[L]['train'][1])), len(R[L]['train'][1]) // 256)]; g.shuffle(B)
        for L, i in B: X, Y = R[L]['train']; m.passo(X[i], Y[i], a.lr * .5 * (1 + np.cos(np.pi * k / tot)), a.l2, g); k += 1
        P = {L: m.prob(R[L]['validation'][0]) for L in LL}; Y = R[LL[0]]['validation'][1]; s = soglie(np.concatenate(list(P.values())), np.concatenate([Y] * len(LL))); v = {L: float(f1(P[L], Y, s).mean()) for L in LL}; me = np.mean(list(v.values()))
        print('ep', ep, {L: round(x, 3) for L, x in v.items()}, 'media', round(me, 4), round(time.time() - t0), 's', flush=True)
        if me > best: best = me; np.savez(os.path.join(CART, a.out), s=s, **m.p)
    z = np.load(os.path.join(CART, a.out)); m.p = {k: z[k] for k in m.p}; s = z['s']; P = {L: m.prob(R[L]['validation'][0]) for L in LL}; Y = R[LL[0]]['validation'][1]; PP = np.concatenate(list(P.values())); YY = np.concatenate([Y] * len(LL))
    # per nominare l'emozione serve più certezza: la soglia più bassa con precisione ≥ 60% e almeno 30 casi in validazione; altrimenti la classe non si nomina
    alta = np.full(K, 2.)
    for c in range(K):
        for u in np.arange(.2, .97, .01):
            H = PP[:, c] >= u
            if H.sum() < 30 * len(LL) / 7: break
            if YY[H, c].mean() >= .6: alta[c] = u; break
    np.savez(os.path.join(CART, a.out), s=s, alta=alta, **m.p); r = {'validazione_F1': {L: float(f1(P[L], Y, s).mean()) for L in LL}, 'classi': {CLASSI[c]: {'F1': round(float(f1(PP, YY, s)[c]), 3), 'soglia': round(float(s[c]), 2), 'soglia_alta': round(float(alta[c]), 2), 'richiamo_alta': round(float((PP[YY[:, c] > 0, c] >= alta[c]).mean()), 3)} for c in range(K)}}
    if a.prova:
        r['prova'] = {}
        for L in LL: X, T = R[L]['test']; Q = m.prob(X); H = Q >= alta; r['prova'][L] = {'F1_macro': float(f1(Q, T, s).mean()), 'esatta_prima': float(T[np.arange(len(T)), Q.argmax(1)].mean()), 'precisione_nominate': float((H & (T > 0))[:, :27].sum() / max(H[:, :27].sum(), 1)), 'frasi_nominate': float(H[:, :27].any(1).mean())}
        b = R[LL[0]]['train'][1].mean(0).argmax(); r['sempre_neutro'] = {'F1_macro': float(f1((np.arange(K) == b)[None].repeat(len(T), 0).astype(float), T, .5).mean()), 'esatta_prima': float(T[:, b].mean())}
        json.dump(r, open(os.path.join(QUI, '..', 'risultati', 'emozioni.json'), 'w'), indent=1)
    print(json.dumps(r, indent=0))
if __name__ == '__main__': main()
