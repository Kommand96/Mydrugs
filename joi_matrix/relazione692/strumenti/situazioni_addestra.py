#!/usr/bin/env python3
# Joi 6.9.2 — il riconoscitore delle situazioni: 384 numeri del trovatore -> h -> classi, più una correzione sparsa sulle parole (stesse impronte del codificatore 6.5.5). Una rete sola per sette lingue. GPL-3.0.
# Uso: python3 situazioni_addestra.py <dati> uscita.npz lingue [nascosti] [bit] [epoche] [tutto]      legge sit_<l>.json e sit_<l>.npy; «tutto»: anche le frasi a mano di sviluppo, per la versione finale
import warnings; warnings.filterwarnings("ignore")
import numpy as np, json, sys, os, torch, time, scipy.sparse as sp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', 'sft', 'strumenti'), os.path.join(QUI, '..', 'dati')]; from caratteristiche import matrice; from frasi692 import CLASSI
A = sys.argv; D = A[1].rstrip('/') + '/'; LG = A[3].split(','); hid = int(A[4]) if len(A) > 4 else 128; bit = int(A[5]) if len(A) > 5 else 13; EP = int(A[6]) if len(A) > 6 else 8; TUTTO = len(A) > 7; torch.manual_seed(692); torch.set_num_threads(int(os.environ.get('FILI', 3))); t0 = time.time()
NF = [n + l for l in LG for n in ('sit_', 'sit2_') if os.path.exists(D + n + l + '.npy')]; R = [r for n in NF for r in json.load(open(D + n + '.json'))]; X = np.concatenate([np.load(D + n + '.npy') for n in NF]).astype(np.float32); assert len(R) == len(X); y = np.array([CLASSI.index(r['c']) for r in R]); s, f, l = (np.array([r[k] for r in R]) for k in 'sfl'); w = np.array([r['w'] for r in R], np.float32)
M = matrice([r['t'] for r in R]); USA = os.environ.get('VETTORI', 'st')      # s: codificatore 6.5.5 (H 256 + contesto 192), t: trovatore 6.5.9 (384)
if 's' in USA: m = np.load('/home/user/hannah/sft/modello.npz'); H = np.asarray(M @ m['E'], np.float32); c = H @ m['Wu']; c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-6); X = np.concatenate([H, c] + ([X] if 't' in USA else []), 1)
if bit: S = sp.csr_matrix((M.data, M.indices % (1 << bit), M.indptr), (len(R), 1 << bit)); S.sum_duplicates()
tr = (s == 'train') | (TUTTO & ((f == 'mano') | (f == 'intima'))); mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-3; X = (X - mu) / sd; print('pronti', len(R), round(time.time() - t0), 's', flush=True)
for c in np.unique(y[tr]): k = tr & (y == c); w[k] *= 1 / w[k].sum()                                   # le classi pesano uguale; «altro» quanto dieci, con le sue fonti in parti uguali
for g in np.unique(f[tr & (y == 0)]): k = tr & (y == 0) & (f == g); w[k] *= (3. if g == 'mano' else 1.) / w[k].sum()
k = tr & (y == 0); w[k] *= float(os.environ.get('ALTRO', 10)) / w[k].sum(); idx = np.where(tr)[0]; w *= len(idx) / w[idx].sum(); Y, W, XT = torch.tensor(y), torch.tensor(w), torch.tensor(X); K = len(CLASSI)
a = torch.nn.Linear(X.shape[1], hid); b = torch.nn.Linear(hid, K); E = torch.nn.Embedding(1 << max(bit, 1), K); torch.nn.init.zeros_(E.weight); dr = torch.nn.Dropout(.3); allena = [True]
def rete(I):
    x = XT[I]; o = b(torch.nn.functional.dropout(torch.relu(a(torch.nn.functional.dropout(x, .1, allena[0]))), .3, allena[0]))
    if bit: Q = S[I]; T = torch.sparse_csr_tensor(torch.tensor(Q.indptr, dtype=torch.int64), torch.tensor(Q.indices, dtype=torch.int64), torch.tensor(Q.data, dtype=torch.float32), Q.shape); o = o + 3 * (T @ E.weight)
    return o
op = torch.optim.AdamW([dict(params=[*a.parameters(), *b.parameters()], weight_decay=1e-2), dict(params=E.parameters(), weight_decay=.3)], lr=1e-3, foreach=True); B = 1024; tot = EP * (len(idx) // B + 1); sch = torch.optim.lr_scheduler.OneCycleLR(op, 4e-3, total_steps=tot + 1); rng = np.random.default_rng(692)
for e in range(EP):
    P = rng.permutation(idx); L = []
    for i in range(0, len(P), B): I = P[i:i + B]; q = (torch.nn.functional.cross_entropy(rete(I), Y[I], reduction='none', label_smoothing=.03) * W[I]).mean(); op.zero_grad(); q.backward(); op.step(); sch.step(); L.append(q.item())
print('perdita finale', round(np.mean(L), 3), round(time.time() - t0), 's', flush=True); allena[0] = False; dv = np.where(s == 'dev')[0]
with torch.no_grad(): p = torch.cat([torch.softmax(rete(dv[i:i + 8192]), 1) for i in range(0, len(dv), 8192)]).numpy()
np.savez_compressed(A[2], mu=mu, sd=sd, a=a.weight.detach().numpy(), ab=a.bias.detach().numpy(), b=b.weight.detach().numpy(), bb=b.bias.detach().numpy(), s=E.weight.detach().numpy() * 3 if bit else np.zeros(0))
yd, fd, ld = y[dv], f[dv], l[dv]; rel = 1 - p[:, 0]; pc = p[:, 1:].argmax(1) + 1; mm = (fd == 'mano') & (yd > 0); pr = lambda v: round(100 * float(np.mean(v)), 1) if len(v) else None
for so in (.5, .6, .7, .8): d = np.where(rel >= so, pc, 0); print(f'soglia {so}: a mano giuste {pr(d[mm] == yd[mm])} (viste {pr(d[mm] != 0)}) · rua {pr(d[fd == "rua_pos"] == CLASSI.index("identita"))} · rua_neg prese per identità {pr(d[fd == "rua_neg"] == CLASSI.index("identita"))} · a torto', {str(k): pr(d[(fd == k) & (yd == 0)] != 0) for k in np.unique(fd[yd == 0])})
ii = fd == 'intima'; [print(f'messaggi veri tenuti fuori, soglia {so}: giusti {pr(np.where((rel >= so) & (p[np.arange(len(pc)), pc] >= .4), pc, 0)[ii & (yd > 0)] == yd[ii & (yd > 0)])}% di {int((ii & (yd > 0)).sum())} · «altro» presi a torto {pr(((rel >= so) & (p[np.arange(len(pc)), pc] >= .4))[ii & (yd == 0)])}% di {int((ii & (yd == 0)).sum())}') for so in (.5, .6, .7, .8)]
d = np.where(rel >= .6, pc, 0); print('per lingua', {str(k): pr(d[mm & (ld == k)] == yd[mm & (ld == k)]) for k in np.unique(ld)}); print('per classe', {CLASSI[c]: round(100 * (d[mm & (yd == c)] == c).mean()) for c in np.unique(yd[mm])})
er = [(CLASSI[yd[i]], CLASSI[d[i]], R[dv[i]]['t']) for i in np.where((d != yd) & (fd == 'mano'))[0]]; rng.shuffle(er); print('\n'.join('   ' + ' -> '.join(x[:2]) + ': ' + x[2] for x in er[:int(os.environ.get('ERRORI', 20))])); print(round(time.time() - t0), 's')
if os.environ.get('TORTO'):
    for k in os.environ['TORTO'].split(','):
        j = [i for i in np.where((fd == k) & ((yd == 0) != (rel < .6)))[0]]; rng.shuffle(j); print('==', k, len(j)); print('\n'.join(f'   {CLASSI[pc[i]]} {rel[i]:.2f}: {R[dv[i]]["t"][:150]}' for i in j[:16]))
