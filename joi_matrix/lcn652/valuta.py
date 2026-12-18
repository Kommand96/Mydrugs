# Valutazione della rete a level crossing (GPL-3.0): prevedere il livello successivo della catena su frasi mai viste.
# Lettura come nella pagina: logit(c | b) = log(n_bc + 1/4) + [neurone b->c vivo] (lamL[b] f_c + mu[b->c]),
# f_c = log(max(r_c, 0) + eps); con m copie per level crossing f_c = media sulle copie di log(max(r, 0) + eps).
# I parametri della lettura (11 lamL + 100 mu) si adattano sullo SVILUPPO (le prime 1.000 frasi tenute da parte) come la lettura
# «Sage» della 6.1.2 (sage_meta61.py readout): massima verosimiglianza con ridge 1,0 verso la lettura standard (lam unico scelto
# su griglia, mu = -lam * risposta abituale media sullo sviluppo); il TEST (le ultime 1.000, mai usate) dà la misura. Uso: python3 valuta.py car.json [car2.json ...] -> una riga JSON per file
import json, sys
import numpy as np

NL = 11
import os
AGG = os.environ.get('AGG', 'media_log')   # come unire le m copie: media dei log (predefinito), log della media, massimo
def slot(a, b): return a * 10 + (b - 1)

def prepara(F, counts, m, eps):
    # per ogni passaggio: candidati, base della catena, caratteristica (o None), indice giusto
    rows = []
    for b, c, r in F:
        if b == NL - 1: continue
        cand = [cc for cc in range(1, NL) if cc != b]
        base = np.array([np.log(counts[b][cc] + 0.25) for cc in cand])
        f = np.zeros(len(cand)); has = np.zeros(len(cand), bool)
        for j, cc in enumerate(cand):
            v = r[cc * m:(cc + 1) * m]
            if v[0] is None: continue
            has[j] = True; v = [max(x, 0.0) for x in v]
            f[j] = float(np.log(np.mean(v) + eps)) if AGG == 'log_media' else float(np.log(max(v) + eps)) if AGG == 'max' else float(np.mean([np.log(x + eps) for x in v]))
        if c not in cand: continue
        rows.append((b, cand, base, f, has, cand.index(c)))
    return rows

def ll_acc(rows, th):
    lam, mu = th[:NL], th[NL:]
    L = A = 0.0
    for b, cand, base, f, has, ci in rows:
        z = base + np.where(has, lam[b] * f + np.array([mu[slot(b, cc)] for cc in cand]), 0.0)
        mz = z.max(); lz = mz + np.log(np.exp(z - mz).sum())
        L += z[ci] - lz; A += float(np.argmax(z) == ci)
    return L / len(rows), A / len(rows)

def standard(rows):
    # risposta abituale per neurone (media di f sullo sviluppo) e lam unico migliore su griglia
    sm = np.zeros(100); cn = np.zeros(100)
    for b, cand, base, f, has, ci in rows:
        for j, cc in enumerate(cand):
            if has[j]: sm[slot(b, cc)] += f[j]; cn[slot(b, cc)] += 1
    gml = sm[cn > 0].sum() / max(1, cn[cn > 0].sum()); ml = np.where(cn > 0, sm / np.maximum(cn, 1), gml)
    best = None
    for lam in (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0):
        th = np.concatenate([np.full(NL, lam), -lam * ml]); L = ll_acc(rows, th)[0]
        if best is None or L > best[0]: best = (L, lam, th)
    return best[2], best[1]

def adatta(rows, ridge=1.0, it=60):
    prior, _ = standard(rows); th = prior.copy()
    for _ in range(it):
        g = -ridge * (th - prior); H = -ridge * np.eye(len(th))
        for b, cand, base, f, has, ci in rows:
            idx = []; x = []
            # derivate di z_j rispetto ai parametri: z_j = base_j + has_j (lam_b f_j + mu_slot)
            zl = np.where(has, th[b] * f + np.array([th[NL + slot(b, cc)] for cc in cand]), 0.0) + base
            p = np.exp(zl - zl.max()); p /= p.sum()
            J = np.zeros((len(cand), len(th)))
            for j, cc in enumerate(cand):
                if has[j]: J[j, b] = f[j]; J[j, NL + slot(b, cc)] = 1.0
            Ep = p @ J
            g += J[ci] - Ep
            H -= (J.T * p) @ J - np.outer(Ep, Ep)
        step = np.linalg.solve(H, -g)
        # ricerca lineare (la verosimiglianza è concava)
        f0 = obiettivo(rows, th, ridge, prior); t = 1.0
        while t > 1e-6 and obiettivo(rows, th + t * step, ridge, prior) < f0: t *= 0.5
        th = th + t * step
        if np.abs(t * step).max() < 1e-9: break
    return th

def obiettivo(rows, th, ridge, prior):
    return ll_acc(rows, th)[0] * len(rows) - 0.5 * ridge * float((th - prior) @ (th - prior))

if __name__ == '__main__':
    for fn in sys.argv[1:]:
        R = json.load(open(fn)); m = R['m']; counts = R['counts']; eps = R.get('eps', 0.05)
        dev, test = prepara(R['dev'], counts, m, eps), prepara(R['test'], counts, m, eps)
        # scelta senza test: validazione incrociata a 2 pieghe sullo sviluppo (10 blocchi contigui, pari / dispari)
        B = len(dev) // 10; pieghe = [[r for i, r in enumerate(dev) if (i // B) % 2 == p] for p in (0, 1)]
        cv = sum(ll_acc(pieghe[1 - p], adatta(pieghe[p]))[0] * len(pieghe[1 - p]) for p in (0, 1)) / len(dev)
        th = adatta(dev); ths, lam_s = standard(dev); ls, as_ = ll_acc(test, ths)
        l0, a0 = ll_acc(test, np.zeros(NL + 100))
        ld, ad = ll_acc(dev, th); lt, at = ll_acc(test, th)
        print(json.dumps({'file': fn, 'm': m, 'n_dev': len(dev), 'n_test': len(test), 'catena_test': {'ll': round(l0, 4), 'acc': round(a0, 4)},
                          'standard_test': {'ll': round(ls, 4), 'acc': round(as_, 4), 'lam': lam_s},
                          'rete_dev': {'ll': round(ld, 4), 'acc': round(ad, 4)}, 'rete_dev_cv': round(cv, 4), 'rete_test': {'ll': round(lt, 4), 'acc': round(at, 4)},
                          'lettura': {'lamL': [round(x, 4) for x in th[:NL]], 'mu': [round(x, 4) for x in th[NL:]]}}))
