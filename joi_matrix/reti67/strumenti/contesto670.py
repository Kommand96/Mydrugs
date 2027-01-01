# Joi 6.7: la piccola rete di contesto accanto alla rete a impulsi. GRU a 128 neuroni che legge i livelli della frase fin qui (e quante parole ha ognuno) e prevede il livello successivo.
# Addestrata sulle 87.452 frasi della rete a impulsi (6.5.2); avvio e peso si scelgono sullo SVILUPPO; il test era già stato usato per misurarne il tetto: qui è un controllo, non una prova cieca. GPL-3.0.
# Uso: python3 contesto670.py cartella_uscita
import sys, json, re, time, base64, os, numpy as np; Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(Q, 'lcn652'))
import valuta as v
src = open(os.path.join(Q, 'joi65/prove/reti_66/tetto_lcn.py')).read(); exec(src.split("for K in(1,2,3,4,6)")[0].replace('set_num_threads(4)', 'set_num_threads(2)')); exec(src[src.index('def dati(R)'):src.index('for h,pp in')]); OUT = sys.argv[1]
def allena(seme):
    torch.manual_seed(seme); m = G(128); op = torch.optim.AdamW(m.parameters(), 4e-3); sc = torch.optim.lr_scheduler.OneCycleLR(op, 6e-3, total_steps=3 * len(Xt) // 256 + 3); o = torch.argsort(lung + torch.rand(len(lung)))
    for ep in range(3):
        F = list(o.split(256))
        for j in torch.randperm(len(F)).tolist(): ix = F[j]; l = int(lung[ix].max()); lo = nn.functional.cross_entropy(m(Xt[ix, :l]).reshape(-1, 11), Yt[ix, :l].reshape(-1), ignore_index=-1); op.zero_grad(); lo.backward(); op.step(); sc.step()
    m.eval(); R = {}
    with torch.no_grad():
        for s in V: X, Y = V[s]; z = m(X).log_softmax(-1); k = Y >= 0; k[:, 0] = False; R[s] = z[k].numpy()
    return m, R
R = json.load(open('/home/user/joi65/lcn/car_pagina.json')); rd = {s: v.prepara(R[s], R['counts'], 1, R.get('eps', .05)) for s in ('dev', 'test')}; th = v.adatta(rd['dev'])
def insieme(P, rows, w, imp=1):
    L = A = 0
    for i, (b, cand, base, f, has, ci) in enumerate(rows): z = (1 - w) * (base + imp * np.where(has, th[b] * f + np.array([th[v.NL + v.slot(b, c)] for c in cand]), 0)) + w * P[i][cand]; z = z - z.max(); L += z[ci] - np.log(np.exp(z).sum()); A += z.argmax() == ci
    return round(L / len(rows), 4), round(A / len(rows), 4)
M = [allena(s) for s in (1, 2, 3)]; d = [insieme(r['dev'], rd['dev'], 1)[0] for _, r in M]; k = int(np.argmax(d)); m, r = M[k]; print('avvii, sviluppo:', d, 'scelto', k + 1)
g = {w: insieme(r['dev'], rd['dev'], w) for w in (0, .3, .5, .6, .7, .8, .85, .9, .95, 1)}; w = max(g, key=lambda x: g[x][0]); print('peso della rete di contesto, sviluppo:', g, '→', w); print('test (controllo): prima', insieme(r['test'], rd['test'], 0), 'adesso', insieme(r['test'], rd['test'], w), 'solo contesto', insieme(r['test'], rd['test'], 1))
S = m.state_dict(); P = [S[n].numpy().astype('<f4').ravel() for n in ('a.weight', 'b.weight', 'g.weight_ih_l0', 'g.weight_hh_l0', 'g.bias_ih_l0', 'g.bias_hh_l0', 'o.weight', 'o.bias')]; b = np.concatenate(P); open(f'{OUT}/contesto670.b64', 'w').write(base64.b64encode(b.tobytes()).decode()); print(len(b), 'pesi', len(b) * 16 // 3, 'caratteri')
X, _ = V['dev']; z = m(X[:40]).log_softmax(-1).detach().numpy(); json.dump(dict(X=X[:40].tolist(), z=z.astype(float).round(6).tolist(), peso=w), open(f'{OUT}/riferimento.json', 'w'))
