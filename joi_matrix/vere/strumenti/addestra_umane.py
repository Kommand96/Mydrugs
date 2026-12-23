# Fase 6.5.8 — il codificatore della 6.5.7 riaddestrato anche su domande di persone: Aya e OASST2 (domanda -> risposta umana, Apache 2.0), MKQA e Mintaka (domanda -> articolo, umane_dati.py),
# insieme alle coppie della 6.5.7 perché non le dimentichi. Regola scritta prima (PROTOCOLLO.md): sostituisce il vecchio solo se in validazione le domande umane migliorano e titolo e sinonimo non perdono più di 1 punto.
# Uso: python3 addestra_umane.py prepara | allena [--epoche 2 --lr_w 3e-4 --lr_e .01 --quota .5 --rip 3 --out nome.npz] | confronta <modello> [val|test]
import os, sys, json, time, argparse, pickle, math, collections, multiprocessing as mp
import numpy as np, scipy.sparse as sp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', '..', 'sapere', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import addestra_sapere as A, dati_sapere as S
from caratteristiche import caratteristiche, gettoni
V = os.environ.get('JOI_VERE', '/home/user/vere'); LG = S.LINGUE; BASE = os.path.join(S.V, 'modello_con.npz')
def coppie(L):
    p = os.path.join(V, f'persone_{L}.jsonl' if L != 'en' else 'persone0_en.jsonl'); return [json.loads(l) for l in open(p)]
def prepara(L):
    T = S.tavola(L); vuo = S.vuote_domanda(L); H = lambda tt: A.csr([caratteristiche(t) for t in tt]); C = lambda tt: A.csr([S.car_concetti(t, T, vuo) for t in tt])
    R = coppie(L); U = pickle.load(open(os.path.join(V, 'umane.pkl'), 'rb'))[L]; q, r, u = [d['q'] for d in R], [d['r'] for d in R], [x[0] for x in U]
    pickle.dump({'q': [H(q), C(q)], 'r': [H(r), C(r)], 'u': [H(u), C(u)], 'p': np.array([d['p'] for d in R]), 'art': np.array([x[1] for x in U]), 'pu': np.array([x[2] for x in U]), 'nat': np.array([d['o'] == L for d in R]), 'gq': [gettoni(x) for x in q], 'gr': [gettoni(x) for x in r]}, open(os.path.join(V, f'umane_{L}.pkl'), 'wb'), 4); print(L, len(R), len(U), flush=True)
def bm(P, idx, seme=1):
    """matrice BM25 domande x risposte sugli stessi cento candidati di «uno su cento»"""
    Q, D = [P['gq'][i] for i in idx], [P['gr'][i] for i in idx]; df = collections.Counter(w for d in D for w in set(d)); n = len(D); m = np.mean([len(d) for d in D]); voc = {w: i for i, w in enumerate(df)}
    r, c, x = [], [], []
    for j, d in enumerate(D):
        for w, t in collections.Counter(d).items(): r.append(j); c.append(voc[w]); x.append(t * 2.2 / (t + 1.2 * (.25 + .75 * len(d) / m)))
    M = sp.csr_matrix((x, (r, c)), shape=(n, len(voc))); r, c, x = [], [], []
    for i, q in enumerate(Q):
        for w, t in collections.Counter(q).items():
            if w in voc: r.append(i); c.append(voc[w]); x.append(t * math.log(1 + (n - df[w] + .5) / (df[w] + .5)))
    return np.asarray((sp.csr_matrix((x, (r, c)), shape=(n, len(voc))) @ M.T).todense())
def cento(S_, seme=1):
    n = len(S_); k = min(99, n - 1); g = np.random.default_rng(seme); return np.array([(S_[i, g.choice(np.delete(np.arange(n), i), k, replace=False)] >= S_[i, i]).sum() == 0 for i in range(n)])
def persone(m, U, parte, w=0):
    idx = np.where(U['p'] == parte)[0]; q = m.q([x[idx] for x in U['q']]); a = m.a([None, U['r'][0][idx], None, U['r'][1][idx]]); s = q @ a.T
    if w: b = bm(U, idx); s = s + w * b / (b.max(1, keepdims=True) + 6)
    return float(cento(s).mean())
def articoli(m, P, U, parte):
    idx = np.where(U['pu'] == parte)[0]; q = m.q([x[idx] for x in U['u']]); a = m.a(P['M']['Aa']); s = q @ a.T; v = s[np.arange(len(idx)), U['art'][idx]]; r = 1 + (s > v[:, None]).sum(1); return float((r == 1).mean()), float((r <= 5).mean())
def valida(m, P, U, parte='val'):
    v = A.valida(m, P, True); v['persone'] = persone(m, U, parte); v['articoli'], v['art@5'] = articoli(m, P, U, parte); return v
def carica(): return {L: pickle.load(open(os.path.join(S.V, f'pronti_{L}.pkl'), 'rb')) for L in LG}, {L: pickle.load(open(os.path.join(V, f'umane_{L}.pkl'), 'rb')) for L in LG}
def media(v): return {c: round(float(np.mean([v[L][c] for L in LG])), 4) for c in v['it']}
def allena(a):
    P, U = carica(); m = A.Modello(); z = A.Modello.carica(BASE); m.E = z.E.astype(np.float32).copy(); m.W = {n: w.astype(np.float32).copy() for n, w in z.W.items()}; m.scala = z.scala; m.G = np.full(len(m.E), 1., np.float32); m.adam = {n: [np.zeros_like(w), np.zeros_like(w)] for n, w in m.W.items()}; g = np.random.default_rng(658); st = [('prima', media({L: valida(m, P[L], U[L]) for L in LG}))]; print(st[0], flush=True); t0 = time.time(); B = 512
    TA = {L: np.array([x[1] for x in P[L]['tr']]) for L in LG}; RI = {L: np.where(np.array(P[L]['pr']) == 'train')[0] for L in LG}; HI = {L: np.where(U[L]['p'] == 'train')[0] for L in LG}; UI = {L: np.where(U[L]['pu'] == 'train')[0] for L in LG}
    def lotti():
        o = []
        for L in LG:
            p = g.permutation(len(TA[L])); p = p[:int(len(p) * a.quota)]; o += [(L, 'w', p[i:i + B]) for i in range(0, len(p) - B + 1, B)]
            p = g.permutation(RI[L]); o += [(L, 'r', p[i:i + B]) for i in range(0, len(p) - B + 1, B)]
            for _ in range(a.rip):
                p = g.permutation(HI[L]); o += [(L, 'h', x) for x in np.array_split(p, max(1, len(p) // B))]; p = g.permutation(UI[L]); o += [(L, 'u', x) for x in np.array_split(p, max(1, len(p) // B))]
        g.shuffle(o); return o
    ep = [lotti() for _ in range(a.epoche)]; tot = sum(map(len, ep)); k = 0
    for e, LO in enumerate(ep):
        pl = collections.defaultdict(list)
        for L, t, idx in LO:
            M, u = P[L]['M'], U[L]; dup = np.zeros((len(idx),) * 2, bool)
            if t in 'wu': ar = TA[L][idx] if t == 'w' else u['art'][idx]; X = [x[idx] for x in (M['Qtr'] if t == 'w' else u['u'])] + [x[ar] for x in M['Aa']]; dup = (ar[:, None] == ar[None]) & ~np.eye(len(ar), dtype=bool)
            else: q, r = (M['Qr'], M['Ar']) if t == 'r' else (u['q'], u['r']); X = [x[idx] for x in q] + [None, r[0][idx], None, r[1][idx]]
            f = .5 * (1 + np.cos(np.pi * k / tot)); k += 1; pl[t].append(m.passo(X, dup, a.lr_w * f, a.lr_e * f))
            if k == 20: print('s/passo', (time.time() - t0) / k, 'passi', tot, flush=True)
        st.append((e, media({L: valida(m, P[L], U[L]) for L in LG}))); print(st[-1], {t: round(float(np.mean(x)), 3) for t, x in pl.items()}, round(time.time() - t0), 's', flush=True)
    m.salva(os.path.join(V, a.out), {'args': {**vars(a), 'concetti': 1}, 'storia': st})
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cosa'); ap.add_argument('--epoche', type=int, default=2); ap.add_argument('--lr_w', type=float, default=3e-4); ap.add_argument('--lr_e', type=float, default=.01); ap.add_argument('--quota', type=float, default=.3); ap.add_argument('--rip', type=int, default=3); ap.add_argument('--out', default='modello_umane.npz'); a = ap.parse_args()
    if a.cosa == 'prepara':
        with mp.get_context('fork').Pool(3) as p: p.map(prepara, LG, chunksize=1)
    else: allena(a)
