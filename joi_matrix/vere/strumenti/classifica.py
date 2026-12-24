# Classificatore delle intenzioni: domanda col nome dell'entità mascherato -> che cosa si chiede, o «nessuno». Softmax lineare su caratteristiche hash (2^16), sette lingue insieme. GPL-3.0.
# Positivi: modelli tradotti, domande umane di MKQA e Mintaka legate a Wikidata. Negativi: le altre domande umane, domande da enciclopedia, conversazione. Due giri: al secondo si tolgono
# i negativi che il primo giro crede fatti (domande di fatti non legate perché Wikidata non coincide). Uso: python3 classifica.py dati | addestra
import os, sys, json, gzip, random, pickle, collections, multiprocessing as mp
import numpy as np, scipy.sparse as sp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti'), os.path.join(QUI, '..', '..', 'sapere', 'strumenti')]
from caratteristiche import gettoni, caratteristiche
import re, modelli_mano as MM, intenti as N, domande_vere as Q, dati_sapere as S
V, W, LG = Q.V, Q.W, Q.LG; D = 1 << 16; CL = [N.NESSUNO] + N.INT; IX = {c: i for i, c in enumerate(CL)}; H = '/home/user/hannah/sft'
def car(t): return np.asarray(caratteristiche(t), np.int64) % D
def lingua(L):
    g = random.Random(658); K = pickle.load(open(os.path.join(W, f'nomi_{L}.pkl'), 'rb'))['k']; noto = json.load(open(os.path.join(W, 'noto.json'))); vu = S.vuote_domanda(L); nomi = {}
    for e, k in K.items():
        if noto.get(e, 0) >= 12:
            for x, r in k.items():
                if x not in vu and (r == 0 or ' ' in x) and noto[e] > nomi.get(x, 0): nomi[x] = noto[e]
    def masc(t): return Q.maschera(gettoni(t)[:40], nomi)
    pos, neg, va = [], [], {'fatti': [], 'altre': []}
    for l in open(os.path.join(V, 'modelli.jsonl')):
        d = json.loads(l)
        if d['L'] == L: pos.append((d['m'], d['i'], 1.))
    mano = [(' '.join(Q.SEGNO if 'xxqx' in w else w for w in gettoni(m.replace('X', 'xxqx') if L != 'de' else re.sub(r'\bX\b', 'xxqx', m))), i) for m, i in MM.modelli(L)]; nm = collections.Counter(i for _, i in mano); pos += [(m, i, min(1.5, 14 / nm[i])) for m, i in mano]
    for l in open(os.path.join(V, 'legate.jsonl')):
        d = json.loads(l); t = d['q'].get(L)
        if not t or d['p'] == 'test': continue
        m = Q.maschera(gettoni(t)[:40], K.get(d['e'], {})) if d['i'] else masc(t); m = ' '.join(m) if m else None
        if d['p'] == 'val': va['fatti' if d['i'] else 'altre'].append((m or t, d['i'])) if m or not d['i'] else None
        elif d['i'] and m: pos.append((m, d['i'], 2.))
        elif not d['i']: neg.append((m or ' '.join(gettoni(t)), N.NESSUNO, .7))
    P = pickle.load(open(os.path.join(S.V, f'pronti_{L}.pkl'), 'rb')); s = g.sample([x[0] for x in P['tr'] if x[2] != 'corpo'], 5000); del P
    R = json.load(gzip.open(os.path.join(S.V, 'scambi_en.json.gz'), 'rt')) if L == 'en' else [json.loads(l) for l in open(os.path.join(S.V, f'scambi_{L}.jsonl'))]
    s += [d['q'] for d in R if d['p'] == 'train'][:4000]; tr = None if L == 'en' else {json.loads(l)['en']: json.loads(l)['t'] for l in open(os.path.join(H, f'traduzioni_{L}.jsonl'))}; c = []
    for l in open(os.path.join(H, 'conversazioni.jsonl')):
        d = json.loads(l)
        if d['split'] == 'train' and len(c) < 9000:
            for r, t in d['turni']:
                t = t if tr is None else tr.get(t)
                if r == 'u' and t and len(t) < 120: c.append(t)
    for t in s + g.sample(c, 4000):
        m = masc(t); neg.append((' '.join(m) if m else ' '.join(gettoni(t)), N.NESSUNO, 1.))
    c = collections.Counter(w for m, i, _ in pos for w in set(m.split())); sue = {w for m, _ in mano for w in m.split()}; json.dump(sorted(w for w, n in c.items() if (n >= 3 or w in sue) and w != Q.SEGNO), open(os.path.join(V, f'note_{L}.json'), 'w'))      # parole con cui si chiedono i fatti
    print(L, 'positivi', len(pos), 'negativi', len(neg), 'validazione', len(va['fatti']), len(va['altre']), flush=True); return L, pos, neg, va
def csr(tt):
    F = [car(t) for t in tt]; n = np.array([len(f) for f in F]); return sp.csr_matrix((np.repeat(1 / np.sqrt(np.maximum(n, 1)), n).astype(np.float32), np.concatenate(F).astype(np.int32), np.r_[0, np.cumsum(n)]), shape=(len(F), D))
def dati():
    with mp.get_context('fork').Pool(2) as p: R = p.map(lingua, LG, chunksize=1)
    pickle.dump(R, open(os.path.join(V, 'classi.pkl'), 'wb'))
def sm(z): z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)
def allena(X, y, w, ep=14, lr=.03, l2=2e-6, seme=1):
    g = np.random.default_rng(seme); C = len(CL); W_ = np.zeros((D, C), np.float32); b = np.zeros(C, np.float32); m = np.zeros_like(W_); v = np.zeros_like(W_); mb = np.zeros(C); vb = np.zeros(C); t = 0; n = len(y); tot = ep * (n // 512)
    for _ in range(ep):
        for i in np.array_split(g.permutation(n), n // 512):
            t += 1; x = X[i]; p = sm(np.asarray(x @ W_) + b); p[np.arange(len(i)), y[i]] -= 1; e = (p * w[i, None] / w[i].sum()).astype(np.float32); c = np.unique(x.indices); xc = sp.csr_matrix((x.data, np.searchsorted(c, x.indices), x.indptr), shape=(len(i), len(c))); G = np.asarray(xc.T @ e) + l2 * W_[c]
            f = lr * (1 - t / (tot + 1)); m[c] = .9 * m[c] + .1 * G; v[c] = .999 * v[c] + .001 * G * G; W_[c] -= f * (m[c] / (1 - .9 ** t)) / (np.sqrt(v[c] / (1 - .999 ** t)) + 1e-8); gb = e.sum(0); mb = .9 * mb + .1 * gb; vb = .999 * vb + .001 * gb * gb; b -= (f * (mb / (1 - .9 ** t)) / (np.sqrt(vb / (1 - .999 ** t)) + 1e-8)).astype(np.float32)
    return W_, b
def addestra():
    R = pickle.load(open(os.path.join(V, 'classi.pkl'), 'rb')); T = [x for _, p, n, _ in R for x in p + n]; X = csr([x[0] for x in T]); y = np.array([IX[x[1]] for x in T]); w = np.array([x[2] for x in T], np.float32)
    # ogni intenzione pesa in modo simile, ma le frequenti nelle domande vere un po' di più; metà del peso ai negativi
    n = np.bincount(y, w, len(CL)); cw = 1 / np.sqrt(np.maximum(n, 1)); pos = y > 0; w = w * cw[y]; w[pos] *= .5 / w[pos].sum(); w[~pos] *= .5 / w[~pos].sum(); w *= len(w)
    W0, b0 = allena(X, y, w, 6); p = sm(np.asarray(X @ W0) + b0); dubbi = ~pos & (np.array([x[2] for x in T]) < 1) & (p[:, 1:].max(1) > .5); print('negativi dubbi tolti', int(dubbi.sum()), [T[i][0] for i in np.where(dubbi)[0][::max(1, dubbi.sum() // 12)]][:12])
    k = ~dubbi; W1, b1 = allena(X[k], y[k], w[k]); sc = np.abs(W1).max() / 127; Wq = np.clip(np.round(W1 / sc), -127, 127).astype(np.int8); np.savez(os.path.join(V, 'intenti.npz'), W=Wq, sc=sc, b=b1)
    for L, _, _, va in R:
        f = va['fatti']; P = sm(np.asarray(csr([x[0] for x in f]) @ (Wq * np.float32(sc))) + b1); yy = np.array([IX[x[1]] for x in f]); A = sm(np.asarray(csr([x[0] for x in va['altre']]) @ (Wq * np.float32(sc))) + b1)
        print(L, 'intenzione giusta', round(float((P.argmax(1) == yy).mean()), 3), 'esclusi i «nessuno»', round(float((P[:, 1:].argmax(1) + 1 == yy).mean()), 3), 'altre umane prese per fatti (>.5)', round(float((A[:, 1:].max(1) > .5).mean()), 3))
if __name__ == '__main__': {'dati': dati, 'addestra': addestra}[sys.argv[1]]()
