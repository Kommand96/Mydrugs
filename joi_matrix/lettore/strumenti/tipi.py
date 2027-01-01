# Che tipo di cosa chiede la domanda (persona, cantante, città, film, anno, quantità…): testa sopra il trovatore, addestrata sulle risposte giuste di addestramento. GPL-3.0.
# Uso: python3 tipi.py <trovatore.pt> <uscita .npz>
import os, sys, pickle, collections, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from legami import LG, V; from addestra_trovatore import Trovatore, Cod; from teste import medie
VAL = ['@numero', '@data', '@quantità', '@frase']; DA = {'numerical': 0, 'number': 0, 'date': 1, 'number_with_unit': 2, 'short_phrase': 3}
if __name__ == '__main__':
    O = pickle.load(open(os.path.join(V, 'oro.pkl'), 'rb')); Z = np.load(os.path.join(V, 'grafo.npz')); s, p, k, x = Z['s'], Z['p'], Z['k'], Z['x']; g = set().union(*(v['e'] for v in O.values())); i = np.flatnonzero(((p == 31) | (p == 106)) & (k == 0)); i = i[np.isin(s[i], np.fromiter(g, np.int64))]; T = collections.defaultdict(set)
    for a, b in zip(s[i].tolist(), x[i].tolist()): T[a].add(b)
    c = collections.Counter(t for v in O.values() if v['p'] == 'train' for t in set().union(*(T[e] for e in v['e'])) if v['e']); N = [t for t, n in c.most_common(400) if n >= 6]; ix = {t: j for j, t in enumerate(N)}; n = len(N) + len(VAL); print('tipi', len(N), c.most_common(12))
    C = Cod(); m = Trovatore(da=False); m.load_state_dict(torch.load(sys.argv[1], weights_only=True)); m.eval(); S = {'train': [], 'val': []}
    for v in O.values():
        y = {ix[t] for e in v['e'] for t in T[e] if t in ix} if v['e'] else {len(N) + DA[r[0]] for r in v['ris'] if r[0] in DA}
        if y: S[v['p']] += [(L, y, C.d(v['q'][L])) for L in LG if v['q'].get(L)]
    t0 = time.time(); X = {q: torch.tensor(medie(m, [r[2] for r in S[q]])) for q in S}; print({q: len(v) for q, v in S.items()}, round(time.time() - t0), 's', flush=True); Y = {}
    for q in S:
        Y[q] = torch.zeros(len(S[q]), n)
        for j, r in enumerate(S[q]): Y[q][j, list(r[1])] = 1
    mu, sd = X['train'].mean(0), X['train'].std(0); torch.manual_seed(1); W = nn.Sequential(nn.Dropout(.1), nn.Linear(384, 192), nn.GELU(), nn.Dropout(.2), nn.Linear(192, n)); op = torch.optim.AdamW(W.parameters(), lr=1e-3, weight_decay=.02); EP = 12; sc = torch.optim.lr_scheduler.CosineAnnealingLR(op, EP * (len(X['train']) // 512))
    for ep in range(EP):
        P = torch.randperm(len(X['train'])); W.train(); l = 0
        for j in range(0, len(P) - 511, 512): i = P[j:j + 512]; L_ = F.binary_cross_entropy_with_logits(W((X['train'][i] - mu) / sd), Y['train'][i]) * n / 8; L_.backward(); op.step(); sc.step(); op.zero_grad(); l += float(L_.detach())
        W.eval()
        with torch.no_grad(): z = W((X['val'] - mu) / sd)
        a = z.argmax(1); print(ep, round(l, 1), 'val: primo tipo giusto', round(float(Y['val'].gather(1, a[:, None]).mean()), 3), 'perdita', round(float(F.binary_cross_entropy_with_logits(z, Y['val'])) * n / 8, 4), flush=True)
    np.savez(sys.argv[2], rel=np.array(N + [-1 - j for j in range(len(VAL))]), mu=mu.numpy(), sd=sd.numpy(), w1=W[1].weight.detach().numpy(), b1=W[1].bias.detach().numpy(), w2=W[4].weight.detach().numpy(), b2=W[4].bias.detach().numpy())
