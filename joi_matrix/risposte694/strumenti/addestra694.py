#!/usr/bin/env python3
# Joi 6.9.4 — il riconoscitore degli argomenti: i vettori che la pagina calcola già (impronte e contesto 6.5.5, trovatore 6.5.9: 832 numeri) -> h -> argomenti, più una correzione sulle parole. Una rete per sette lingue. GPL-3.0.
# Uso: python3 addestra694.py cartella uscita.npz [h] [bit] [epoche] [lingue]
import warnings; warnings.filterwarnings('ignore')
import sys, os, json, time, numpy as np, scipy.sparse as sp, torch
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [Q, os.path.join(Q, '..', '..', 'sft', 'strumenti'), os.path.join(Q, '..', '..', 'sinergia70', 'strumenti')]
from caratteristiche import matrice; from pezzi import pezzi
D, OUT = sys.argv[1:3]; hid = int(sys.argv[3]) if len(sys.argv) > 3 else 160; bit = int(sys.argv[4]) if len(sys.argv) > 4 else 12; EP = int(sys.argv[5]) if len(sys.argv) > 5 else 6; LG = (sys.argv[6] if len(sys.argv) > 6 else 'it,en,es,fr,de,nl,pt').split(','); torch.manual_seed(694); torch.set_num_threads(4); t0 = time.time()
sft = np.load('/home/user/hannah/sft/modello.npz')
def tratti(T, V):
    M = matrice(T); H = np.asarray(M @ sft['E'], np.float32); c = H @ sft['Wu']; c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-6)
    S = sp.csr_matrix((M.data, M.indices % (1 << bit), M.indptr), (len(T), 1 << bit)); S.sum_duplicates(); return np.concatenate([H, c, V.astype(np.float32)], 1), S
R, V = [], []
for l in LG: r = json.load(open(f'{D}/d/d_{l}.json')); R += r; V.append(np.load(f'{D}/d/v_{l}.npy'))
rng = np.random.default_rng(694); T = [x['t'] for x in R]; CL = sorted({x['c'] for x in R}); y = np.array([CL.index(x['c']) for x in R]); w = np.array([x['w'] for x in R], np.float32); X, S = tratti(T, np.concatenate(V))
lin = np.array([x['l'] for x in R]); mu, sd = X.mean(0), X.std(0) + 1e-3; X = (X - mu) / sd
for c in range(len(CL)): k = y == c; w[k] *= {'racconto': 3., 'sapere': 2.}.get(CL[c], 1.) * np.sqrt(k.sum()) / w[k].sum()
w *= len(R) / w.sum(); print('pronti', len(R), len(CL), 'argomenti', round(time.time() - t0), 's', flush=True)
a, b, E = torch.nn.Linear(X.shape[1], hid), torch.nn.Linear(hid, len(CL)), torch.nn.Embedding(1 << bit, len(CL)); torch.nn.init.zeros_(E.weight); XT, Y, W = torch.tensor(X), torch.tensor(y), torch.tensor(w)
def rete(XT, S, I, dr=0.):
    f = torch.nn.functional; o = b(f.dropout(torch.relu(a(f.dropout(XT[I], dr / 3, dr > 0))), dr, dr > 0)); M = S[I]
    return o + 3 * (torch.sparse_csr_tensor(torch.tensor(M.indptr, dtype=torch.int64), torch.tensor(M.indices, dtype=torch.int64), torch.tensor(M.data, dtype=torch.float32), M.shape) @ E.weight)
op = torch.optim.AdamW([dict(params=[*a.parameters(), *b.parameters()], weight_decay=2e-2), dict(params=E.parameters(), weight_decay=.3)], lr=1e-3, foreach=True); B = 1024; sch = torch.optim.lr_scheduler.OneCycleLR(op, 4e-3, total_steps=EP * (len(R) // B + 1) + 1)
for e in range(EP):
    P = rng.permutation(len(R)); L = []
    for i in range(0, len(P), B): I = P[i:i + B]; q = (torch.nn.functional.cross_entropy(rete(XT, S, I, .3), Y[I], reduction='none', label_smoothing=.05) * W[I]).mean(); op.zero_grad(); q.backward(); op.step(); sch.step(); L.append(q.item())
print('perdita', round(float(np.mean(L)), 3), round(time.time() - t0), 's', flush=True)
np.savez_compressed(OUT, classi=np.array(CL), mu=mu, sd=sd, a=a.weight.detach().numpy(), ab=a.bias.detach().numpy(), b=b.weight.detach().numpy(), bb=b.bias.detach().numpy(), s=E.weight.detach().numpy() * 3)
# ---------- sviluppo: 210 messaggi veri, etichettati a mano ----------
from decidi694 import decidi
M = json.load(open('/home/user/v694/dev_msc.json'))[:210]; ET = {}
for r in open(os.path.join(Q, '..', 'dati', 'etichette_sviluppo.txt')):
    if r[0] != '#': i, s, q = r.strip().split(';'); ET[int(i)] = (set(s.split(',')) - {'-'}, set(q.split(',')) - {'-'})
tot = {}
for l in LG:
    t = json.load(open(f'{D}/d/t_{l}.json')); x, s = tratti(t, np.load(f'{D}/d/w_{l}.npy')); x = torch.tensor((x - mu) / sd)
    with torch.no_grad(): p = torch.softmax(rete(x, s, np.arange(len(t))), 1).numpy()
    np.save(f'{D}/d/p_{l}.npy', p); k = 0; n = dict(s=[], q=[], falsaq=[], err=[])
    for i, m in enumerate(M):
        z = len(pezzi(m['t'])); d = decidi(p[k:k + z], CL, t[k:k + z]); pz = t[k:k + z]; k += z
        if i not in ET: continue
        es, eq = ET[i]
        if es and d['s']: n['s'].append(d['s'] in es)
        if eq: n['q'].append(d['q'] in eq)
        elif d['q']: n['falsaq'].append(1)
        if es and d['s'] and d['s'] not in es or eq and d['q'] not in eq or not eq and d['q']: n['err'].append((' '.join(pz)[:110], d['s'], round(float(d['ps']), 2), d['q'], round(float(d['pq']), 2)))
    tot[l] = n; print(l, 'racconti giusti %.0f%% di %d · domande giuste %.0f%% di %d · domande viste a torto %d' % (100 * np.mean(n['s']), len(n['s']), 100 * np.mean(n['q']), len(n['q']), len(n['falsaq'])))
if os.environ.get('ERRORI'): print(*tot[os.environ['ERRORI']]['err'], sep='\n')
print(round(time.time() - t0), 's')
