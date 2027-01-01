# Joi 6.8 — nella riga scelta ci sono più valori («film diretti: A (1998), B (2001)…»): quale risponde alla domanda? «il primo», «l'ultimo», il più noto, quello con lo stesso ruolo. GPL-3.0.
# Uso: python3 valori_modello.py cartella uscita.pt [giri]      legge le righe giuste con più valori scritte da righe_estrai.js
import sys, os, json, glob, collections, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
U, OUT = sys.argv[1:3]; GIRI = int(sys.argv[3]) if len(sys.argv) > 3 else 6; LL = 'it,en,es,fr,de,nl,pt'.split(','); torch.manual_seed(1); torch.set_num_threads(int(os.environ.get('FILI', 4))); MX = 80; NF = 12
def indizi(V, ap):
    """V: [giusto, anno, notorietà, parole in comune] per valore → indizi"""
    n = len(V); an = np.array([np.nan if v[1] is None else v[1] for v in V], float); no = np.array([v[2] for v in V], float); X = np.zeros((n, NF), np.float32); k = np.isfinite(an)
    if k.any():
        u = np.sort(an[k]); m = len(u); lo, hi = np.searchsorted(u, an[k], 'left'), np.searchsorted(u, an[k], 'right'); X[k, 0] = lo / m; X[k, 1] = lo == 0; X[k, 2] = hi == m; X[k, 3] = np.clip((an[k] - 1960) / 60, -3, 1.2); X[k, 4] = 1; X[k, 9] = lo == 1; X[k, 10] = hi == m - 1
    X[:, 5] = (no.max() - no) / 30; X[:, 6] = no / 60; X[:, 7] = [v[3] for v in V]; X[:, 8] = np.arange(n) / 20; X[:, 11] = ap; return X      # 11: vale ancora («2024–»)
def leggi(s, st):
    Q, X, P, Y, D = [], [], [], [], []
    for d in ('cm', 'tv', 'sg'):
        for L in LL:
            for f in sorted(glob.glob(f'{U}/x_{d}_{s}_{L}.*.q')):
                q = np.fromfile(f, '<i2').reshape(-1, 576)
                for i, (l, m) in enumerate(zip(open(f[:-2] + '.j'), open(f[:-2] + '.a'))):
                    for (s_, p, V), ap in list(zip(json.loads(l)['v'], json.loads(m)))[:3]:
                        if 1 < len(V) <= MX and 0 < sum(v[0] for v in V) < len(V): Q.append(q[i]); X.append(indizi(V, ap)); P.append(p); Y.append([v[0] for v in V]); D.append((d, L))
    q = np.array(Q, np.float32); q[:, :192] /= 32767 / 14; q[:, 192:] /= 1000
    if st is None: st = (q[:, 192:].mean(0), q[:, 192:].std(0) + 1e-3)
    q[:, 192:] = (q[:, 192:] - st[0]) / st[1]; return torch.from_numpy(q), X, P, Y, D, st
class Valori(nn.Module):
    def __init__(s, nP, c=.3): super().__init__(); s.q = nn.Linear(576, 32); s.p = nn.Embedding(nP, 12); s.a = nn.Linear(NF + 32 + 12, 48); s.b = nn.Linear(48, 1); s.w = nn.Linear(32 + 12, NF); s.c = nn.Dropout(c); nn.init.normal_(s.p.weight, std=.1)
    def forward(s, q, X, p):
        z = torch.cat([torch.tanh(s.q(s.c(q))), s.p(p)], 1); Z = z[:, None].expand(-1, X.shape[1], -1); return s.b(F.gelu(s.a(torch.cat([X, Z], -1))))[..., 0] + (s.w(z)[:, None] * X).sum(-1)
def fascio(X, Y, ix):
    n = max(len(Y[i]) for i in ix); A = np.zeros((len(ix), n, NF), np.float32); B = np.zeros((len(ix), n), np.float32); M = np.zeros((len(ix), n), bool)
    for k, i in enumerate(ix): m = len(Y[i]); A[k, :m] = X[i]; B[k, :m] = Y[i]; M[k, :m] = 1
    return torch.from_numpy(A), torch.from_numpy(B), torch.from_numpy(M)
if __name__ == '__main__':
    q, X, P, Y, D, st = leggi('train', None); dq, dX, dP, dY, dD, _ = leggi('dev', st); c = collections.Counter(P); R = {p: i + 1 for i, (p, k) in enumerate(sorted((p, k) for p, k in c.items() if k >= 60))}; pi, dp = (torch.tensor([R.get(p, 0) for p in x]) for x in (P, dP)); print(len(X), 'righe con più valori,', len(dX), 'di sviluppo,', len(R), 'relazioni')
    M = Valori(len(R) + 1); n = len(X); B = 256; o = torch.optim.AdamW(M.parameters(), 2e-3, weight_decay=.05); sc = torch.optim.lr_scheduler.OneCycleLR(o, 4e-3, total_steps=GIRI * (n // B) + 1)
    def prova(f):
        r = np.zeros(len(dX)); 
        for a in range(0, len(dX), 1024): ix = range(a, min(len(dX), a + 1024)); A, Yb, K = fascio(dX, dY, ix); r[a:a + 1024] = Yb.gather(1, f(ix, A).masked_fill(~K, -1e9).argmax(1, keepdim=True))[:, 0].numpy()
        g = collections.defaultdict(list); [g[d].append(x) for (d, _), x in zip(dD, r)]; return round(r.mean(), 3), {d: round(float(np.mean(v)), 3) for d, v in g.items()}
    print('più noto', prova(lambda ix, A: A[..., 6]), 'primo', prova(lambda ix, A: -A[..., 8]))
    for g in range(GIRI):
        M.train(); s = 0
        for ix in torch.randperm(n)[:n // B * B].view(-1, B): A, Yb, K = fascio(X, Y, ix.tolist()); z = M(q[ix], A, pi[ix]).masked_fill(~K, -1e9).log_softmax(1); l = -torch.logsumexp(z.masked_fill(Yb == 0, -1e9), 1).mean(); o.zero_grad(); l.backward(); o.step(); sc.step(); s += l.item()
        M.eval()
        with torch.no_grad(): print('giro', g, round(s / (n // B), 3), prova(lambda ix, A: M(dq[list(ix)], A, dp[list(ix)])), flush=True)
    torch.save(dict(M=M.state_dict(), P=R, st=st), OUT); print(sum(p.numel() for p in M.parameters()), 'pesi')
