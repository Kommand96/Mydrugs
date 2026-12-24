# Addestra la piccola rete che sceglie fra le risposte possibili e ne stima la probabilità di essere giuste (js/scelta659.js). GPL-3.0.
# Uso: python3 scelta.py <indizi.jsonl> [--tutte] [--senza a,b]   indizi: uscita di prove/unione.js. Impara sulla metà «t» (a gruppi di domande), controlla sulla metà «c». --tutte: impara su entrambe e scrive v659/pagina/scelta.json.gz
import sys, os, json, gzip, zlib, argparse
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
V = os.environ.get('JOI_V659', '/home/user/v659'); K = 10; GR = 6; SEMI = 3      # giri corti e più reti per gruppo: con 500 giri e una rete sola la fiducia era instabile (PROTOCOLLO)
NOMI = ['prob', 'stacco', 'campata', 'brano', 'quanti', 'scheda', 'schede', 'brani', 'coseno', 'libero', 'fatto', 'lung', 'diretto', 'due', 'tipo', 'entità', 'numero', 'data', 'nella domanda', 'noto', 'incerti', 'confronto', 'nominata', 'tipo forte', 'posto', 'prob piccolo', 'stacco piccolo', 'campata piccolo', 'brano piccolo', 'quanti piccolo', 'dal grande', 'fatti', 'forza fatti']
def matrice(R):
    d = len(NOMI); X = np.zeros((len(R), K, d), np.float32); Y = np.zeros((len(R), K), np.float32); M = np.zeros((len(R), K), bool)
    for i, r in enumerate(R):
        for j, g in enumerate(r['g'][:K]): X[i, j] = g['v']; Y[i, j] = g['ok']; M[i, j] = True
    return X, Y, M
class Rete(nn.Module):
    def __init__(s, d, h=16): super().__init__(); s.a = nn.Linear(d, h); s.b = nn.Linear(h, 1)
    def forward(s, x): return s.b(torch.tanh(s.a(x)))[..., 0]
def impara(X, Y, M, seme, h=16, giri=200, wd=.3, pw=None):
    torch.manual_seed(seme); m = Rete(X.shape[-1], h); op = torch.optim.AdamW(m.parameters(), lr=8e-3, weight_decay=wd); sc = torch.optim.lr_scheduler.CosineAnnealingLR(op, giri); a = Y.any(1); w = torch.ones(len(X)) if pw is None else pw
    for _ in range(giri):
        X2 = X + .1 * torch.randn_like(X); z = m(X2); l1 = (F.binary_cross_entropy_with_logits(z, Y, reduction='none') * M).sum(1); lp = F.log_softmax(z.masked_fill(~M, -1e4), 1); l2 = -torch.logsumexp(lp.masked_fill(Y == 0, -1e4), 1)
        l = (w * l1).mean() + (w[a] * l2[a]).mean() * .7; op.zero_grad(); l.backward(); op.step(); sc.step()
    m.eval(); return m
def fasce(p, y, dove=(.05, .1, .15, .2, .3, .5, 1)):
    o = np.argsort(-p); return ' '.join(f'{q}:{y[o[:max(1, int(len(o) * q))]].mean():.3f}(≥{p[o[max(1, int(len(o) * q)) - 1]]:.2f})' for q in dove)
def platt(z, y):
    a, c = 1., 0.
    for _ in range(60): p = 1 / (1 + np.exp(-(a * z + c))); w = p * (1 - p) + 1e-9; g = np.array([((p - y) * z).sum() + .01 * (a - 1), (p - y).sum()]); H = np.array([[(w * z * z).sum() + .01, (w * z).sum()], [(w * z).sum(), w.sum()]]); s = np.linalg.solve(H, g); a -= s[0]; c -= s[1]
    return a, c
def gruppi(R, n=GR): return np.array([zlib.crc32(r['id'].encode()) % n for r in R])
def addestra(R, h, wd):
    X, Y, M = matrice(R); q = X[M]; mu, sd = q.mean(0), q.std(0) + 1e-3; T = lambda x: torch.tensor(np.clip((x - mu) / sd, -6, 6)); g = gruppi(R); z = np.zeros(Y.shape); mm = []
    for k in range(GR):
        i = g != k
        for u in range(SEMI):
            m = impara(T(X[i]), torch.tensor(Y[i]), torch.tensor(M[i]), 10 * u + k, h, wd=wd); mm.append(m)
            with torch.no_grad(): z[~i] += m(T(X[~i])).numpy() / SEMI
    a, c = platt(z[M], Y[M]); return dict(mu=mu, sd=sd, reti=mm, a=a, c=c), z, Y, M
def applica(P, X): 
    with torch.no_grad(): return sum(m(torch.tensor(np.clip((X - P['mu']) / P['sd'], -6, 6))).numpy() for m in P['reti']) / len(P['reti'])
def resoconto(nome, R, z, Y, M, P):
    z = np.where(M, z, -1e9); j = z.argmax(1); r = np.arange(len(R)); y = Y[r, j] * M.any(1); p = np.where(M.any(1), 1 / (1 + np.exp(-(P['a'] * z[r, j].clip(-50, 50) + P['c']))), 0); f = np.array([x['f'] for x in R]); L = np.array([x['L'] for x in R])
    print(f'{nome}: n {len(R)}  prima del lettore {Y[:, 0].mean():.3f}  scelta {y.mean():.3f}  nel gruppo {Y.any(1).mean():.3f}'); print('   precisione dei più sicuri:', fasce(p, y))
    for x in sorted(set(f)): print('   ', x, f'lettore {Y[f == x, 0].mean():.3f} scelta {y[f == x].mean():.3f} |', fasce(p[f == x], y[f == x]))
    print('    lingue', {x: (round(float(Y[L == x, 0].mean()), 3), round(float(y[L == x].mean()), 3)) for x in sorted(set(L))}); return p, y, j
def soglia(p, y, voluta, minimo=30):
    o = np.argsort(-p); cu = np.cumsum(y[o]) / np.arange(1, len(o) + 1); k = np.flatnonzero((cu >= voluta) & (np.arange(len(cu)) >= minimo)); return float(p[o[k[-1]]]) if len(k) else 1.
if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('indizi'); A.add_argument('--tutte', action='store_true'); A.add_argument('--h', type=int, default=16); A.add_argument('--wd', type=float, default=.3); A.add_argument('--senza', default=''); A.add_argument('--soglia', type=float, default=0, help='soglia di «sicura» fissata a mano (PROTOCOLLO: .85 scelta su validazione, P1 e P2)'); a = A.parse_args(); torch.set_num_threads(1)
    R = [json.loads(l) for f in a.indizi.split(',') for l in open(f)]; via = [NOMI.index(x) for x in a.senza.split(',') if x]
    for r in R:
        for g in r['g']:
            for k in via: g['v'][k] = 0
    t = [r for r in R if r['m'] == 't']; c = [r for r in R if r['m'] == 'c']; P, z, Y, M = addestra(t, a.h, a.wd); p, y, _ = resoconto('metà t, a gruppi', t, z, Y, M, P); X, Yc, Mc = matrice(c); pc, yc, _ = resoconto('metà c, controllo', c, applica(P, X), Yc, Mc, P)
    for v in (.9, .92, .95): s = soglia(p, y, v); k = pc >= s; print(f'   soglia per {v}: {s:.3f}  t {np.mean(p >= s):.3f} delle domande; c {k.mean():.3f} con precisione {yc[k].mean() if k.any() else 0:.3f} ({int(k.sum())})')
    if a.tutte:
        P, z, Y, M = addestra(R, a.h, a.wd); p, y, _ = resoconto('tutte, a gruppi', R, z, Y, M, P); s = soglia(p, y, .92); print('soglia della sola lettura', round(s, 3), 'copre', round(float((p >= s).mean()), 3)); fp = os.path.join(V, 'fatti_p.json')
        if os.path.exists(fp):      # dove il modulo dei fatti risponde parla il più fiducioso dei due: la soglia si sceglie su ciò che Joi dirà davvero
            D = {x['id'] + x['L']: x for x in json.load(open(fp))}; k = [D.get(r['id'] + r['L']) for r in R]; v = np.array([x is not None and x['p'] >= q for x, q in zip(k, p)]); y = np.where(v, [x['ok'] if x else 0 for x in k], y); p = np.where(v, [x['p'] if x else 0 for x in k], p); print('con i fatti: giuste', round(float(y.mean()), 3), 'precisione dei più sicuri:', fasce(p, y, (.05, .08, .1, .12, .15, .2, .3, 1))); mob = np.array([x is not None and x['i'] in ('eta', 'popolazione', 'capo_stato', 'capo_governo', 'stagioni', 'episodi') for x in k]); s = soglia(p[~mob], y[~mob], .92); q = p >= s; print('senza ciò che cambia nel tempo:', fasce(p[~mob], y[~mob], (.05, .08, .1, .12, .15)), '| con la soglia scelta: tutte', round(float(y[q].mean()), 3), int(q.sum()), 'senza le mobili', round(float(y[q & ~mob].mean()), 3), int((q & ~mob).sum())); json.dump([[r['id'] + r['L'], round(float(a), 4), int(b)] for r, a, b in zip(R, p, y)], open(os.path.join(V, 'scelta_p.json'), 'w'))
        s = a.soglia or s
        print('soglia sicura', round(s, 3), 'copre', round(float((p >= s).mean()), 3)); r5 = lambda x: [round(float(v), 5) for v in x]
        ca = os.path.join(V, 'cancello.json'); sg = os.path.join(V, 'spiegazione.json'); fa = os.path.join(V, 'fatti_fiducia.json'); json.dump({'cancello': json.load(open(ca)) if os.path.exists(ca) else None, 'spiegazione': json.load(open(sg)) if os.path.exists(sg) else None, 'fatti': json.load(open(fa)) if os.path.exists(fa) else None, 'nomi': NOMI, 'mu': r5(P['mu']), 'sd': r5(P['sd']), 'a': P['a'], 'c': P['c'], 'sicura': s, 'tace': .2, 'reti': [{'w1': [r5(w) for w in m.a.weight.detach().numpy()], 'b1': r5(m.a.bias.detach().numpy()), 'w2': r5(m.b.weight.detach().numpy()[0]), 'b2': m.b.bias.item()} for m in P['reti']]}, gzip.open(os.path.join(V, 'pagina', 'scelta.json.gz'), 'wt'))
