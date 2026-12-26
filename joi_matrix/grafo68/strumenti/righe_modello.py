# Joi 6.8 — la rete che sceglie la riga del grafo che risponde a una domanda, o dice che nessuna risponde. GPL-3.0.
# Uso: python3 righe_modello.py cartella uscita.pt [giri]      legge x_{cm,tv}_{train,dev}_{lingua}.{0,1}.{q,r,j} (righe_estrai.js); env DATI=cm,tv  LL=it,en,…  H, SEME
import sys, os, json, glob, collections, math, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
U, OUT = sys.argv[1:3]; GIRI = int(sys.argv[3]) if len(sys.argv) > 3 else 6; LL = os.environ.get('LL', 'it,en,es,fr,de,nl,pt').split(','); DATI = os.environ.get('DATI', 'cm,tv,sg').split(','); H = int(os.environ.get('H', 192)); K = 96; torch.manual_seed(int(os.environ.get('SEME', 1))); torch.set_num_threads(4)
DT = np.dtype([('q', '<u4'), ('s', 'u1'), ('nv', 'u1'), ('ok', 'u1'), ('z', 'u1'), ('p', '<i2'), ('A', '<i2'), ('H', '<i2'), ('B', '<i2')])
def leggi(d, s):
    Q, R, J, base = [], [], [], 0
    for L in LL:
        for f in sorted(glob.glob(f'{U}/x_{d}_{s}_{L}.*.q')):
            b = f[:-2]; q = np.fromfile(f, '<i2').reshape(-1, 576); r = np.fromfile(b + '.r', DT); j = [json.loads(l) for l in open(b + '.j')]; assert len(j) == len(q), (f, len(j), len(q)); r['q'] += base; base += len(q); Q.append(q); R.append(r); J += j
    return np.concatenate(Q), np.concatenate(R), J
def unisci(X):
    Q, R, J, b = [], [], [], 0
    for q, r, j in X: r = r.copy(); r['q'] += b; b += len(q); Q.append(q); R.append(r); J += j
    return np.concatenate(Q), np.concatenate(R), J
MASSIMO_T = 6
def prepara(X, P, T, st):
    Q, R, J = X; n = len(Q); fuori = np.zeros(n + 1, np.int64); np.add.at(fuori, R['q'].astype(np.int64) + 1, 1); off = np.cumsum(fuori)
    q = Q.astype(np.float32); q[:, :192] /= 32767 / 14; q[:, 192:] = (q[:, 192:] / 1000 - st[0]) / st[1]; ne = np.array([len(j['E']) for j in J]); eo = np.concatenate([[0], np.cumsum(ne)]); ef = np.zeros((eo[-1], 8), np.float32); et = np.zeros((eo[-1], MASSIMO_T), np.int64); k = 0
    for j in J:
        for s, (e, sc, mg, no, i, jj, rg, tt) in enumerate(j['E']):
            ef[k] = [sc / 8, mg / 4, no / 30, s / 7, (jj - i) / 5, i / max(1, j['w']), rg / 3, (jj - i) / max(1, j['w'])]; t = [T[x] for x in tt if x in T][:MASSIMO_T]; et[k, :len(t)] = t; k += 1
    rf = np.stack([np.clip(R[c].astype(np.float32) / 1000, -9, 0) / 4 for c in 'AHB'] + [np.log1p(R['nv']).astype(np.float32) / 3, (R['nv'] == 1).astype(np.float32)], 1); pi = np.array([P.get(int(p), 0) for p in range(-32768, 32768)], np.int64)[R['p'].astype(np.int64) + 32768]
    return dict(q=torch.from_numpy(q), off=torch.from_numpy(off), e=torch.from_numpy(eo[R['q'].astype(np.int64)] + R['s']), ef=torch.from_numpy(ef), et=torch.from_numpy(et), rf=torch.from_numpy(rf), p=torch.from_numpy(pi), ok=torch.from_numpy(R['ok'].astype(np.float32)), J=J)
class Rete(nn.Module):
    def __init__(s, nP, nT, cade=float(os.environ.get('CADE', .3))):
        super().__init__(); s.a = nn.Linear(576, H); s.b = nn.Linear(H, K); s.p = nn.Embedding(nP, 48); s.t = nn.Embedding(nT, 24, padding_idx=0); s.r = nn.Linear(48 + 24 + 13, K); s.c = nn.Linear(K * 2 + 13, 48); s.d = nn.Linear(48, 1); s.n = nn.Linear(K + 2, 1); s.cade = nn.Dropout(cade); nn.init.normal_(s.p.weight, std=.1); nn.init.normal_(s.t.weight, std=.1); s.t.weight.data[0] = 0
    def forward(s, D, ix):
        off, z = D['off'], s.b(s.cade(F.gelu(s.a(s.cade(D['q'][ix]))))); lun = off[ix + 1] - off[ix]; g = torch.repeat_interleave(torch.arange(len(ix)), lun); r = torch.arange(int(lun.sum())) - torch.repeat_interleave(torch.cumsum(lun, 0) - lun, lun) + torch.repeat_interleave(off[ix], lun)
        e = D['e'][r]; f = torch.cat([D['ef'][e], D['rf'][r]], 1); v = torch.tanh(s.r(torch.cat([s.p(D['p'][r]), s.t(D['et'][e]).sum(1), f], 1))); m = z[g] * v; y = m.sum(1) / 4 + s.d(F.gelu(s.c(s.cade(torch.cat([m, v, f], 1)))))[:, 0]
        mx = torch.full((len(ix),), -9.).scatter_reduce(0, g, D['rf'][r, 0], 'amax'); me = torch.full((len(ix),), -9.).scatter_reduce(0, g, D['ef'][e, 0], 'amax'); return y, s.n(torch.cat([z, mx[:, None], me[:, None]], 1))[:, 0], g, r
def lse(x, g, n, w=None):
    if w is not None: x = x + torch.log(w)
    m = torch.full((n,), -1e9).scatter_reduce(0, g, x, 'amax').detach(); return m + torch.log(torch.zeros(n).index_add(0, g, torch.exp(x - m[g])) + 1e-30)
def misura(M, D, nome, vedi=True):
    M.eval(); o = []; n = len(D['q'])
    with torch.no_grad():
        for a in range(0, n, 2048):
            ix = torch.arange(a, min(n, a + 2048)); y, n0, g, r = M(D, ix); k = len(ix); m = torch.full((k,), -1e9).scatter_reduce(0, g, y, 'amax'); tot = torch.logaddexp(lse(y, g, k), n0); vince = torch.zeros(k).index_add(0, g, ((y == m[g]) * D['ok'][r])) > 0; c = torch.zeros(k).index_add(0, g, D['ok'][r]) > 0; o.append(torch.stack([torch.exp(m - tot), vince.float(), c.float(), torch.exp(n0 - tot)], 1))
    o = torch.cat(o).numpy(); L = np.array([j['L'] for j in D['J']]); s = {}
    for l in ['tutte'] + (LL if vedi else []):
        x = o if l == 'tutte' else o[L == l]
        if len(x): u = x[np.argsort(-x[:, 0])]; pr = np.cumsum(u[:, 1]) / np.arange(1, len(u) + 1); s[l] = dict(n=len(x), possibile=round(float(x[:, 2].mean()), 3), giusta=round(float(x[:, 1].mean()), 3), se_c_e=round(float(x[x[:, 2] > 0, 1].mean()), 3), a70=round(float(((pr >= .7) * np.arange(1, len(u) + 1)).max() / len(u)), 3), a85=round(float(((pr >= .85) * np.arange(1, len(u) + 1)).max() / len(u)), 3))
    print(nome, json.dumps(s if vedi else s['tutte'])); return s['tutte'], o
if __name__ == '__main__':
    t0 = time.time(); tr = unisci([leggi(d, 'train') for d in DATI]); dv = {d: leggi(d, 'dev') for d in ('cm', 'tv', 'sg') if glob.glob(f'{U}/x_{d}_dev_*.q')}; h = tr[0][::7, 192:].astype(np.float32) / 1000; st = (h.mean(0), h.std(0) + 1e-3)
    c = collections.Counter(tr[1]['p'].tolist()); P = {p: i + 1 for i, (p, k) in enumerate(sorted(c.items())) if k >= 200}; P = {p: i + 1 for i, p in enumerate(P)}; ct = collections.Counter(t for j in tr[2] for e in j['E'] for t in set(e[7])); T = {t: i + 1 for i, (t, k) in enumerate(ct.most_common()) if k >= 400}; print(len(tr[0]), 'domande', len(tr[1]), 'righe', len(P), 'relazioni', len(T), 'tipi', round(time.time() - t0), 's', flush=True)
    A = prepara(tr, P, T, st); del tr; V = {d: prepara(x, P, T, st) for d, x in dv.items()}; M = Rete(len(P) + 1, len(T) + 1); print(sum(p.numel() for p in M.parameters()), 'pesi'); n = len(A['q']); o = torch.optim.AdamW(M.parameters(), lr=2e-3, weight_decay=float(os.environ.get('WD', .05))); B = 256; passi = GIRI * (n // B); sc = torch.optim.lr_scheduler.OneCycleLR(o, 3e-3, total_steps=passi + 1, pct_start=.1)
    for g in range(GIRI):
        M.train(); t = time.time(); s = 0; ordine = torch.randperm(n)
        for a in range(0, n - B + 1, B):
            ix = ordine[a:a + B]; y, n0, gg, r = M(A, ix); k = len(ix); ok = A['ok'][r]; c = torch.zeros(k).index_add(0, gg, ok) > 0; tot = torch.logaddexp(lse(y, gg, k), n0); su = lse(y, gg, k, ok + 1e-12); p = torch.where(c, su, n0) - tot; L = -p.mean(); o.zero_grad(); L.backward(); nn.utils.clip_grad_norm_(M.parameters(), 1); o.step(); sc.step(); s += L.item()
        print('giro', g, round(s / (n // B), 4), round(time.time() - t), 's', flush=True); [misura(M, V[d], d, g == GIRI - 1) for d in V]
        torch.save(dict(M=M.state_dict(), P=P, T=T, st=st, H=H), OUT)
