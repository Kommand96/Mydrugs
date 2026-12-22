# Taratura (solo validazione) dei pesi della ricerca e delle soglie, sulle prove di vicinanza calcolate dal codice della pagina. Uso: python3 tara_sapere.py <cartella delle componenti>
import os, sys, json, itertools
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; SIN = [0, .25, .5]
def carica(cart, parte): return {L: json.load(open(os.path.join(cart, f'{parte}_{L}.json'))) for L in LINGUE}
def matrici(R):
    n = max(len(r['c']) for r in R); X = np.full((len(R), n, 6), 0.0); I = np.full((len(R), n), -2)
    for a, r in enumerate(R):
        for b, (i, v) in enumerate(r['c'].items()): X[a, b] = v; I[a, b] = int(i)
        X[a, len(r['c']):, 0] = -9
    return X, I, np.array([r['giusto'] for r in R]), np.array([r['tipo'] for r in R]), np.array([r['bm'] for r in R])
def punti(X, bm, P):
    z = SIN.index(P['sin']); t, s = X[..., 4], X[..., 5]
    tit = np.where(t > 0, P['tit'] * (1 + P['titN'] * (t - 1)), 0); sin = np.where((s >= 0) & (X[..., 0] > -9), P['titSin'] / (1 + .3 * np.maximum(s, 0)), 0)
    return P['cos'] * X[..., 0] + P['bm'] * X[..., 1 + z] / (bm[:, z, None] + P['bm0']) + np.maximum(tit, sin)
def primo(M, P): X, I, g, t, bm = M; s = punti(X, bm, P); j = s.argmax(1); return I[np.arange(len(g)), j], s.max(1)
def recall(M, P):
    i, _ = primo(M, P); g, t = M[2], M[3]; return (i == g)[t != 'sin'].mean(), (i == g)[t == 'sin'].mean()
def main():
    cart = sys.argv[1]; V = {L: matrici(r) for L, r in carica(cart, 'va').items()}; F = {L: matrici(r) for L, r in carica(cart, 'fuori_va').items()}; best = None
    base = {'cos': 1}
    for sin, bm, bm0, tit, titN, ts in itertools.product(SIN, (0, .15, .3, .5, .8), (0, 6), (0, .1, .25, .5), (0, .25), (0, .1, .25, .5)):
        P = dict(base, sin=sin, bm=bm, bm0=bm0, tit=tit, titN=titN, titSin=ts); r = np.mean([recall(V[L], P) for L in LINGUE], 0); q = r.sum()
        if best is None or q > best[0] + 1e-9: best = (q, r, P)
    P = best[2]; print('pesi', P, 'R@1 titolo/sinonimo', best[1].round(3)); S, rap = {}, {}
    for L in LINGUE:
        i, s = primo(V[L], P); ok = i == V[L][2]; X, I, g, t, bm = V[L]
        # astensione difficile: stesse domande con l'articolo giusto tolto dalla banca
        X2 = X.copy(); X2[I == g[:, None]] = [-9, 0, 0, 0, 0, -1]; _, s2 = primo((X2, I, g, t, bm), P); _, sf = primo(F[L], P)
        # soglia: utile = giuste accettate - sbagliate accettate (comprese le domande senza articolo, che pesano metà)
        c = np.unique(np.concatenate([s, s2, sf])); u = [(s[ok] >= x).sum() / len(s) - (s[~ok] >= x).sum() / len(s) - .5 * ((s2 >= x).mean() * .5 + (sf >= x).mean() * .5) for x in c]; so = float(c[int(np.argmax(u))]); S[L] = round(so, 4)
        rap[L] = {'accettate_giuste': float((ok & (s >= so)).mean()), 'accettate_sbagliate': float((~ok & (s >= so)).mean()), 'tolte_accettate': float((s2 >= so).mean()), 'fuori_accettate': float((sf >= so).mean())}
        print(L, 'soglia', round(so, 3), {k: round(v, 3) for k, v in rap[L].items()}, 'R@1', [round(float(x), 3) for x in recall(V[L], P)])
    json.dump({'pesi': dict(P, tipo=.15, pos=.1), 'soglie': S, 'validazione': rap, 'R1': [float(x) for x in best[1]]}, open(os.path.join(QUI, '..', 'risultati', 'taratura.json'), 'w'), indent=1)
if __name__ == '__main__': main()
