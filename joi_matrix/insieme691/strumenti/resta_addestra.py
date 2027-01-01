# Joi 6.9.1 — la lettura «questa frase resta nell'ascolto?»: addestrata su «train», soglia su «val». Una regressione logistica e una rete piccola a confronto; prova togliendo una fonte alla volta. GPL-3.0.
# Uso: python3 resta_addestra.py cartella_scene [uscita.bin]
import numpy as np, json, sys, torch
U = sys.argv[1]; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; torch.set_num_threads(4); torch.manual_seed(691)
def carica(s):
    C = json.load(open(f'{U}/{s}_it.f32.json')); n = len(C['colonne']); return C['colonne'], C['tipi'], np.concatenate([np.fromfile(f'{U}/{s}_{l}.f32', np.float32).reshape(-1, n + 384) for l in LG])
c, TI, A = carica('train'); _, _, B = carica('val'); k = {x: i for i, x in enumerate(c)}; NC = len(c)
base = [k[x] for x in c[:k['secondi']]]; F = {'poche': lambda Z: Z[:, base], 'con la frase': lambda Z: np.c_[Z[:, base], Z[:, NC:NC + 192]], 'frase e contesto': lambda Z: np.c_[Z[:, base], Z[:, NC:]]}
def pesi(Z):      # ogni tipo pesa uguale dentro la sua classe, le due classi uguale; gli sfoghi che aprono da soli non servono
    w = np.zeros(len(Z)); y = Z[:, k['y']]; v = Z[:, k['P']] == 0
    for t in range(len(TI)): m = (Z[:, k['tipo']] == t) & v; w[m] = 1 / max(1, m.sum()) * (2 if TI[t] == 'seguito' else 1)
    for a in (0, 1): w[y == a] /= w[y == a].sum()
    return w / 2
def allena(f, Z, w, h, passi=1500, l2=3e-3):
    X = f(Z); m, s = X.mean(0), X.std(0) + 1e-3; X = torch.tensor((X - m) / s, dtype=torch.float32); y = torch.tensor(Z[:, k['y']], dtype=torch.float32); w = torch.tensor(w * len(w), dtype=torch.float32); n = X.shape[1]
    R = torch.nn.Linear(n, 1) if not h else torch.nn.Sequential(torch.nn.Linear(n, h), torch.nn.Tanh(), torch.nn.Dropout(.3), torch.nn.Linear(h, 1)); o = torch.optim.AdamW(R.parameters(), 3e-3, weight_decay=l2 * 30); g = torch.Generator().manual_seed(1)
    p = torch.optim.lr_scheduler.CosineAnnealingLR(o, passi)
    for _ in range(passi): i = torch.randint(0, len(X), (1024,), generator=g); L = (torch.nn.functional.binary_cross_entropy_with_logits(R(X[i])[:, 0], y[i], reduction='none') * w[i]).mean(); o.zero_grad(); L.backward(); o.step(); p.step()
    R.eval(); return m, s, R
def dai(M, f, Z): m, s, R = M; return R(torch.tensor((f(Z) - m) / s, dtype=torch.float32)).detach().numpy()[:, 0]
def tab(d, Z, nome):
    r = f'{nome:34s}'
    for t in range(len(TI)): m = Z[:, k['tipo']] == t; r += f' {100 * d[m].mean():5.1f}'
    print(r, '| k=1 seguito %.1f' % (100 * d[(Z[:, k['tipo']] == 0) & (Z[:, k['k']] == 1)].mean()), flush=True)
if __name__ == '__main__':
    print(' ' * 34, ' '.join(t[:5].rjust(5) for t in TI)); tab(B[:, k['r68']], B, '6.8'); tab(B[:, k['r69']], B, '6.9'); ap = B[:, k['r68']] * 0 + (B[:, k['P']] == 1); no = B[:, k['y']] == 0; bers = [B[no & (B[:, k['tipo']] == t)][:, k['r69']].mean() for t in range(3, 8)]; print('a torto, media dei tipi: 6.9 %.3f' % np.mean(bers))
    apre = B[:, k['P']] == 1
    # P di apertura per lingua: la colonna P è già «P >= soglia»
    for n, f in F.items():
        for h in (0, 24):
            M = allena(f, A, pesi(A), h); z = dai(M, f, B)
            def torto(q): d = (z > q) | apre; return np.mean([d[no & (B[:, k['tipo']] == t)].mean() for t in range(3, 8)])
            for bers, et in ((.10, '10%'), (.075, '7.5%'), (.05, '5%')): q = min(np.linspace(-4, 6, 401), key=lambda q: abs(torto(q) - bers)); tab(((z > q) | apre).astype(float), B, f'{n}, {h or "logistica"}, a torto {et}')
