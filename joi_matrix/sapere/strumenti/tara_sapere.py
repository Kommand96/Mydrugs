# Taratura dei pesi della ricerca e delle soglie, sulle prove di vicinanza calcolate dal codice della pagina (prove/tara_sapere.js).
# Usa SOLO la validazione e le 24 domande di sviluppo per lingua (prove/sviluppo.json), mai la prova né le domande cieche. Uso: python3 tara_sapere.py <cartella delle componenti>
import os, sys, json, itertools, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); MIN_SIN = float(os.environ.get('JOI_MIN_SIN', 0)); LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; SIN = [0, .25, .5]
# colonne: 0 coseno, 1-3 parole dell'apertura (sinonimi 0, .25, .5), 4-6 parole di tutto l'articolo, 7 titolo nominato, 8 titolo da sinonimo
def carica(cart, parte): return {L: matrici(json.load(open(os.path.join(cart, f'{parte}_{L}.json')))) for L in LINGUE}
def matrici(R):
    n = max(len(r['c']) for r in R); X = np.zeros((len(R), n, 9), np.float32); X[..., 0] = -9; I = np.full((len(R), n), -2); G = np.zeros((len(R), n), bool)
    for a, r in enumerate(R):
        ii = np.array([int(i) for i in r['c']]); X[a, :len(ii)] = list(r['c'].values()); I[a, :len(ii)] = ii; G[a, :len(ii)] = np.isin(ii, r['giusti']) if 'giusti' in r else ii == r['giusto']
    return X, I, G, np.array([r['tipo'] for r in R]), np.array([r['bm'] for r in R], np.float32), np.array([r['k'] for r in R])
def punti(X, bm, P):
    z = SIN.index(P['sin']); tit, sin = P['tit'] * X[..., 7], P['titSin'] * X[..., 8]
    return P['cos'] * X[..., 0] + P['bm'] * X[..., 1 + z] / (bm[:, z, None] + P['bm0']) + P['bt'] * X[..., 4 + z] / (bm[:, 3 + z, None] + P['bm0']) + np.maximum(tit, sin) - (X[..., 0] < -5) * 99
_H = {}      # 6.5.8: domande umane legate a un articolo (umane_<L>.json fra le componenti)
def primo(M, P): X, I, G, t, bm, ka = M; s = punti(X, bm, P); j = s.argmax(1); return G[np.arange(len(j)), j], s.max(1)
def misure(V, D, P):
    r = [];
    for L in LINGUE: g, _ = primo(V[L], P); t = V[L][3]; r.append((g[t != 'sin'].mean(), g[t == 'sin'].mean(), primo(D[L], P)[0].mean(), *([primo(_H[L], P)[0].mean()] if _H else [])))
    return np.array(r)
NOMI = ('sin', 'bm', 'bt', 'bm0', 'tit', 'titSin'); GRI = (SIN, (0, .15, .3, .5, .8), (0, .15, .3, .5, .8), (0, 6), (0, .15, .3, .5, .8), (0, .15, .3, .5, .8))
def _val(c): P = dict(zip(NOMI, c), cos=_COS); m = misure(_V, _D, P).mean(0); return float(m.sum()), m.tolist(), P
def cerca(V, D, gri=GRI, cos=1):
    global _V, _D, _COS; _V, _D, _COS = V, D, cos
    with mp.get_context('fork').Pool(4) as p: return max(p.imap_unordered(_val, itertools.product(*gri), chunksize=32), key=lambda x: (x[0] - 9 * (x[1][1] < MIN_SIN), -x[2]['tit'], -x[2]['bm']))
def riduci(M, n=250):      # la griglia grossa lavora su un campione, la misura finale su tutto
    k = np.random.default_rng(0).permutation(len(M[0]))[:n]; return tuple(x[k] for x in M)
def main():
    global _H
    cart = sys.argv[1]
    if os.path.exists(os.path.join(cart, 'umane_it.json')): _H = carica(cart, 'umane')
    V, F, D = (carica(cart, p) for p in ('va', 'fuori_va', 'sviluppo')); q, m, P = cerca({L: riduci(V[L], int(os.environ.get('JOI_CAMPIONE', 250))) for L in LINGUE}, D); m = misure(V, D, P)
    chiuso = lambda M, s: np.where(M[5] < 0, -9, s)      # il cancello ferma la conversazione prima della ricerca
    print('pesi', P, 'R@1 titolo/sinonimo/sviluppo', m.mean(0).round(3)); S, rap = {}, {}
    # soglia: giuste accettate - metà delle sbagliate accettate (sotto la soglia risponde la memoria della 6.0, che sbaglia spesso: 68 giuste su 210), contando anche
    # le domande di sviluppo e quelle senza articolo in banca. Poche domande per lingua: a ogni lingua si somma la media delle sette, così la soglia non insegue il rumore.
    c = np.arange(.2, 2.2, .01); Z, U = {}, {}
    for L in LINGUE:
        ok, s = primo(V[L], P); X, I, G, t, bm, ka = V[L]; X2 = X.copy(); X2[G] = [-9] + [0] * 8; _, s2 = primo((X2, I, G, t, bm, ka), P); _, sf = primo(F[L], P); dk, sd = primo(D[L], P); s, s2, sf, sd = chiuso(V[L], s), chiuso(V[L], s2), chiuso(F[L], sf), chiuso(D[L], sd); Z[L] = ok, s, s2, sf, dk, sd
        U[L] = np.array([((s[ok] >= x).sum() - .5 * (s[~ok] >= x).sum()) / len(s) + ((sd[dk] >= x).sum() - .5 * (sd[~dk] >= x).sum()) / len(sd) - .25 * (s2 >= x).mean() - .5 * (sf >= x).mean() for x in c])
    for a, L in enumerate(LINGUE):
        ok, s, s2, sf, dk, sd = Z[L]; so = float(c[int(np.argmax(U[L] + np.mean(list(U.values()), 0)))]); S[L] = round(so, 4)
        rap[L] = {'R1': m[a].round(4).tolist(), 'accettate_giuste': float((ok & (s >= so)).mean()), 'accettate_sbagliate': float((~ok & (s >= so)).mean()), 'sviluppo_giuste': float((dk & (sd >= so)).mean()), 'sviluppo_sbagliate': float((~dk & (sd >= so)).mean()), 'tolte_accettate': float((s2 >= so).mean()), 'fuori_accettate': float((sf >= so).mean())}
        print(L, 'soglia', round(so, 3), {k: np.round(v, 3).tolist() for k, v in rap[L].items()})
    json.dump({'pesi': dict(P, tipo=.15, pos=.1, frase=.5), 'soglie': S, 'validazione': rap, 'R1': m.mean(0).tolist()}, open(os.path.join(os.environ.get('JOI_RIS') or os.path.join(QUI, '..', 'risultati'), 'taratura.json'), 'w'), indent=1)
if __name__ == '__main__': main()
