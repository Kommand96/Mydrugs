# Fase 6.5.7 — SFT del codificatore delle conoscenze: domanda -> articolo (o risposta umana), sette lingue insieme.
#   domanda  q = norm(H(domanda)·Wq + C(domanda)·Wk)
#   articolo a = norm(H(titolo)·Wt + H(apertura)·Wl + C(titolo)·Wkt + C(apertura)·Wkl)
#   H = caratteristiche delle parole (come nella 6.5.5), C = concetti di ConceptNet (perni inglesi e ambito) nella stessa tabella E
# --concetti 0 toglie C e le domande coi sinonimi: è l'ablazione. Gradienti scritti a mano (prove/gradiente_sapere.py), InfoNCE simmetrica.
import os, sys, json, time, argparse, random, gzip, multiprocessing as mp
import numpy as np, scipy.sparse as sp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI); sys.path.insert(0, os.path.join(QUI, '..', '..', 'sft', 'strumenti'))
import dati_sapere as S
from caratteristiche import caratteristiche, D
V, LINGUE = S.V, S.LINGUE
NQ, NA = ('Wq', 'Wk'), ('Wt', 'Wl', 'Wkt', 'Wkl'); NOMI = NQ + NA
def csr(FF):
    n = np.array([len(f) for f in FF]); ptr = np.concatenate([[0], np.cumsum(n)]); ind = np.fromiter((x for f in FF for x in f), np.int32, ptr[-1])
    return sp.csr_matrix((np.repeat(1 / np.sqrt(np.maximum(n, 1)), n).astype(np.float32), ind, ptr), shape=(len(FF), D))
norm = lambda x: np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6)
class Modello:
    def __init__(s, base=None, scala=20.0, d=192, k=192, seme=657):
        g = np.random.default_rng(seme); s.scala, s.t = scala, 0
        if base: z = np.load(base); s.E = z['E'].astype(np.float32).copy(); Wq, Wa = z['Wu'], z['Wr']
        else: s.E = g.normal(0, 0.05, (D, d)).astype(np.float32); Wq = Wa = (np.eye(d, k) + g.normal(0, .02, (d, k))).astype(np.float32)
        s.W = {'Wq': Wq.copy(), 'Wk': Wq.copy(), 'Wt': Wq.copy(), 'Wl': 0.5 * Wq, 'Wkt': Wq.copy(), 'Wkl': 0.5 * Wq}      # partenza: le due torri uguali
        s.W = {n: w.astype(np.float32) for n, w in s.W.items()}
        s.G = np.full(len(s.E), 1.0, np.float32); s.adam = {n: [np.zeros_like(w), np.zeros_like(w)] for n, w in s.W.items()}
    def torre(s, X, nomi, H=None): r = sum((x @ s.E if H is None else x) @ s.W[n] for x, n in zip(X, nomi) if x is not None); return r / norm(r)
    def q(s, X): return s.torre(X, NQ)
    def a(s, X): return s.torre(X, NA)
    def gradiente(s, H, dup):
        W = s.W; nn = [n for n in NOMI]; B = len(H[0])
        qr = sum(h @ W[n] for h, n in zip(H[:2], NQ) if h is not None); nq = norm(qr); q = qr / nq
        ar = sum(h @ W[n] for h, n in zip(H[2:], NA) if h is not None); na = norm(ar); a = ar / na
        P = np.where(dup, -1e9, s.scala * (q @ a.T))
        def sm(x): x = x - x.max(1, keepdims=True); e = np.exp(x); return e / e.sum(1, keepdims=True)
        P1, P2 = sm(P), sm(P.T); I = np.eye(B, dtype=P.dtype); L = -.5 * (np.log(np.diag(P1) + 1e-12).mean() + np.log(np.diag(P2) + 1e-12).mean())
        dS = np.where(dup, 0, .5 * ((P1 - I) + (P2 - I).T) / B * s.scala).astype(P.dtype); dq, da = dS @ a, dS.T @ q
        dq = (dq - q * (q * dq).sum(1, keepdims=True)) / nq; da = (da - a * (a * da).sum(1, keepdims=True)) / na
        gW, gH = {}, []
        for i, n in enumerate(nn):
            d_ = dq if i < 2 else da
            if H[i] is None: gH.append(None); continue
            gW[n] = H[i].T @ d_; gH.append(d_ @ W[n].T)
        return float(L), gW, gH
    def passo(s, X, dup, lr_w, lr_e, wd=1e-4):
        cols = np.unique(np.concatenate([x.indices for x in X if x is not None])); Eb = s.E[cols]
        Xc = [None if x is None else sp.csr_matrix((x.data, np.searchsorted(cols, x.indices), x.indptr), shape=(x.shape[0], len(cols))) for x in X]
        L, gW, gH = s.gradiente([None if x is None else x @ Eb for x in Xc], dup)
        dE = sum(np.asarray(x.T @ g) for x, g in zip(Xc, gH) if x is not None); s.G[cols] += (dE * dE).mean(1) * 1e4; s.E[cols] = Eb - lr_e * dE * 1e2 / np.sqrt(s.G[cols])[:, None]
        s.t += 1
        for n, g in gW.items():
            m, v = s.adam[n]; m *= .9; m += .1 * g; v *= .999; v += .001 * g * g
            s.W[n] -= lr_w * ((m / (1 - .9 ** s.t)) / (np.sqrt(v / (1 - .999 ** s.t)) + 1e-8) + wd * s.W[n])
        return L
    def salva(s, p, meta): np.savez(p, E=s.E, meta=json.dumps(meta), scala=s.scala, **s.W)
    @staticmethod
    def carica(p):
        z = np.load(p); m = Modello.__new__(Modello); m.E = z['E']; m.W = {n: z[n] for n in NOMI}; m.scala = float(z['scala']); m.meta = json.loads(str(z['meta'])); return m
def prepara(arg):
    """una lingua: banca, domande di addestramento, validazione e prova, matrici rade. Salvato su disco e riletto dalle varianti."""
    L, nd = arg; g = random.Random(657 + LINGUE.index(L)); T = S.tavola(L); vuo = S.vuote_domanda(L); B = S.banca(L); parti = [S.parte(T, b['t']) for b in B]
    tit = {S.chiave(S.Q.PAR.sub('', b['t'])) for b in B}; tr, va, te = [], [], []          # (domanda, indice articolo, tipo)
    for i, (b, p) in enumerate(zip(B, parti)):
        # un sinonimo che è anche il titolo di un altro articolo non è una domanda valida per questo; nel titolo tra parentesi l'ambiguità è inevitabile
        sin = [x for x in S.sinonimi(T, b['t']) if x not in tit]; form = S.Q.forme(L, b['t'], b['f'][0][1])
        if p == 'train':
            for q, t in S.domande_articolo(b, L, T, g, nd): tr.append((S.rovina(q, g), i, t))
            for x in g.sample(sin, min(3, len(sin))): tr.append((S.rovina(S.Q.chiedi(g.choice(S.Q.DEF[L]), x, S.Q.DI[L][''] + x, x), g), i, 'sin'))
            c = S.frase_corpo(b, g)
            if c: tr.append((c, i, 'corpo'))
        else:
            z = va if p == 'val' else te; q, t = S.domande_articolo(b, L, T, g, 1)[0]; z.append((S.rovina(q, g), i, t))
            if sin: x = g.choice(sin); z.append((S.Q.chiedi(g.choice(S.Q.DEF[L]), x, S.Q.DI[L][''] + x, x), i, 'sin'))
            c = S.frase_corpo(b, g) if g.random() < .3 else None
            if c: z.append((c, i, 'corpo'))
    if L == 'en': R = [dict(d) for d in json.load(gzip.open(os.path.join(V, 'scambi_en.json.gz'), 'rt'))]
    else: R = [json.loads(l) for l in open(os.path.join(V, f'scambi_{L}.jsonl'))]
    H = lambda tt: csr([caratteristiche(t) for t in tt]); C = lambda tt: csr([S.car_concetti(t, T, vuo) for t in tt])
    A = [S.testo_articolo(b) for b in B]
    M = {'Aa': [H([S.Q.PAR.sub('', t) + ' ' + t for t, _ in A]), H([x for _, x in A]), C([S.Q.PAR.sub('', t) for t, _ in A]), C([x for _, x in A])],
         'Ar': [H([d['r'] for d in R]), C([d['r'] for d in R])], 'Qr': [H([d['q'] for d in R]), C([d['q'] for d in R])]}
    for n, z in (('tr', tr), ('va', va), ('te', te)): M['Q' + n] = [H([x[0] for x in z]), C([x[0] for x in z])]
    import pickle; pickle.dump({'M': M, 'tr': tr, 'va': va, 'te': te, 'pr': [d['p'] for d in R], 'dom': [b['d'] for b in B], 'tit': [b['t'] for b in B]}, open(os.path.join(V, f'pronti_{L}.pkl'), 'wb'), 4)
    print(L, 'banca', len(B), 'train', len(tr), 'val', len(va), 'test', len(te), 'sinonimi', sum(x[2] == 'sin' for x in tr), sum(x[2] == 'sin' for x in va), sum(x[2] == 'sin' for x in te), 'scambi', len(R), flush=True)
def recupero(m, P, chi, con):
    """rango dell'articolo giusto fra tutti quelli della banca"""
    M = P['M']; A = m.a(M['Aa'] if con else M['Aa'][:2]); Q = m.q(M['Q' + chi] if con else M['Q' + chi][:1]); giusto = np.array([x[1] for x in P[chi]]); r = np.empty(len(Q), int)
    for i in range(0, len(Q), 1024): s = Q[i:i + 1024] @ A.T; v = s[np.arange(len(s)), giusto[i:i + 1024]]; r[i:i + 1024] = 1 + (s > v[:, None]).sum(1)
    return r
def scambi100(m, P, parte, con, seme=1):
    idx = np.array([i for i, p in enumerate(P['pr']) if p == parte]); M = P['M']; q = m.q([x[idx] for x in M['Qr'][:2 if con else 1]]); a = m.a([None, M['Ar'][0][idx], None, M['Ar'][1][idx] if con else None]); g = np.random.default_rng(seme); r = []
    for i in range(len(idx)): c = g.choice(np.delete(np.arange(len(idx)), i), 99, replace=False); r.append((a[c] @ q[i] > a[i] @ q[i]).sum() == 0)
    return float(np.mean(r))
def valida(m, P, con):
    r = recupero(m, P, 'va', con); t = np.array([x[2] for x in P['va']]); s = t == 'sin'; return {'titolo': float((r[~s & (t != 'corpo')] == 1).mean()), 'corpo': float((r[t == 'corpo'] == 1).mean()), 'sinonimo': float((r[s] == 1).mean()), 'sin@5': float((r[s] <= 5).mean()), 'umane': scambi100(m, P, 'val', con)}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--prepara', type=int, default=0); ap.add_argument('--concetti', type=int, default=1); ap.add_argument('--epoche', type=int, default=4); ap.add_argument('--lotto', type=int, default=512)
    ap.add_argument('--lr_w', type=float, default=1e-3); ap.add_argument('--lr_e', type=float, default=.02); ap.add_argument('--out', default='modello_sapere.npz'); ap.add_argument('--lingue', default=','.join(LINGUE)); ap.add_argument('--passi', type=int, default=0); a = ap.parse_args(); LL = a.lingue.split(',')
    if a.prepara:
        with mp.get_context('fork').Pool(3) as p: p.map(prepara, [(L, a.prepara) for L in LL], chunksize=1)
        return
    import pickle; P = {L: pickle.load(open(os.path.join(V, f'pronti_{L}.pkl'), 'rb')) for L in LL}; con = bool(a.concetti); g = np.random.default_rng(657); m = Modello('/home/user/hannah/sft/modello.npz'); t0 = time.time(); best = -1; st = []
    TI = {L: np.array([i for i, x in enumerate(P[L]['tr']) if con or x[2] != 'sin']) for L in LL}; TA = {L: np.array([x[1] for x in P[L]['tr']]) for L in LL}; TD = {L: np.unique(P[L]['dom'], return_inverse=True)[1] for L in LL}
    RI = {L: np.array([i for i, p in enumerate(P[L]['pr']) if p == 'train']) for L in LL}; tot = sum(len(TI[L]) // a.lotto + len(RI[L]) // a.lotto for L in LL) * a.epoche; k = 0
    print('con concetti' if con else 'senza concetti', 'passi', tot, 'prima', {L: valida(m, P[L], con) for L in LL[:1]}, flush=True)
    for ep in range(a.epoche):
        lotti = []
        for L in LL:
            p = g.permutation(TI[L]); n = len(p) // 2; q = p[n:]; q = q[np.argsort(TD[L][TA[L][q]] + g.random(len(q)) * .999)]      # metà dei lotti dello stesso ambito: negativi difficili
            lotti += [(L, 'w', z[i:i + a.lotto]) for z in (p[:n], q) for i in range(0, len(z) - a.lotto + 1, a.lotto)]
            p = g.permutation(RI[L]); lotti += [(L, 'r', p[i:i + a.lotto]) for i in range(0, len(p) - a.lotto + 1, a.lotto)]
        g.shuffle(lotti); pl = []
        for L, t, idx in lotti:
            M = P[L]['M']
            if t == 'w': ar = TA[L][idx]; X = [x[idx] for x in M['Qtr']] + [x[ar] for x in M['Aa']]; dup = (ar[:, None] == ar[None]) & ~np.eye(len(ar), dtype=bool)
            else: X = [x[idx] for x in M['Qr']] + [None, M['Ar'][0][idx], None, M['Ar'][1][idx]]; dup = np.zeros((len(idx),) * 2, bool)
            if not con: X[1] = X[4] = X[5] = None
            f = .5 * (1 + np.cos(np.pi * k / tot)); k += 1; pl.append(m.passo(X, dup, a.lr_w * f, a.lr_e * f))
            if a.passi and k >= a.passi: print('perdita', np.mean(pl[-20:]), 's/passo', (time.time() - t0) / k); return
        v = {L: valida(m, P[L], con) for L in LL}; me = {c: float(np.mean([v[L][c] for L in LL])) for c in v[LL[0]]}; st.append({'epoca': ep, 'perdita': float(np.mean(pl)), 'val': v, 'media': me})
        print(f'ep {ep} perdita {np.mean(pl):.3f} ' + ' '.join(f'{c} {x:.3f}' for c, x in me.items()) + f' ({time.time()-t0:.0f}s)', flush=True)
        if me['titolo'] + me['sinonimo'] + me['corpo'] + me['umane'] > best: best = me['titolo'] + me['sinonimo'] + me['corpo'] + me['umane']; m.salva(os.path.join(V, a.out), {'args': vars(a), 'storia': st})
if __name__ == '__main__': main()
