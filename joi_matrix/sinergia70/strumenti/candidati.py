#!/usr/bin/env python3
# Joi 7.0 — esempi per il grafo di sinergia: per ogni battuta vera, la risposta umana e quelle che Joi pescherebbe da sola dalla sua banca (S⁻ ~ P_Joi). GPL-3.0.
# Uso: python3 candidati.py lingua uscita.json [quanti_train] [quanti_val]
import gzip, json, os, struct, sys, numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', '..', 'sft', 'strumenti'))
import addestra as A, caratteristiche as C
S = '/home/user/hannah/sft/'; L, USC = sys.argv[1:3]; NT, NV = int(sys.argv[3]) if len(sys.argv) > 3 else 5000, int(sys.argv[4]) if len(sys.argv) > 4 else 1500
DUR, LONT, CASO = 6, 2, 2      # le prime della banca, due più lontane (posti 20-200), due a caso
g = np.random.default_rng(700 + A.LINGUE.index(L)); P = A.coppie([L])[L]
def prendi(sp, n):
    X = [x for x in P if x['split'] == sp and x['fonte'] != 'prosocial' and 1 <= len(x['u'].split()) <= 40 and 1 <= len(x['r'].split()) <= 40]; return [X[i] for i in g.permutation(len(X))[:n]]
X = prendi('train', NT) + prendi('val', NV)
for x in X: x['p'] = x['p'] if g.random() < .5 else ''      # metà senza la battuta prima, come all'inizio di una conversazione
z = json.loads(gzip.open(S + f'esportato/banca_{L}.json.gz').read()); T, FO, F = z['testi'], np.array(z['fonti']), z['F']
v = gzip.open(S + f'esportato/vettori_{L}.bin.gz').read(); N, k = struct.unpack('<II', v[:8]); assert N == len(T)
R = np.frombuffer(v, np.int8, N * k, 8 + 4 * N).reshape(N, k) * np.frombuffer(v, np.float32, N, 8)[:, None]; R = R.astype(np.float32)
meta = A.Modello.carica(S + 'modello.npz'); Xu, Xp, Xr = A.matrici(X); c = meta.codifica_contesto(Xu, Xp); r = meta.codifica_risposta(Xr); vero = (c * r).sum(1)
via = np.array(F)[FO] == 'prosocial'; NT_ = [C.normalizza(t).strip() for t in T]; out = []
for a in range(0, len(X), 500):
    s = c[a:a + 500] @ R.T; s[:, via] = -9; o = np.argpartition(-s, 210, 1)[:, :210]
    for i in range(len(s)):
        x = X[a + i]; e = {C.normalizza(x['r']).strip(), C.normalizza(x['u']).strip()}; q = o[i][np.argsort(-s[i, o[i]])]; q = [j for j in q if NT_[j] not in e]
        h = [int(j) for j in q[:DUR]] + [int(j) for j in g.choice(q[20:], LONT, replace=False)] + [int(j) for j in g.choice(np.flatnonzero(~via), CASO)]
        out.append(dict(L=L, sp=x['split'], f=A.fonte_breve(x['fonte']), u=x['u'], p=x['p'], c=[x['r']] + [T[j] for j in h], cos=[round(float(vero[a + i]), 4)] + [round(float(s[i, j]), 4) for j in h]))
json.dump(out, open(USC, 'w'), ensure_ascii=False); print(L, len(out), 'la vera è prima fra le candidate:', {sp: round(float(np.mean([o['cos'][0] >= max(o['cos'][1:]) for o in out if o['sp'] == sp])), 3) for sp in ('train', 'val')}, flush=True)
