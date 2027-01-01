# Fase 6.5.5 — addestramento supervisionato (SFT) del modello di scelta della risposta di Joi.
# Codificatore doppio su caratteristiche con hash (parole, coppie, n-grammi di caratteri):
#   contesto c = norm(Wu·Hu + Wp·Hp)   (Hu battuta dell'utente, Hp battuta precedente di Joi)
#   risposta r = norm(Wr·Hr)
#   H = somma delle righe di E delle caratteristiche / sqrt(n)
# Perdita InfoNCE con negativi nel lotto (lotti di una sola lingua), simmetrica.
# Gradienti scritti a mano; E con Adagrad per riga (aggiornamento sparso), W con Adam.
import json, os, sys, time, argparse, hashlib, collections, math
import numpy as np
import scipy.sparse as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caratteristiche as C
from femminile import femminile

H = os.environ.get('JOI_HANNAH', '/home/user/hannah')
SFT = os.path.join(H, 'sft')
LINGUE = ['en', 'it', 'es', 'fr', 'de', 'nl', 'pt']


def carica_traduzioni(lingua):
    if lingua == 'en': return None
    p = os.path.join(SFT, f'traduzioni_{lingua}.jsonl')
    if not os.path.exists(p): return {}
    from traduci_corpus import ritocca
    t = {}
    for l in open(p):
        d = json.loads(l); t[d['en']] = ritocca(lingua, d['t'])
    return t


def coppie(lingue, parti=('train', 'val', 'test'), extra_en=False):
    """Restituisce {lingua: lista di dict(u, p, r, fonte, split, id, en_r)}"""
    conv = [json.loads(l) for l in open(os.path.join(SFT, 'conversazioni.jsonl'))]
    extra = []
    if extra_en and 'train' in parti:
        extra = [json.loads(l) for l in open(os.path.join(SFT, 'conversazioni_extra_en.jsonl'))]
    extra_tr = []   # secondo blocco tradotto (solo addestramento); usato per una lingua solo se tradotto per intero
    pe = os.path.join(SFT, 'conversazioni_extra_tradotte.jsonl')
    if 'train' in parti and os.path.exists(pe):
        extra_tr = [json.loads(l) for l in open(pe)]
    out = {}
    for L in lingue:
        tr = carica_traduzioni(L)
        lst = []
        aggiunte = extra if L == 'en' else (extra_tr if tr and all(t in tr for c in extra_tr for _, t in c['turni']) else [])
        for c in conv + aggiunte:
            if c['split'] not in parti: continue
            tt = c['turni']
            if tr is not None and not all(t in tr for _, t in tt): continue   # traduzione non ancora pronta
            # le battute di Joi nelle lingue con il genere grammaticale si volgono al femminile (femminile.py)
            T = [(r, t if tr is None else (femminile(tr[t], L) if r == 'a' else tr[t]), t) for r, t in tt]
            for i in range(1, len(T)):
                if T[i][0] == 'a' and T[i - 1][0] == 'u':
                    p = T[i - 2][1] if i >= 2 and T[i - 2][0] == 'a' else ''
                    sic = c['sicurezza'][(i - 1) // 2] if 'sicurezza' in c and (i - 1) // 2 < len(c['sicurezza']) else None
                    lst.append({'u': T[i - 1][1], 'p': p, 'r': T[i][1], 'en_r': T[i][2], 'fonte': c['fonte'],
                                'split': c['split'], 'id': c['id'], 'sic': sic})
        out[L] = lst
    return out


def fonte_breve(f):
    return 'personalita' if f.startswith('p3_') else f


class Modello:
    def __init__(self, d=192, k=128, seme=655, scala=20.0):
        g = np.random.default_rng(seme)
        self.d, self.k, self.scala = d, k, scala
        self.E = (g.standard_normal((C.D, d)) * 0.1).astype(np.float32)
        def orto():
            q, _ = np.linalg.qr(g.standard_normal((d, d)))
            return q[:, :k].astype(np.float32)
        self.Wu, self.Wp, self.Wr = orto(), orto() * 0.5, orto()
        self.G = np.zeros(C.D, dtype=np.float32)           # Adagrad per riga
        self.adam = {n: [np.zeros_like(getattr(self, n)), np.zeros_like(getattr(self, n))] for n in ('Wu', 'Wp', 'Wr')}
        self.t = 0

    def codifica_contesto(self, Xu, Xp):
        C_ = (Xu @ self.E) @ self.Wu + (Xp @ self.E) @ self.Wp
        return C_ / np.maximum(np.linalg.norm(C_, axis=1, keepdims=True), 1e-6)

    def codifica_risposta(self, Xr):
        R = (Xr @ self.E) @ self.Wr
        return R / np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-6)

    def passo(self, Xu, Xp, Xr, dup, lr_e=0.08, lr_w=1e-3):
        loss, cols, Eb, dEb, gW = self.gradiente(Xu, Xp, Xr, dup)
        # Adagrad per riga
        self.G[cols] += (dEb * dEb).mean(axis=1)
        self.E[cols] = Eb - lr_e * dEb / np.sqrt(self.G[cols] + 1e-8)[:, None]
        # Adam sulle proiezioni
        self.t += 1; b1, b2 = 0.9, 0.999
        for n, g in gW.items():
            m, v = self.adam[n]
            m *= b1; m += (1 - b1) * g; v *= b2; v += (1 - b2) * g * g
            mh = m / (1 - b1 ** self.t); vh = v / (1 - b2 ** self.t)
            setattr(self, n, (getattr(self, n) - lr_w * mh / (np.sqrt(vh) + 1e-8)).astype(np.float32))
        return loss

    def gradiente(self, Xu, Xp, Xr, dup):
        B = Xu.shape[0]
        cols = np.unique(np.concatenate([Xu.indices, Xp.indices, Xr.indices]))
        def compatta(X):
            return sp.csr_matrix((X.data, np.searchsorted(cols, X.indices), X.indptr), shape=(X.shape[0], len(cols)))
        Xu_, Xp_, Xr_ = compatta(Xu), compatta(Xp), compatta(Xr)
        Eb = self.E[cols]
        Hu, Hp, Hr = Xu_ @ Eb, Xp_ @ Eb, Xr_ @ Eb
        Cr = Hu @ self.Wu + Hp @ self.Wp; nc = np.maximum(np.linalg.norm(Cr, axis=1, keepdims=True), 1e-6); c = Cr / nc
        Rr = Hr @ self.Wr; nr = np.maximum(np.linalg.norm(Rr, axis=1, keepdims=True), 1e-6); r = Rr / nr
        S = self.scala * (c @ r.T)
        S = np.where(dup, -1e9, S)                           # risposte identiche nel lotto: non sono negativi
        def sm(A):
            A = A - A.max(axis=1, keepdims=True); e = np.exp(A); return e / e.sum(axis=1, keepdims=True)
        P1 = sm(S); P2 = sm(S.T)
        I = np.eye(B, dtype=np.float32)
        loss = -0.5 * (np.log(np.diag(P1) + 1e-12).mean() + np.log(np.diag(P2) + 1e-12).mean())
        dS = 0.5 * ((P1 - I) + (P2 - I).T) / B * self.scala
        dS = np.where(dup, 0.0, dS).astype(np.float32)
        dc = dS @ r; dr = dS.T @ c
        dCr = (dc - c * (c * dc).sum(1, keepdims=True)) / nc
        dRr = (dr - r * (r * dr).sum(1, keepdims=True)) / nr
        gW = {'Wu': Hu.T @ dCr, 'Wp': Hp.T @ dCr, 'Wr': Hr.T @ dRr}
        dHu, dHp, dHr = dCr @ self.Wu.T, dCr @ self.Wp.T, dRr @ self.Wr.T
        dEb = Xu_.T @ dHu + Xp_.T @ dHp + Xr_.T @ dHr
        return float(loss), cols, Eb, np.asarray(dEb), gW

    def salva(self, p, meta):
        np.savez(p, E=self.E, Wu=self.Wu, Wp=self.Wp, Wr=self.Wr, usate=(self.G > 0), meta=json.dumps(meta))

    @staticmethod
    def carica(p):
        z = np.load(p)
        m = Modello.__new__(Modello)
        m.E, m.Wu, m.Wp, m.Wr = z['E'], z['Wu'], z['Wp'], z['Wr']
        m.d, m.k = m.E.shape[1], m.Wu.shape[1]
        m.meta = json.loads(str(z['meta']))
        m.usate = z['usate'] if 'usate' in z else None
        return m


def matrici(lst):
    return C.matrice([x['u'] for x in lst]), C.matrice([x['p'] for x in lst]), C.matrice([x['r'] for x in lst])


# ---------- valutazione: 1 vera + 99 candidate a caso della stessa lingua e parte ----------
def candidati(lst, n=100, seme=6551):
    g = np.random.default_rng(seme)
    risposte = [x['r'] for x in lst]
    uniche = sorted(set(risposte)); pos = {t: i for i, t in enumerate(uniche)}
    out = []
    for x in lst:
        vera = pos[x['r']]
        neg = set()
        while len(neg) < n - 1:
            j = int(g.integers(len(uniche)))
            if j != vera: neg.add(j)
        out.append([vera] + sorted(neg))
    return uniche, np.array(out)


def valuta_modello(m, lst, uniche, cand, precedente='vera'):
    Xu, Xp, _ = matrici(lst)
    if precedente == 'nessuna': Xp = C.matrice([''] * len(lst))
    elif precedente == 'estranea': Xp = Xp[np.random.default_rng(77).permutation(len(lst))]
    c = m.codifica_contesto(Xu, Xp)
    R = m.codifica_risposta(C.matrice(uniche))
    s = np.einsum('nd,nkd->nk', c, R[cand])
    return rango(s)


def rango(s):
    # rango della vera (colonna 0); i pareggi contano a sfavore (onesto)
    return 1 + (s[:, 1:] >= s[:, :1]).sum(1)


STOP_CACHE = {}
def valuta_base(lst, uniche, cand, corpus):
    """Base di Joi: somma degli IDF delle parole della battuta dell'utente presenti nella candidata."""
    N = len(corpus)
    df = collections.Counter()
    for t in corpus: df.update(set(C.gettoni(t)))
    maxdf = max(3, N * 0.02)
    idf = {w: math.log(N / n) for w, n in df.items() if n <= maxdf}
    tok_u = [set(C.gettoni(x['u'])) for x in lst]
    tok_c = [set(C.gettoni(t)) for t in uniche]
    s = np.zeros(cand.shape, dtype=np.float64)
    for i, q in enumerate(tok_u):
        q = [w for w in q if w in idf]
        for j, cj in enumerate(cand[i]):
            s[i, j] = sum(idf[w] for w in q if w in tok_c[cj])
    return rango(s)


def riassunto(rk, lst):
    def m(r):
        return {'n': int(len(r)), 'R@1': float((r == 1).mean()), 'R@5': float((r <= 5).mean()), 'MRR': float((1 / r).mean())}
    out = {'tutte': m(rk)}
    per = collections.defaultdict(list)
    for r, x in zip(rk, lst): per[fonte_breve(x['fonte'])].append(r)
    for f, v in sorted(per.items()): out[f] = m(np.array(v))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lingue', default=','.join(LINGUE))
    ap.add_argument('--epoche', type=int, default=4)
    ap.add_argument('--dim', type=int, default=256)
    ap.add_argument('--k', type=int, default=192)
    ap.add_argument('--lotto', type=int, default=512)
    ap.add_argument('--lr_e', type=float, default=0.08)
    ap.add_argument('--lr_w', type=float, default=1e-3)
    ap.add_argument('--scala', type=float, default=20.0)
    ap.add_argument('--parte_valutazione', default='val')
    ap.add_argument('--max_val', type=int, default=3000)
    ap.add_argument('--extra_en', type=int, default=1)
    ap.add_argument('--p_estranea', type=float, default=0.15)
    ap.add_argument('--p_vuota', type=float, default=0.15)
    ap.add_argument('--out', default=os.path.join(SFT, 'modello.npz'))
    a = ap.parse_args()
    lingue = a.lingue.split(',')
    t0 = time.time()
    dati = coppie(lingue, parti=('train', a.parte_valutazione), extra_en=bool(a.extra_en))
    tr = {L: [x for x in v if x['split'] == 'train'] for L, v in dati.items()}
    va = {L: [x for x in v if x['split'] == a.parte_valutazione] for L, v in dati.items()}
    g = np.random.default_rng(1)
    for L in va:
        if len(va[L]) > a.max_val: va[L] = [va[L][i] for i in sorted(g.choice(len(va[L]), a.max_val, replace=False))]
    print({L: (len(tr[L]), len(va[L])) for L in lingue}, flush=True)
    M = {L: matrici(tr[L]) for L in lingue}
    # battuta precedente: in Joi spesso non c'entra con quella dell'utente (cambi di tema, risposte di altri moduli).
    # In addestramento: con probabilità a.p_estranea presa da un'altra coppia, con a.p_vuota tolta (riga vuota in fondo).
    for L in lingue:
        Xu, Xp, Xr = M[L]
        M[L] = (Xu, sp.vstack([Xp, sp.csr_matrix((1, C.D), dtype=np.float32)]).tocsr(), Xr)
    print('matrici pronte', round(time.time() - t0), 's', flush=True)
    rid = {L: np.array([int(hashlib.md5(x['r'].encode()).hexdigest()[:12], 16) for x in tr[L]]) for L in lingue}
    VC = {L: candidati(va[L]) for L in lingue}
    m = Modello(d=a.dim, k=a.k, scala=a.scala)
    storia = []; migliore = -1.0
    for ep in range(a.epoche):
        lotti = []
        for L in lingue:
            perm = g.permutation(len(tr[L]))
            lotti += [(L, perm[i:i + a.lotto]) for i in range(0, len(perm) - a.lotto + 1, a.lotto)]
        g.shuffle(lotti)
        tl = []; t1 = time.time()
        for b, (L, idx) in enumerate(lotti):
            Xu, Xp, Xr = M[L]
            rr = rid[L][idx]; dup = (rr[:, None] == rr[None, :]) & ~np.eye(len(idx), dtype=bool)
            pidx = idx.copy(); x = g.random(len(idx)); n = len(tr[L])
            est = x < a.p_estranea; pidx[est] = g.integers(n, size=int(est.sum()))
            pidx[(x >= a.p_estranea) & (x < a.p_estranea + a.p_vuota)] = n
            tl.append(m.passo(Xu[idx], Xp[pidx], Xr[idx], dup, a.lr_e, a.lr_w))
            if b % 200 == 0: print(f'  ep {ep} lotto {b}/{len(lotti)} perdita {np.mean(tl[-200:]):.3f} ({time.time()-t1:.0f}s)', flush=True)
        ris = {L: riassunto(valuta_modello(m, va[L], *VC[L]), va[L])['tutte'] for L in lingue}
        for L in lingue:   # robustezza: senza battuta precedente e con una battuta precedente estranea
            ris[L]['R@1_senza_prec'] = riassunto(valuta_modello(m, va[L], *VC[L], 'nessuna'), va[L])['tutte']['R@1']
            ris[L]['R@1_prec_estranea'] = riassunto(valuta_modello(m, va[L], *VC[L], 'estranea'), va[L])['tutte']['R@1']
        storia.append({'epoca': ep, 'perdita': float(np.mean(tl)), 'val': ris})
        media = float(np.mean([ris[L]['R@1'] for L in lingue]))
        print(f'epoca {ep}: perdita {np.mean(tl):.3f}  R@1 ' + ' '.join(f'{L}:{ris[L]["R@1"]:.3f}/{ris[L]["R@1_senza_prec"]:.3f}/{ris[L]["R@1_prec_estranea"]:.3f}' for L in lingue) + f'  media {media:.3f}  (vera/senza/estranea)', flush=True)
        if media > migliore:   # si tiene l'epoca migliore sulla validazione (media delle lingue)
            migliore = media
            meta = {'args': vars(a), 'storia': storia, 'D_BIT': C.D_BIT, 'epoca_scelta': ep}
            m.salva(a.out, meta)
    meta = json.loads(str(np.load(a.out)['meta'])); meta['storia'] = storia
    json.dump(meta, open(a.out.replace('.npz', '_storia.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
