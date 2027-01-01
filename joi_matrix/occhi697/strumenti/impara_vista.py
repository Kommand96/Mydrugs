#!/usr/bin/env python3
# Joi 6.9.7 — la rete che riconosce le cose da ciò che la retina manda alla corteccia (3462 numeri → 16 nomi). GPL-3.0
# uso: python3 -I impara_vista.py <uscita.bin> <campioni.bin> …     ogni campione: classe + 3462 float32; l'ultimo 15 % delle stanze fa da prova (stanze mai viste)
import sys, numpy as np, torch, torch.nn as nn
NI, H1, H2, NC = 3462, 96, 48, 16
NOMI = 'palla cubo tazza libro lampada pianta tavolo sedia finestra porta quadro bottiglia mela orologio tappeto altro'.split()
torch.set_num_threads(2); torch.manual_seed(1)
D = np.concatenate([np.fromfile(f, '<f4')[: None].reshape(-1)[: (len(np.fromfile(f, '<f4')) // (NI + 1)) * (NI + 1)].reshape(-1, NI + 1) for f in sys.argv[2:]])
y, X = D[:, 0].astype(int), D[:, 1:]; ok = np.isfinite(X).all(1); y, X = y[ok], X[ok]; n = len(y); k = int(n * .85); print(n, 'campioni; per classe', dict(zip(NOMI, np.bincount(y, minlength=NC))))
mu, sd = X[:k].mean(0), X[:k].std(0); sg = 1 / np.maximum(sd, .05 * np.median(sd) + 1e-4)
Z = torch.tensor((X - mu) * sg, dtype=torch.float32).clamp(-6, 6); Y = torch.tensor(y)
w = 1 / np.sqrt(np.bincount(y[:k], minlength=NC) + 5.); w = torch.tensor(w / w.mean(), dtype=torch.float32)
R = nn.Sequential(nn.Linear(NI, H1), nn.ReLU(), nn.Dropout(.3), nn.Linear(H1, H2), nn.ReLU(), nn.Dropout(.1), nn.Linear(H2, NC)); G = 40
o = torch.optim.AdamW(R.parameters(), 1e-3, weight_decay=.05); P = torch.optim.lr_scheduler.OneCycleLR(o, 3e-3, total_steps=G * (k // 128 + 1)); L = nn.CrossEntropyLoss(w, label_smoothing=.05); best = None
for g in range(G):
    R.train(); p = torch.randperm(k)
    for i in range(0, k, 128):
        j = p[i:i + 128]; x = Z[j] * (1 + .1 * torch.randn(len(j), 1)) + .15 * torch.randn(len(j), NI); o.zero_grad(); L(R(x), Y[j]).backward(); o.step(); P.step()
    if g % 8 == 7: R.eval(); q = R(Z[k:]).argmax(1); print(g, 'prova', round((q == Y[k:]).float().mean().item(), 3), 'allenamento', round((R(Z[:k]).argmax(1) == Y[:k]).float().mean().item(), 3), flush=True)
R.eval(); q = R(Z[k:]).argmax(1).numpy(); t = y[k:]
for c in range(NC):
    s = t == c
    if s.any(): m = np.bincount(q[s], minlength=NC); print(f'{NOMI[c]:10s} {s.sum():5d}  giuste {m[c] / s.sum():.2f}  confusa con', NOMI[int(np.argmax(m - m[c] * (np.arange(NC) == c)))])
F = np.concatenate([a.astype('<f4').ravel() for a in (mu, sg, R[0].weight.detach().numpy().T, R[0].bias.detach().numpy(), R[3].weight.detach().numpy().T, R[3].bias.detach().numpy(), R[6].weight.detach().numpy().T, R[6].bias.detach().numpy())]); F.tofile(sys.argv[1]); print('scritto', sys.argv[1], len(F))
