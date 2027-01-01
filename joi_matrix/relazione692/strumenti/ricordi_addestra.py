#!/usr/bin/env python3
# Joi 6.9.2 — i ricordi: (1) quale frase racconta qualcosa di sé, (2) di quale argomento, (3) quale ricordo risponde a una domanda (proiezione addestrata per contrasto). Dati: Multi-Session Chat, domande a mano. GPL-3.0.
# Uso: python3 ricordi_addestra.py <dati> uscita.npz lingue [vettori s|st] [epoche]      il test si apre solo con ricordi_prova.py
import warnings; warnings.filterwarnings('ignore')
import numpy as np, json, sys, os, re, torch, time, gzip
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti'), os.path.join(QUI, '..', 'dati')]
from caratteristiche import matrice; from frasi692 import F; from ricordi692 import PAROLE, D as DOM, RIC
ARG = list(PAROLE); m = np.load('/home/user/hannah/sft/modello.npz'); RX = [re.compile(PAROLE[a], re.I) for a in ARG]
def vett(T, cache=None, t=True):
    M = matrice(T); H = np.asarray(M @ m['E'], np.float32); c = H @ m['Wu']; c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-6); X = [H, c]
    if t:
        if cache and os.path.exists(cache) and len(np.load(cache, mmap_mode='r')) == len(T): h = np.load(cache).astype(np.float32)
        else:
            from vettori692 import frasi; h = frasi(T, voce=True)
            if cache: np.save(cache, h.astype(np.float16))
        X.append(h)
    return np.concatenate(X, 1)
def testi(D, l, s):
    M = json.load(open(D + 'dati/en_msc.json'))[s]; tr = (lambda t: t) if l == 'en' else {**json.load(open(D + f'dati/tr_{l}.json')), **(json.load(open(D + f'dati/fatti_{l}.json')) if os.path.exists(D + f'dati/fatti_{l}.json') else {})}.get; C = [(tr(a), tr(b), [i for i, r in enumerate(RX) if r.search(b)]) for a, b in M['con']]; C = [c for c in C if c[0] and c[1]]
    f = lambda b: RIC[l].format(f=(b[0].lower() if l != 'de' and not b.startswith('I ') else b[0]) + b[1:].rstrip(' .!'))
    return [c[0] for c in C], [f(c[1]) for c in C], [c[2] for c in C], [t for t in map(tr, M['senza']) if t]
if __name__ == '__main__':
    D, OUT, LG = sys.argv[1].rstrip('/') + '/', sys.argv[2], sys.argv[3].split(','); T = 't' in (sys.argv[4] if len(sys.argv) > 4 else 'st'); EP = int(sys.argv[5]) if len(sys.argv) > 5 else 12; torch.manual_seed(692); torch.set_num_threads(4); rng = np.random.default_rng(692); t0 = time.time(); Z = {}
    for s in ('train', 'valid'):
        A, Q, G, N, DX, DY, LA, LN = [], [], [], [], [], [], [], []
        for l in LG:
            a, q, g, n = testi(D, l, s); k = f'{D}ric_{s}_{l}_'
            if s == 'train': J = [i for i in range(len(a)) if (i + LG.index(l)) % 7 < 4]; a, q, g = ([v[i] for i in J] for v in (a, q, g)); n = n[LG.index(l) * 300:][:1100]      # quattro settimi delle coppie per lingua, a rotazione: ogni coppia si vede in quattro lingue
            A.append(vett(a, k + 'a.npy', T)); Q.append(vett(q, k + 'q.npy', T)); G += g; LA += [l] * len(a)
            n = n[:len(a)] + [x for c, v in F.items() if c != 'ricordo' for x in v[l].split('|')][:: 1 if s == 'train' else 9] + [json.loads(x)['text'] for x in list(gzip.open(f'/home/user/v691/massive/{"train" if s == "train" else "validation"}_{l}.json.gz', 'rt'))[:500 if s == 'train' else 200]]; N.append(vett(n, k + 'n.npy', T)); LN += [l] * len(n)
            for i, x in enumerate(ARG):
                for j, z in enumerate(DOM[l][x].split('|')):
                    if (j == 2) == (s == 'valid'): DX.append(z); DY.append((l, i))        # una domanda a mano per argomento resta fuori
        Z[s] = dict(A=np.concatenate(A), Q=np.concatenate(Q), G=G, N=np.concatenate(N), D=vett(DX, f'{D}ric_{s}_dom_{"".join(LG)}.npy', T), DY=DY, LA=np.array(LA), LN=np.array(LN))
    tr = Z['train']; mu, sd = tr['A'].mean(0), tr['A'].std(0) + 1e-3; n = lambda X: torch.tensor((X - mu) / sd); Y = lambda G: torch.tensor(np.array([[float(i in g) for i in range(len(ARG))] for g in G], np.float32)); d = tr['A'].shape[1]
    print('pronti', {k: v['A'].shape for k, v in Z.items()}, round(time.time() - t0), 's', flush=True); A, Q, N, DM = n(tr['A']), n(tr['Q']), n(tr['N']), n(tr['D']); YA = Y(tr['G']); dy = np.array([i for _, i in tr['DY']]); per = {i: np.where(YA[:, i].numpy() > 0)[0] for i in range(len(ARG))}
    Pa, Pq, De, Ar = torch.nn.Linear(d, 64), torch.nn.Linear(d, 64), torch.nn.Linear(d, 1), torch.nn.Linear(d, len(ARG)); ps = [p for x in (Pa, Pq, De, Ar) for p in x.parameters()]; op = torch.optim.AdamW(ps, lr=1e-3, weight_decay=.05); FN = torch.nn.functional; dr = lambda x: FN.dropout(x, .2); st = EP * (len(A) // 512); sch = torch.optim.lr_scheduler.OneCycleLR(op, 3e-3, total_steps=st + 1)
    for e in range(EP):
        P = rng.permutation(len(A))
        for i in range(0, len(P) - 511, 512):
            I = P[i:i + 512]; a, q = FN.normalize(Pa(dr(A[I])), dim=1), FN.normalize(Pq(dr(Q[I])), dim=1); S = q @ a.T * 14; y = torch.arange(len(I)); L = FN.cross_entropy(S, y) + .5 * FN.cross_entropy(S.T, y)
            k = rng.integers(len(DM), size=96); j = np.array([rng.choice(per[dy[x]]) for x in k]); ad = FN.normalize(Pa(dr(A[j])), dim=1); qd = FN.normalize(Pq(dr(DM[k])), dim=1); buo = YA[j][:, dy[k]].T; Sd = qd @ ad.T * 14; L = L - .5 * (torch.logsumexp(Sd.masked_fill(buo < .5, -1e9), 1) - torch.logsumexp(Sd, 1)).mean()
            z = rng.integers(len(N), size=512); L = L + FN.binary_cross_entropy_with_logits(De(dr(torch.cat([A[I], N[z]])))[:, 0], torch.cat([torch.ones(len(I)), torch.zeros(512)])) + 2 * FN.binary_cross_entropy_with_logits(Ar(dr(torch.cat([A[I], DM[k]]))), torch.cat([YA[I], FN.one_hot(torch.tensor(dy[k]), len(ARG)).float()]), pos_weight=torch.full((len(ARG),), 4.))
            op.zero_grad(); L.backward(); op.step(); sch.step()
    v = Z['valid']; g = lambda x: x.detach().numpy()
    with torch.no_grad(): a, q, dq = (FN.normalize(P_(n(X)), dim=1).numpy() for P_, X in ((Pa, v['A']), (Pq, v['Q']), (Pq, v['D']))); de, dn = torch.sigmoid(De(n(v['A']))).numpy()[:, 0], torch.sigmoid(De(n(v['N']))).numpy()[:, 0]; ar = Ar(n(v['A'])).numpy(); aq = Ar(n(v['D'])).numpy()
    for l in LG:
        k = np.where(v['LA'] == l)[0]; ok = np.mean([(lambda c: (q[i] @ a[c].T).argmax() == 0)(np.r_[i, rng.choice(k[k != i], 7, replace=False)]) for i in k for _ in range(3)]); dd = [x for x, (y, _) in enumerate(v['DY']) if y == l]; h = []
        for x in dd:
            i = v['DY'][x][1]; si = [z for z in k if i in v['G'][z]]; no = [z for z in k if i not in v['G'][z]]
            for _ in range(20 if si else 0): c = np.r_[rng.choice(si), rng.choice(no, 7, replace=False)]; h.append((dq[x] @ a[c].T).argmax() == 0)
        print(f'{l}: ricordo giusto fra 8 {100 * ok:.1f}% · domande per argomento {100 * np.mean(h):.1f}% · argomento della domanda {100 * np.mean([aq[x].argmax() == v["DY"][x][1] for x in dd]):.0f}% · frasi su di sé viste a .5 {100 * (de[k] > .5).mean():.0f}%, a torto {100 * (dn[v["LN"] == l] > .5).mean():.0f}%, a .8 {100 * (de[k] > .8).mean():.0f}% / {100 * (dn[v["LN"] == l] > .8).mean():.0f}%')
    np.savez_compressed(OUT, mu=mu, sd=sd, pa=g(Pa.weight), pab=g(Pa.bias), pq=g(Pq.weight), pqb=g(Pq.bias), de=g(De.weight), deb=g(De.bias), ar=g(Ar.weight), arb=g(Ar.bias)); print(round(time.time() - t0), 's')
