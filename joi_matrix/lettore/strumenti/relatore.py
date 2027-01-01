# Quale relazione chiede la domanda: tre teste (riga che risponde; primo passo; riga del secondo passo). Prova con caratteristiche a impronta. GPL-3.0.  Uso: python3 relatore.py
import os, sys, pickle, time, collections
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
from caratteristiche import gettoni, caratteristiche; from legami import LG, V
D = 1 << 16
def dati():
    R = pickle.load(open(os.path.join(V, 'relazioni.pkl'), 'rb')); O = pickle.load(open(os.path.join(V, 'oro.pkl'), 'rb')); c = collections.Counter()
    for _, _, _, u, d in R: c.update({x[2] for x in u}); c.update({x[2] for x in d}); c.update({x[4] for x in d})
    N = sorted(p for p, n in c.items() if n >= 3); ix = {p: i for i, p in enumerate(N)}; return R, O, N, ix
def maschera(q, L, E):
    """le entità nominate diventano «xentx», così si impara la forma della domanda"""
    g = gettoni(q)[:40]; via = set(); ini = set()
    for e, i, j, r, n in E[:6]:
        if not via & set(range(i, j)): via |= set(range(i, j)); ini.add(i)
    return ' '.join('xentx' if k in ini else w for k, w in enumerate(g) if k in ini or k not in via)
if __name__ == '__main__':
    torch.set_num_threads(2); R, O, N, ix = dati(); n = len(N); print('relazioni', n); E = {L: pickle.load(open(os.path.join(V, f'leg/tv_{L}.pkl'), 'rb')) for L in LG}; X = {'train': [], 'val': []}
    for i, p, f, u, d in R:
        a, h, b = {ix[x[2]] for x in u if x[2] in ix}, {ix[x[2]] for x in d if x[2] in ix}, {ix[x[4]] for x in d if x[4] in ix}
        if not a and not b: continue
        for L in LG:
            q = O[i]['q'].get(L)
            if q: X[p].append((np.unique(np.array(caratteristiche(maschera(q, L, E[L].get(i, []))) + caratteristiche('§ ' + q), np.int64) % D), a, h, b, L, i))
    m = nn.EmbeddingBag(D, 3 * n, mode='sum'); nn.init.zeros_(m.weight); op = torch.optim.Adagrad(m.parameters(), lr=.15); g = np.random.default_rng(1)
    def lotto(B):
        f = torch.tensor(np.concatenate([x[0] for x in B])); o = torch.tensor(np.cumsum([0] + [len(x[0]) for x in B[:-1]])); w = torch.tensor(np.concatenate([np.full(len(x[0]), max(1, len(x[0])) ** -.5, np.float32) for x in B])); return m(f, o, per_sample_weights=w).view(len(B), 3, n)
    def perd(z, B):
        l = 0
        for t in range(3):
            Y = torch.zeros(len(B), n, dtype=torch.bool)
            for k, x in enumerate(B): Y[k, list(x[1 + t])] = True
            s = Y.any(1)
            if s.any(): p = F.log_softmax(z[s, t], -1); l = l - torch.logsumexp(p.masked_fill(~Y[s], -1e9), 1).mean()
        return l
    def val():
        o = collections.defaultdict(lambda: [0] * 5)
        with torch.no_grad():
            for k in range(0, len(X['val']), 512):
                B = X['val'][k:k + 512]; z = lotto(B).argsort(-1, descending=True).numpy()
                for x, r in zip(B, z):
                    if x[1]:
                        c = o[x[4], 'riga']; c[4] += 1
                        for j, q in enumerate((1, 5, 10, 20)): c[j] += bool(set(r[0, :q].tolist()) & x[1])
                    else:
                        c = o[x[4], 'due']; c[4] += 1
                        for j, q in enumerate((1, 5, 10, 20)): c[j] += bool(set(r[1, :q].tolist()) & x[2] and set(r[2, :q].tolist()) & x[3])
        return {k: [round(v / c[4], 2) for v in c[:4]] + [c[4]] for k, c in o.items() if k[0] in ('en', 'it', 'nl')}
    for ep in range(4):
        P = g.permutation(len(X['train'])); t = 0
        for k in range(0, len(P), 128): B = [X['train'][i] for i in P[k:k + 128]]; l = perd(lotto(B), B); l.backward(); op.step(); op.zero_grad(); t += float(l.detach())
        print(ep, round(t / (len(P) / 128), 3), val(), flush=True)
