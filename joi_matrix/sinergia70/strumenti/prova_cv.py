#!/usr/bin/env python3
# Joi 7.0 — convalida incrociata del grafo sui messaggi etichettati a mano (sviluppo). Un messaggio e le sue traduzioni stanno sempre nella stessa parte. GPL-3.0.
# Uso: python3 prova_cv.py nome:tratti:l2:peso_esempi:scuola[:l2_scuola] …      scuola = quanto conta il primo addestramento sulle coppie umane (0: niente)
import json, os, subprocess, sys; import numpy as np, torch; torch.set_num_threads(int(os.environ.get("FILI", 4))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from grafo700 import *; from tratti700 import tratti, nor, forma
W = '/dev/shm/v700/'; TR = {L: json.load(open(f'/home/user/v692/dati/tr_{L}.json')) for L in LINGUE if L != 'en'}
def traduci(T):
    for L in TR:
        f = f'{W}_agg_{L}.json'; TR[L].update(json.load(open(f)) if os.path.exists(f) else {}); m = [t for t in dict.fromkeys(T) if t not in TR[L]]
        if m: json.dump(m, open(W + '_m.json', 'w')); subprocess.run([sys.executable, os.path.join(Q, '..', '..', 'relazione692', 'strumenti', 'traduci.py'), W + '_m.json', L, f], check=True, capture_output=True); TR[L].update(json.load(open(f)))
def carica(quali='hctu'):
    O = json.load(open(W + 'pool.json')); E = etichette('etichette_pool.txt'); O += [{}] * (1000 - len(O)) + json.load(open(W + 'pool2.json')); E.update({1000 + i: v for i, v in etichette('etichette_pool2.txt').items()})
    if not os.environ.get('PRIMO'):      # secondo giro: altri 220 messaggi e i 160 della prima prova cieca, ormai letti
        O += [{}] * (2000 - len(O)) + json.load(open(W + 'pool3.json')); E.update({2000 + i: v for i, v in etichette('etichette_pool3.txt').items()}); O += [{}] * (3000 - len(O)) + [dict(f=x['f'], L=x['L'], q=x['q'], **({'en': x['q']} if x['L'] == 'en' else {})) for x in json.load(open(os.path.join(D, '..', 'prove', 'cieca_voti.json')))]; E.update({3000 + i: v for i, v in etichette('etichette_cieca1.txt').items()})
    R = []   # (gruppo, lingua, testo, aperture, chiusure, vera)
    X = esempi(); traduci([x[0] for x in X] + [O[i]['en'] for i in E if O[i].get('en')])
    for k, (t, a, c) in enumerate(X): R += [(-1 - k, L, t if L == 'en' else TR[L][t], a, c, False) for L in LINGUE]
    import random; dm = random.Random(7).sample(json.load(open('/home/user/v659/dom_tv.json')), int(os.environ.get('DOM', 250)))      # domande vere di conoscenza (MKQA, parti di addestramento): la parola resta a Joi
    R += [(-10000 - k, L, d['q'][L], ['sapere'], ['niente'], False) for k, d in enumerate(dm) for L in LINGUE if d['q'].get(L)]
    for i, (a, c, j) in E.items():
        o = O[i]
        if o.get('en'): R += [(i, L, o['en'] if L == 'en' else TR[L][o['en']], a, c, L == o['L']) for L in LINGUE]
        else: R.append((i, o['L'], o['q'], a, c, True))
    c = W + 'cache_x.npz'; T = list(dict.fromkeys(r[2] for r in R)); H = {}
    if os.path.exists(c): z = np.load(c, allow_pickle=True); H = {t: k for k, t in enumerate(z['t'].tolist())}; Z = [z[f'x{j}'] for j in range(4)]
    m = [t for t in T if t not in H]
    if m:
        n = tratti(m, 'hctu'); Z = [np.concatenate([Z[j], n[j]]) for j in range(4)] if H else n; H.update({t: len(H) + k for k, t in enumerate(m)}); np.savez(c, t=np.array(list(H), object), **{f'x{j}': Z[j] for j in range(4)})
    ix = [H[r[2]] for r in R]; return R, {**{q: Z[j][ix] for j, q in enumerate('hctu')}, 'q': forma([r[2] for r in R])}, E, O
def scuola(T=.07):
    # coppie umane: battuta -> tipo di risposta che una persona ha dato davvero (vicinanza fra il suo primo/ultimo pezzo e i nodi)
    c = W + 'scuola.npz'
    if os.path.exists(c): z = np.load(c); return {q: z[q] for q in 'hct'}, z['qa'], z['qc']
    from tratti700 import sft; from vettori692 import frasi; o = {q: [] for q in 'hct'}; QA, QC = [], []
    for L in LINGUE:
        d = json.load(open(f'{W}e_{L}.json')); V = np.load(f'{W}v_{L}.npy').astype(np.float32); u = [e['u'] for e in d['E'] if e['c'][0]]; r = [e['c'][0] for e in d['E'] if e['c'][0]]; h, k = sft([d['T'][i] for i in u]); o['h'].append(h); o['c'].append(k); o['t'].append(nor(V[u]))
        for N, k, Z in ((APRE, 0, QA), (CHIUDE, -1, QC)):
            n = [x for x in N if N[x][L][0]]; P = nor(frasi([t for x in n for t in N[x][L]])); B = nor(V[[x[k] for x in r]]); m = np.concatenate([P, B]).mean(0); s = nor(B - m) @ nor(P - m).T; s = s.reshape(len(B), len(n), 2).max(2); s -= s.mean(0); s = np.exp(s / T); z = np.zeros((len(B), len(N)), np.float32); z[:, [list(N).index(x) for x in n]] = s / s.sum(1, keepdims=True); Z.append(z)
    o = {q: np.concatenate(v).astype(np.float32) for q, v in o.items()}; QA, QC = np.concatenate(QA), np.concatenate(QC); np.savez(c, qa=QA, qc=QC, **o); return o, QA, QC
def presuola(X, qa, qc, l2, passi=40):
    P = [torch.zeros(len(A), X.shape[1]), torch.zeros(len(A)), torch.zeros(len(C), X.shape[1]), torch.zeros(len(C))]; [p.requires_grad_() for p in P]; o = torch.optim.LBFGS(P, max_iter=passi, line_search_fn='strong_wolfe')
    def f(): o.zero_grad(); l = -((X @ P[0].T + P[1]).log_softmax(1) * qa).sum(1).mean() - ((X @ P[2].T + P[3]).log_softmax(1) * qc).sum(1).mean() + l2 * (P[0].pow(2).sum() + P[2].pow(2).sum()); l.backward(); return l
    o.step(f); return [p.detach() for p in P]
class Base: pass
if __name__ == '__main__':
    R, Z, E, O = carica(); ya, yc = bersagli([(r[3], r[4]) for r in R]); g = np.array([r[0] for r in R]); ver = np.array([r[5] for r in R]); es = g < 0; ids = np.array(sorted(E)); fold = {i: k % 5 for k, i in enumerate(np.random.default_rng(0).permutation(ids))}; F = np.array([fold.get(x, -1) for x in g]); print('righe', len(R), 'messaggi', len(ids), flush=True)
    for cfg in sys.argv[1:]:
        nome, qu, l2, pe, sc, co = cfg.split(':'); l0 = []; mu = {q: Z[q].mean(0) for q in qu}; sd = {q: Z[q].std() for q in qu}; V = torch.tensor(np.concatenate([(Z[q] - mu[q]) / sd[q] for q in qu], 1)); da = None
        if float(sc):
            o, qa, qc = scuola(); X = torch.tensor(np.concatenate([(o[q] - o[q].mean(0)) / sd[q] for q in qu if q != 'u'], 1)); p = presuola(X, torch.tensor(qa), torch.tensor(qc), float(l0[0]) if l0 else .001); da = Base(); da.P = [float(sc) * x for x in p] + [torch.zeros(len(A), len(C))]; da.P[1] *= 0; da.P[3] *= 0
        ra, rc, rt, cf = [], [], [], []
        for k in range(5):
            tr, te = torch.tensor(F != k), torch.tensor((F == k) & ver); w = torch.tensor(np.where(g <= -10000, .15, np.where(es, float(pe), np.where(ver, 1., .35)))).float()
            G = Grafo(V[tr], ya[tr], yc[tr], w[tr], l2=float(l2), da=da, copri=float(co)); a, c, p, _ = G.scegli(V[te]); i = torch.arange(len(a)); x, y = ya[te][i, a], yc[te][i, c]; ra += x.tolist(); rc += y.tolist(); rt += (x * y).tolist(); cf += p.tolist()
        q = np.argsort(-np.array(cf)); rt = np.array(rt); ra = np.array(ra); n = len(q); print(cfg, 'apertura', round(ra.mean(), 3), 'chiusura', round(np.mean(rc), 3), 'tutte e due', round(rt.mean(), 3), 'metà più sicura', round(ra[q[:n // 2]].mean(), 3), round(rt[q[:n // 2]].mean(), 3), flush=True)
