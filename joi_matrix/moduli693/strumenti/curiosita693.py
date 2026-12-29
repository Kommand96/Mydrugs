#!/usr/bin/env python3
# Joi 6.9.3, curiosita': classi latenti (EM con dati mancanti) sulle caratteristiche delle persone, e l'energia delle domande (Rothe, Lake, Gureckis 2017) adattata alle domande che le persone vere si fanno.
# Uso: curiosita693.py <persone.json> <uscita.json> [K]    GPL-3.0.
import json, sys, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from persone693 import ATT, C as CR, SI
P = json.load(open(sys.argv[1])); K = int(sys.argv[3]) if len(sys.argv) > 3 else 12; g = np.random.default_rng(693)
A = list(ATT); V = {a: (['si', 'no'] if a in SI or a in ('giardino',) else list(ATT[a])) for a in A}; off = np.cumsum([0] + [len(V[a]) for a in A]); tot = off[-1]; col = {(a, v): off[i] + j for i, a in enumerate(A) for j, v in enumerate(V[a])}
def matr(L, k='s'):
    X = np.zeros((len(L), tot), np.float32)
    for i, p in enumerate(L):
        for a, v in p[k].items():
            if (a, v) in col: X[i, col[a, v]] = 1
    return X
def norma(T):      # probabilita' dei valori dentro ogni caratteristica
    for i in range(len(A)): T[:, off[i]:off[i + 1]] /= T[:, off[i]:off[i + 1]].sum(1, keepdims=True)
    return T
X = matr(P['train']); base = norma(X.sum(0, keepdims=True) + 1.)[0]
def em(K, giri=150):
    T = norma(np.repeat(base[None], K, 0) * np.exp(g.normal(0, .5, (K, tot)))); w = np.full(K, 1 / K)
    for _ in range(giri): L = X @ np.log(T).T + np.log(w); R = np.exp(L - L.max(1, keepdims=True)); R /= R.sum(1, keepdims=True); w = (R.sum(0) + 1) / (len(X) + K); T = norma(R.T @ X + 25 * base)
    return w, T
# i «no» si dicono poco da soli: le risposte a domande dirette danno la frequenza vera; si spostano i logaritmi finche' le frequenze del modello coincidono
r = norma(matr(P['train'], 'r').sum(0, keepdims=True) + 6 * base)[0]
def tara(w, T):
    T = T.copy()
    for _ in range(60): T = norma(T * (r / np.maximum(w @ T, 1e-6)) ** .7)
    return T
def post(X, w, T): L = X @ np.log(T).T + np.log(w); R = np.exp(L - L.max(1, keepdims=True)); return R / R.sum(1, keepdims=True)
def prev(X, w, T): return post(X, w, T) @ T
H = lambda p: -(p * np.log2(np.maximum(p, 1e-9)))
def entr(Q): return np.stack([H(Q[:, off[i]:off[i + 1]]).sum(1) for i in range(len(A))], 1)
if __name__ == '__main__':
    te = P['valid'] + P['test']; Xt = matr(te); Rt = matr(te, 'r')
    for k in ([K] if len(sys.argv) > 3 else [1, 4, 8, 12, 20]):
        w, T = em(k); Tt = tara(w, T); n = 0; s = b = 0      # togli una caratteristica alla volta e predicila
        for i in range(len(A)): m = Xt[:, off[i]:off[i + 1]].sum(1) > 0; Z = Xt[m].copy(); y = Z[:, off[i]:off[i + 1]].copy(); Z[:, off[i]:off[i + 1]] = 0; q = prev(Z, w, T)[:, off[i]:off[i + 1]]; s -= np.log2((q * y).sum(1)).sum(); b -= np.log2((base[off[i]:off[i + 1]] * y).sum(1)).sum(); n += m.sum()
        print(f'K={k}: bit per caratteristica nascosta {s / n:.3f} (senza sapere niente della persona {b / n:.3f}), su {n}')
    # quante cose si capiscono con 5 domande: per informazione attesa, a caso, nell'ordine fisso delle piu' chieste
    N = Xt.shape[0]; noti = np.stack([Xt[:, off[i]:off[i + 1]].sum(1) > 0 for i in range(len(A))], 1); S = np.where(noti.sum(1) >= 8)[0]; freq = np.argsort([-sum(q['a'] == a for p in P['train'] for q in p['q']) for a in A]); print('persone con almeno 8 caratteristiche note:', len(S))
    def perdita(Z, Y, chiesti): q = prev(Z, w, Tt); return np.array([np.mean([0 if i in chiesti[j] else -np.log2(max(1e-6, (q[j, off[i]:off[i + 1]] * Y[j, off[i]:off[i + 1]]).sum())) for i in range(len(A)) if noti[S[j], i]]) for j in range(len(S))]), np.array([np.mean([-np.log2(max(1e-6, (q[j, off[i]:off[i + 1]] * Y[j, off[i]:off[i + 1]]).sum())) for i in range(len(A)) if noti[S[j], i] and i not in chiesti[j]] or [0]) for j in range(len(S))])
    for modo in ('eig', 'caso', 'fisso'):
        Z = np.zeros((len(S), tot), np.float32); Y = Xt[S]; ch = [[] for _ in S]; a0, _ = perdita(Z, Y, ch)
        for t in range(5):
            E = entr(prev(Z, w, Tt))
            for j, p in enumerate(S):
                c = [i for i in range(len(A)) if noti[p, i] and i not in ch[j]]; i = max(c, key=lambda i: E[j, i]) if modo == 'eig' else g.choice(c) if modo == 'caso' else next(i for i in freq if i in c); ch[j].append(i); Z[j, off[i]:off[i + 1]] = Y[j, off[i]:off[i + 1]]
        a, b2 = perdita(Z, Y, ch); print(f'  {modo:5s}: incertezza media per caratteristica {a0.mean():.3f} -> {a.mean():.3f} bit (solo le non chieste {b2.mean():.3f}); intervallo ±{1.96 * a.std() / len(a) ** .5:.3f}')
    # domande vere: quale domanda fa una persona, dato cio' che l'altra ha gia' detto
    Q = [(a, None) for a in A] + [('animali', 'cane'), ('animali', 'gatto'), ('lavoro', 'studia'), ('musica', 'country'), ('musica', 'rock'), ('cibo', 'pizza'), ('cibo', 'verdure')]; ia = {a: i for i, a in enumerate(A)}
    def tratti(q):
        Z = np.zeros((1, tot), np.float32)
        for a, v in q['noto'].items():
            if (a, v) in col: Z[0, col[a, v]] = 1
        p = prev(Z, w, Tt); E = entr(p)[0]; F = []
        for a, v in Q:
            nota = a in q['noto']; e = 0 if nota else E[ia[a]] if v is None else H(np.array([p[0, col[a, v]], 1 - p[0, col[a, v]]])).sum(); ril = any(r_.search(q['c']) for k_, r_ in CR[a].items() if k_ != '-'); F.append([e, float(nota), float(v is not None), float(ril), float(ril and nota)])
        return np.array(F)
    def insieme(L): return [(tratti(q), Q.index((q['a'], q['v'])) if (q['a'], q['v']) in Q else Q.index((q['a'], None))) for p in L for q in p['q']]
    tr = insieme(P['train']); va = insieme(te); FT = np.stack([f for f, _ in tr]); yt = np.array([y for _, y in tr]); FV = np.stack([f for f, _ in va]); yv = np.array([y for _, y in va]); print('domande vere:', len(yt), 'per adattare,', len(yv), 'tenute da parte')
    def adatta(cols):
        th = np.zeros(len(cols)); F = FT[:, :, cols]
        for _ in range(400): s = F @ th; p = np.exp(s - s.max(1, keepdims=True)); p /= p.sum(1, keepdims=True); th += .5 * (F[np.arange(len(yt)), yt] - (p[:, :, None] * F).sum(1)).mean(0)      # tratti osservati meno attesi (l'equazione dell'articolo)
        s = FV[:, :, cols] @ th; p = np.exp(s - s.max(1, keepdims=True)); p /= p.sum(1, keepdims=True); return th, np.log2(p[np.arange(len(yv)), yv]), (p > p[np.arange(len(yv)), yv][:, None]).sum(1)
    nomi = ['informazione attesa', 'gia\' nota', 'chiusa (complessita\')', 'pertinente', 'pertinente e nota']; res = {}
    for n_, c in (('caso', []), ('senza informazione attesa', [1, 2, 3, 4]), ('completa', [0, 1, 2, 3, 4])):
        if not c: print(f'  {n_:28s} {-np.log2(len(Q)):.3f} bit per domanda'); continue
        th, l, ra = adatta(c); res[n_] = l; print(f'  {n_:28s} {l.mean():.3f} bit per domanda; la domanda vera fra le prime 5: {(ra < 5).mean():.2f}; θ', dict(zip([nomi[i] for i in c], th.round(2))))
    d = res['completa'] - res['senza informazione attesa']; print(f'  guadagno con l\'informazione attesa: {d.mean():.3f} ± {1.96 * d.std() / len(d) ** .5:.3f} bit per domanda')
    json.dump(dict(att=A, val=V, w=w.round(5).tolist(), T=Tt.round(4).tolist(), theta=th.round(3).tolist()), open(sys.argv[2], 'w'))
