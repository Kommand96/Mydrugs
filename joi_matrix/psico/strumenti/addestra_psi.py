# Fase 6.5.6 — addestramento del codificatore psicologico. Parte dai pesi della 6.5.5.
#   contesto c = norm(Wu·H(utente) + Wp·H(precedente di Joi) + Wh·H(storia dell'utente))    risposta r = norm(Wr·H(risposta))
# --modo A: E della 6.5.5 ferma, si addestrano solo le proiezioni (nella pagina: 0,8 MB). --modo B: si addestra anche E.
# Gradienti scritti a mano (prove/gradiente_psi.py), InfoNCE simmetrica, lotti di una lingua sola.
import sys, os, json, time, argparse, hashlib, multiprocessing as mp
import numpy as np, scipy.sparse as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dati_psi as D
from dati_psi import C, A

class ModelloPsi:
    NOMI = ('Wu', 'Wp', 'Wh', 'Wr')
    def __init__(self, base, modo='A', scala=20.0):
        m = A.Modello.carica(base)
        self.E, self.Wu, self.Wp, self.Wr = m.E, m.Wu.copy(), m.Wp.copy(), m.Wr.copy()
        self.Wh = 0.5 * m.Wu
        self.modo, self.scala, self.t = modo, scala, 0
        self.G = np.full(C.D, 1.0, np.float32)
        self.adam = {n: [np.zeros_like(self.Wu), np.zeros_like(self.Wu)] for n in self.NOMI}
    def H(self, X): return X @ self.E if sp.issparse(X) else X
    def contesto(self, Xu, Xp, Xh):
        c = self.H(Xu) @ self.Wu + self.H(Xp) @ self.Wp + self.H(Xh) @ self.Wh
        return c / np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-6)
    def risposta(self, Xr):
        r = self.H(Xr) @ self.Wr
        return r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-6)
    def gradiente(self, X, dup, W=None):
        """X = [Hu, Hp, Hh, Hr] densi. Ritorna perdita, gradienti dei W, gradienti degli H."""
        Hu, Hp, Hh, Hr = X; B = len(Hu)
        cr = Hu @ self.Wu + Hp @ self.Wp + Hh @ self.Wh; nc = np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-6); c = cr / nc
        rr = Hr @ self.Wr; nr = np.maximum(np.linalg.norm(rr, axis=1, keepdims=True), 1e-6); r = rr / nr
        S = np.where(dup, -1e9, self.scala * (c @ r.T))
        def sm(a): a = a - a.max(1, keepdims=True); e = np.exp(a); return e / e.sum(1, keepdims=True)
        P1, P2 = sm(S), sm(S.T); I = np.eye(B, dtype=S.dtype)
        perdita = -0.5 * (np.log(np.diag(P1) + 1e-12).mean() + np.log(np.diag(P2) + 1e-12).mean())
        dS = np.where(dup, 0, 0.5 * ((P1 - I) + (P2 - I).T) / B * self.scala).astype(S.dtype)
        dc, dr = dS @ r, dS.T @ c
        dcr = (dc - c * (c * dc).sum(1, keepdims=True)) / nc; drr = (dr - r * (r * dr).sum(1, keepdims=True)) / nr
        gW = {'Wu': Hu.T @ dcr, 'Wp': Hp.T @ dcr, 'Wh': Hh.T @ dcr, 'Wr': Hr.T @ drr}
        gH = (dcr @ self.Wu.T, dcr @ self.Wp.T, dcr @ self.Wh.T, drr @ self.Wr.T) if self.modo == 'B' else None
        return float(perdita), gW, gH
    def passo(self, X, dup, lr_w, lr_e, wd=1e-4):
        if self.modo == 'B':
            cols = np.unique(np.concatenate([x.indices for x in X])); Eb = self.E[cols]
            Xc = [sp.csr_matrix((x.data, np.searchsorted(cols, x.indices), x.indptr), shape=(x.shape[0], len(cols))) for x in X]
            H = [x @ Eb for x in Xc]
        else: H = X
        perdita, gW, gH = self.gradiente(H, dup)
        if gH:
            dE = sum(np.asarray(x.T @ g) for x, g in zip(Xc, gH))
            self.G[cols] += (dE * dE).mean(1) * 1e4
            self.E[cols] = Eb - lr_e * dE * 1e2 / np.sqrt(self.G[cols])[:, None]
        self.t += 1
        for n, g in gW.items():
            m, v = self.adam[n]; m *= 0.9; m += 0.1 * g; v *= 0.999; v += 0.001 * g * g
            W = getattr(self, n)
            W -= lr_w * ((m / (1 - 0.9 ** self.t)) / (np.sqrt(v / (1 - 0.999 ** self.t)) + 1e-8) + wd * W)
        return perdita
    def salva(self, p, meta):
        d = {n: getattr(self, n) for n in self.NOMI}
        if self.modo == 'B': d['E'] = self.E
        np.savez(p, meta=json.dumps(meta), **d)
    @staticmethod
    def carica(p, base):
        z = np.load(p); m = ModelloPsi(base)
        for n in ModelloPsi.NOMI: setattr(m, n, z[n])
        if 'E' in z: m.E = z['E']
        m.meta = json.loads(str(z['meta'])); return m

def matrici(l): return [C.matrice([x[k] for x in l]) for k in 'uphr']
P_BREVE = 0.4   # quota di lotti-riga in cui la battuta dell'utente è ridotta a una sola frase, senza precedente né storia

def valuta(m, l, VC):
    uniche, cand = VC; X = matrici(l)
    c = m.contesto(*X[:3]); R = m.risposta(C.matrice(uniche))
    return A.rango(np.einsum('nd,nkd->nk', c, R[cand]))

def _mat(L):
    m, modo, TR = _m; return [x if modo == 'B' else np.asarray(x @ m.E, np.float32) for x in matrici(TR[L]) + [C.matrice([x['ub'] for x in TR[L]])]]

BASE = os.path.join('/home/user/hannah', 'sft', 'modello.npz')
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--modo', default='A'); ap.add_argument('--lingue', default=','.join(D.LINGUE)); ap.add_argument('--epoche', type=int, default=12)
    ap.add_argument('--lotto', type=int, default=512); ap.add_argument('--lr_w', type=float, default=1e-3); ap.add_argument('--lr_e', type=float, default=0.02)
    ap.add_argument('--out', default=os.path.join(D.PSFT, 'modello_psi.npz')); a = ap.parse_args()
    LL = a.lingue.split(','); t0 = time.time(); g = np.random.default_rng(656)
    m = ModelloPsi(BASE, a.modo)
    TR = {L: D.coppie(L, ('train',), extra=True) for L in LL}; VA = {L: D.coppie(L, ('val',)) for L in LL}
    VC = {L: A.candidati(VA[L]) for L in LL}
    global _m; _m = (m, a.modo, TR)
    with mp.get_context('fork').Pool(4) as pool: r = dict(zip(LL, pool.map(_mat, LL, chunksize=1)))
    M = {L: r[L][:4] for L in LL}; MB = {L: r[L][4] for L in LL}
    VB = {L: [dict(x, u=x['ub'], p='', h='') for x in VA[L]] for L in LL}
    rid = {L: np.array([int(hashlib.md5(x['r'].encode()).hexdigest()[:12], 16) for x in TR[L]]) for L in LL}
    print({L: (len(TR[L]), len(VA[L])) for L in LL}, f'{time.time()-t0:.0f}s', flush=True)
    b655 = {L: A.riassunto(valuta(type('Z', (), dict(contesto=lambda s, u, p, h: m655.codifica_contesto(u, p), risposta=lambda s, r: m655.codifica_risposta(r)))(), VA[L], VC[L]), VA[L])['tutte'] for m655 in [A.Modello.carica(BASE)] for L in LL}
    print('6.5.5 com\'è:', {L: round(v['R@1'], 3) for L, v in b655.items()}, flush=True)
    storia = []; best = -1; tot = sum(len(v) // a.lotto for v in TR.values()) * a.epoche; k = 0
    for ep in range(a.epoche):
        lotti = []
        for L in LL:
            p = g.permutation(len(TR[L])); lotti += [(L, p[i:i + a.lotto]) for i in range(0, len(p) - a.lotto + 1, a.lotto)]
        g.shuffle(lotti); pl = []
        for L, idx in lotti:
            X = [x[idx] for x in M[L]]
            # precedente e storia tolti a caso: in Joi spesso mancano o vengono da un altro discorso
            for j in (1, 2):
                z = (g.random(len(idx)) >= 0.2).astype(np.float32)
                X[j] = sp.diags(z) @ X[j] if a.modo == 'B' else X[j] * z[:, None]
            if a.modo == 'B': X = [sp.csr_matrix(x) for x in X]
            br = g.random(len(idx)) < P_BREVE; U = MB[L][idx]
            if a.modo == 'B': Z = sp.diags(br.astype(np.float32)); Zn = sp.diags((~br).astype(np.float32)); X[0] = sp.csr_matrix(Zn @ X[0] + Z @ U); X[1] = sp.csr_matrix(Zn @ X[1]); X[2] = sp.csr_matrix(Zn @ X[2]); [x.eliminate_zeros() for x in X[:3]]
            else: X[0] = np.where(br[:, None], U, X[0]); X[1] = np.where(br[:, None], 0, X[1]); X[2] = np.where(br[:, None], 0, X[2])
            dup = (rid[L][idx][:, None] == rid[L][idx][None]) & ~np.eye(len(idx), dtype=bool)
            f = 0.5 * (1 + np.cos(np.pi * k / tot)); k += 1
            pl.append(m.passo(X, dup, a.lr_w * f, a.lr_e * f))
        ris = {L: A.riassunto(valuta(m, VA[L], VC[L]), VA[L]) for L in LL}
        sen = np.mean([(valuta(m, VB[L], VC[L]) == 1).mean() for L in LL]); med = np.mean([r['tutte']['R@1'] for r in ris.values()])
        storia.append({'epoca': ep, 'perdita': float(np.mean(pl)), 'val': ris, 'frase_breve': float(sen)})
        print(f'ep {ep} perdita {np.mean(pl):.3f} R@1 ' + ' '.join(f"{L}:{r['tutte']['R@1']:.3f}" for L, r in ris.items()) + f' media {med:.4f} frase breve {sen:.3f} ({time.time()-t0:.0f}s)', flush=True)
        if med + sen > best: best = med + sen; m.salva(a.out, {'args': vars(a), 'storia': storia, 'base655_val': b655})
    f = json.loads(json.dumps(storia[-1])); print({L: {k: round(v['R@1'], 3) for k, v in r.items()} for L, r in f['val'].items()})

if __name__ == '__main__': main()
