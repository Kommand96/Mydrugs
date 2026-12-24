# Teste delle relazioni sopra il trovatore: dalla domanda (media dei gettoni, 384 numeri) alle relazioni del grafo. GPL-3.0.
# Uso: python3 teste.py <trovatore.pt> <uscita .npz>
import os, sys, pickle, collections, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from relatore import dati; from legami import LG, V; from addestra_trovatore import Trovatore, Cod, impacchetta
def medie(m, X, fb=256):
    o = np.zeros((len(X), 384), np.float32); ix = sorted(range(len(X)), key=lambda i: len(X[i]))
    with torch.no_grad(), torch.autocast('cpu', torch.bfloat16):
        for k in range(0, len(ix), fb):
            i = ix[k:k + fb]; ids, ma = impacchetta([X[j] for j in i]); h = m.b(input_ids=ids, attention_mask=ma).last_hidden_state.float(); o[i] = ((h * ma[..., None]).sum(1) / ma.sum(1, keepdim=True)).numpy()
    return o
if __name__ == '__main__':
    R, O, N, ix = dati(); n = len(N); C = Cod(); m = Trovatore(da=False); m.load_state_dict(torch.load(sys.argv[1], weights_only=True)); m.eval(); S = {'train': [], 'val': []}
    for i, p, f, u, d in R:
        a, h, b = {ix[x[2]] for x in u if x[2] in ix}, {ix[x[2]] for x in d if x[2] in ix}, {ix[x[4]] for x in d if x[4] in ix}
        if a or b: S[p] += [(L, a, h, b, C.d(O[i]['q'][L])) for L in LG if O[i]['q'].get(L)]
    t = time.time(); X = {p: torch.tensor(medie(m, [x[4] for x in S[p]])) for p in S}; print({p: len(v) for p, v in S.items()}, round(time.time() - t), 's', flush=True)
    def Y(p): 
        y = torch.zeros(len(S[p]), 3, n, dtype=torch.bool)
        for k, x in enumerate(S[p]):
            for t in range(3): y[k, t, list(x[1 + t])] = True
        return y
    yt, yv = Y('train'), Y('val'); mu, sd = X['train'].mean(0), X['train'].std(0); W = nn.Sequential(nn.Dropout(.1), nn.Linear(384, 384), nn.GELU(), nn.Dropout(.2), nn.Linear(384, 3 * n)); op = torch.optim.AdamW(W.parameters(), lr=1e-3, weight_decay=.02); g = torch.Generator().manual_seed(1); EP = 14; tot = EP * (len(X['train']) // 512); sc = torch.optim.lr_scheduler.CosineAnnealingLR(op, tot)
    z = lambda x: W((x - mu) / sd).view(-1, 3, n)
    for ep in range(EP):
        P = torch.randperm(len(X['train']), generator=g); W.train(); s = 0
        for k in range(0, len(P) - 511, 512):
            i = P[k:k + 512]; l = F.log_softmax(z(X['train'][i]), -1); q = torch.logsumexp(l.masked_fill(~yt[i], -1e9), -1); a = yt[i].any(-1); L_ = -(q[a]).mean(); L_.backward(); op.step(); sc.step(); op.zero_grad(); s += float(L_.detach())
    W.eval()
    with torch.no_grad(): v = z(X['val']); r = v.argsort(-1, descending=True); hit = yv.gather(-1, r).cumsum(-1) > 0; a = yv.any(-1); li = np.array([x[0] for x in S['val']])
    for L in ('en', 'it', 'de', 'nl'):
        j = torch.tensor(li == L); print(L, 'riga@1/5/10', [round(float(hit[j & a[:, 0], 0, k - 1].float().mean()), 3) for k in (1, 5, 10)], 'primo passo@5', round(float(hit[j & a[:, 1], 1, 4].float().mean()), 3), 'secondo@5', round(float(hit[j & a[:, 2], 2, 4].float().mean()), 3))
    np.savez(sys.argv[2], rel=np.array(N), mu=mu.numpy(), sd=sd.numpy(), w1=W[1].weight.detach().numpy(), b1=W[1].bias.detach().numpy(), w2=W[4].weight.detach().numpy(), b2=W[4].bias.detach().numpy())
