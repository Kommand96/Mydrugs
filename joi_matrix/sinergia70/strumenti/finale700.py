#!/usr/bin/env python3
# Joi 7.0 — addestramento finale del grafo su tutto lo sviluppo, temperatura tarata fuori campione, pesi a 8 bit per la pagina, e le stesse frasi per il confronto con il JavaScript. GPL-3.0.
# Uso: python3 finale700.py uscita.json
import base64; from prova_cv import *
R, Z, E, O = carica(); ya, yc = bersagli([(r[3], r[4]) for r in R]); g = np.array([r[0] for r in R]); ver = np.array([r[5] for r in R]); QU = 'hctq'; mu = {q: Z[q].mean(0) for q in QU}; sd = {q: float(Z[q].std()) for q in QU}
fa = lambda z: torch.tensor(np.concatenate([(z[q] - mu[q]) / sd[q] for q in QU], 1)).float(); V = fa(Z); w = torch.tensor(np.where(g <= -10000, .15, np.where((g < 0) | ver, 1., .35))).float(); L2 = .003
# fuori campione: ogni messaggio vero letto da un grafo che non l'ha visto
ids = np.array(sorted(E)); fold = {i: k % 8 for k, i in enumerate(np.random.default_rng(3).permutation(ids))}; F = np.array([fold.get(x, -1) for x in g]); S = torch.zeros(len(R), len(A), len(C))
for k in range(8): tr, te = torch.tensor(F != k), torch.tensor((F == k) & ver); S[te] = Grafo(V[tr], ya[tr], yc[tr], w[tr], l2=L2).punti(V[te])
v = np.where((g >= 0) & ver)[0]; Y = torch.log(ya[v][:, :, None] * yc[v][:, None, :] + 1e-12); best = min((float((( S[v] / t).flatten(1).logsumexp(1) - (S[v] / t + Y).flatten(1).logsumexp(1)).mean()), t) for t in np.arange(.6, 3.01, .1)); tau = round(float(best[1]), 1); print('temperatura tarata', tau, 'perdita', round(best[0], 3), 'a τ=1', round(float(((S[v]).flatten(1).logsumexp(1) - (S[v] + Y).flatten(1).logsumexp(1)).mean()), 3))
p = (S[v] / tau).flatten(1).softmax(1).view(len(v), len(A), len(C)); pa = p.sum(2); m, ix = pa.max(1); giuste = ya[v][torch.arange(len(v)), ix]
for a, b in ((0, .2), (.2, .3), (.3, .45), (.45, .6), (.6, 1.01)): q = (m >= a) & (m < b); print(f'sicurezza {a}-{b}: {int(q.sum())} messaggi, apertura fra quelle ammesse {float(giuste[q].mean()):.2f}')
json.dump([dict(i=int(g[x]), L=R[x][1], t=R[x][2], p=[round(float(z), 4) for z in pa[n]], S=(S[x] / tau).round(decimals=3).tolist()) for n, x in enumerate(v)], open(W + 'fuori700.json', 'w'))
G = Grafo(V, ya, yc, w, l2=L2); P = G.P
def q8(M): s = np.abs(M).max(1, keepdims=True) / 127 + 1e-12; return dict(s=[round(float(x), 9) for x in s[:, 0]], w=base64.b64encode(np.round(M / s).astype(np.int8).tobytes()).decode(), n=list(M.shape))
# coppie che stanno bene insieme: viste almeno una volta fra le risposte ammesse; le altre hanno F = −∞
am = np.zeros((len(A), len(C)))
for a, c in [(r[3], r[4]) for r in {r[0]: r for r in R}.values()]:
    for x in a:
        for y in c: am[IA[x], IC[y]] += 1 / len(a)
ok = (am >= .5).astype(np.uint8); print('coppie ammesse', int(ok.sum()), 'di', ok.size)
D = dict(ok=base64.b64encode(ok.tobytes()).decode(), apre=[dict(n=a, **{L: [t for t in APRE[a][L] if t] for L in LINGUE}) for a in A], chiude=[dict(n=c, **{L: [t for t in CHIUDE[c][L] if t] for L in LINGUE}) for c in C], tau=tau, mu={q: [round(float(x), 6) for x in mu[q]] for q in QU}, sd=sd, Ga=q8(P[0].numpy()), Gc=q8(P[2].numpy()), ba=[round(float(x), 5) for x in P[1]], bc=[round(float(x), 5) for x in P[3]], F=q8(P[4].numpy()))
json.dump(D, open(sys.argv[1], 'w'), ensure_ascii=False); print('byte', os.path.getsize(sys.argv[1]))
r = np.random.default_rng(1).choice(len(R), 60, replace=False); X = G.punti(V[r]) / tau; X = X.flatten(1).softmax(1).view_as(X)
json.dump([dict(L=R[i][1], t=R[i][2], pa=[round(float(z), 5) for z in X[n].sum(1)], pc=[round(float(z), 5) for z in X[n].sum(0)], q=[float(z) for z in Z['q'][i]]) for n, i in enumerate(r)], open(W + 'attesi700.json', 'w'), ensure_ascii=False)
