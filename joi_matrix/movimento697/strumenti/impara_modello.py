#!/usr/bin/env python3
# Joi 6.9.7 — il modello interno del PMC: due piccole reti (pose, camminate), quattro copie ciascuna, che prevedono come andrà un movimento.
# Uso: python3 impara_modello.py <file delle esperienze…> --uscita previsione697.bin [--prova 0.15]     Semi ≥ 9000: mai usati qui.
import sys, numpy as np, torch, torch.nn as nn, struct, argparse
NU = 13; NH = 128; USC = ['caduta', 'durata', 'scarto', 'errore', 'W'] + ['W_' + r for r in 'caviglie ginocchia anche tronco spalle gomiti mani'.split()] + ['fatica']
def leggi(ff, da=0, a=9000):
    R = []
    for f in ff:
        for r in open(f):
            if '|' not in r or r.count('|') != 1: continue
            x, y = r.split('|'); x = [float(v) for v in x.split()]; y = [float(v) for v in y.split()]
            if len(x) != 44 or len(y) != 16 or not (da <= x[0] < a): continue
            R.append(x + y)
    return np.array(R)
def ingressi(R):      # le stesse grandezze di joi_previsione.cpp
    q, m, T, n, L, g, td, tp, fa = R[:, 3:17], R[:, 17:31], R[:, 31:32], R[:, 32:33], R[:, 33:34], R[:, 34:35], R[:, 35:36], R[:, 36:37], R[:, 37:44]
    d = m - q; Ti = 1 / np.maximum(T, .3)
    return np.hstack([q, d, np.abs(d) * Ti, m[:, [2, 3]] * q[:, [2, 3]], T, Ti, fa]), np.hstack([n, L, g, np.abs(g), td, tp, L / (td + tp), n * L, n * (td + tp), fa])
def bersagli(R):
    y = R[:, 44:]; return np.column_stack([y[:, 0], np.log(y[:, 1] + .1), np.log(y[:, 2] + .002), np.log(y[:, 3] + .3), np.log(np.maximum(y[:, 4], 20))] + [np.log(np.maximum(y[:, 5 + i], .2) + 1) for i in range(7)] + [y[:, 12]])
class Rete(nn.Module):
    def __init__(s, n, h=NH): super().__init__(); s.a, s.b, s.c = nn.Linear(n, h), nn.Linear(h, h), nn.Linear(h, NU)
    def forward(s, x): return s.c(torch.tanh(s.b(torch.tanh(s.a(x)))))
def addestra(X, Y, seme, passi=2500, prova=None):
    torch.manual_seed(seme); g = np.random.default_rng(seme); r = Rete(X.shape[1]); o = torch.optim.AdamW(r.parameters(), 3e-3, weight_decay=1.0); s = torch.optim.lr_scheduler.OneCycleLR(o, 6e-3, passi); X, Y = torch.tensor(X, dtype=torch.float32), torch.tensor(Y, dtype=torch.float32); w = torch.tensor(np.bincount(g.integers(0, len(X), len(X)), minlength=len(X)), dtype=torch.float32)      # ogni copia vede un ricampionamento diverso
    for k in range(passi):
        i = torch.randint(0, len(X), (256,)); z = r(X[i] + .1 * torch.randn_like(X[i])); vivo = (1 - Y[i, :1]); W = w[i][:, None]
        l = (W * nn.functional.binary_cross_entropy_with_logits(z[:, :1], Y[i, :1], reduction='none')).mean() * 2 + (W * vivo * nn.functional.smooth_l1_loss(z[:, 1:], Y[i, 1:], reduction='none')).mean() * 4
        o.zero_grad(); l.backward(); o.step(); s.step()
    return r
def auc(p, y): y = y > .5; a, b = p[y], p[~y]; return float('nan') if not len(a) or not len(b) else ((a[:, None] > b[None]).mean() + .5 * (a[:, None] == b[None]).mean())
def r2(p, y): return 1 - ((p - y) ** 2).sum() / ((y - y.mean()) ** 2).sum()
def misura(nome, Z, Yv, R):      # nelle unità vere
    v = Yv[:, 0] < .5; print(f'  {nome}: {len(Yv)} movimenti, {int((~v).sum())} cadute, area sotto la curva {auc(Z[:, 0], Yv[:, 0]):.2f}'); inv = [None, lambda x: np.exp(x) - .1, lambda x: np.exp(x) - .002, lambda x: np.exp(x) - .3, np.exp] + [lambda x: np.exp(x) - 1] * 7 + [lambda x: x]
    print('   R²: ' + '  '.join(f'{USC[i]} {r2(inv[i](Z[v, i]), inv[i](Yv[v, i])):.2f}' for i in range(1, NU)))
def applica(reti, X, mx, sx, my, sy):
    with torch.no_grad(): Z = np.stack([r(torch.tensor((X - mx) / sx, dtype=torch.float32)).numpy() for r in reti])
    Z[:, :, 1:] = Z[:, :, 1:] * sy[1:] + my[1:]; return Z
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('file', nargs='+'); a.add_argument('--uscita'); a.add_argument('--prova', type=float, default=0); a.add_argument('--verifica', nargs='*'); a.add_argument('--copie', type=int, default=4); A = a.parse_args(); torch.set_num_threads(1)
    R = leggi(A.file); print(len(R), 'movimenti, semi', int(R[:, 0].min()), '…', int(R[:, 0].max())); P = R[R[:, 0] % 20 < 20 * A.prova] if A.prova else None; B = R[R[:, 0] % 20 >= 20 * A.prova]; V = leggi(A.verifica, 9000, 10 ** 9) if A.verifica else None
    b = struct.pack('<4i', 697, A.copie, NH, NU); W = []
    for tipo in (0, 1):
        r = B[B[:, 2] == tipo]; X, Y = ingressi(r)[tipo], bersagli(r); mx, sx, vivo = X.mean(0), X.std(0) + 1e-3, Y[:, 0] < .5; sx[X.std(0) < 1e-3] = 1; my, sy = Y[vivo].mean(0), Y[vivo].std(0) + 1e-3; Yn = (Y - my) / sy; Yn[:, 0] = Y[:, 0]; reti = [addestra((X - mx) / sx, Yn, 10 * tipo + k) for k in range(A.copie)]
        for nome, D in (('prova (stessi semi di sviluppo)', P), ('VERIFICA', V)):
            if D is None: continue
            d = D[D[:, 2] == tipo]; misura(('pose' if tipo == 0 else 'camminate') + ' · ' + nome, applica(reti, ingressi(d)[tipo], mx, sx, my, sy).mean(0), bersagli(d), d)
        W.append(np.array([X.shape[1]], 'f4')); W += [mx.astype('f4'), sx.astype('f4'), my.astype('f4'), sy.astype('f4')]
        for q in reti:
            for l in (q.a, q.b, q.c): W += [l.weight.detach().numpy().astype('f4').ravel(), l.bias.detach().numpy().astype('f4')]
    if A.uscita: open(A.uscita, 'wb').write(b + np.concatenate(W).tobytes()); print('scritto', A.uscita)
