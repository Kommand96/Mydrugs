# Taratura dei pesi della ricerca e delle soglie, sulle prove di vicinanza calcolate dal codice della pagina (prove/tara_sapere.js).
# Usa SOLO la validazione e le 24 domande di sviluppo per lingua (prove/sviluppo.json), mai la prova né le domande cieche. Uso: python3 tara_sapere.py <cartella delle componenti>
import os, sys, json, itertools, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; SIN = [0, .25, .5]
# colonne: 0 coseno, 1-3 parole dell'apertura (sinonimi 0, .25, .5), 4-6 parole di tutto l'articolo, 7 titolo nominato, 8 titolo da sinonimo
def carica(cart, parte): return {L: matrici(json.load(open(os.path.join(cart, f'{parte}_{L}.json')))) for L in LINGUE}
def matrici(R):
    n = max(len(r['c']) for r in R); X = np.zeros((len(R), n, 9), np.float32); X[..., 0] = -9; X[..., 8] = -1; I = np.full((len(R), n), -2); G = np.zeros((len(R), n), bool)
    for a, r in enumerate(R):
        ii = np.array([int(i) for i in r['c']]); X[a, :len(ii)] = list(r['c'].values()); I[a, :len(ii)] = ii; G[a, :len(ii)] = np.isin(ii, r['giusti']) if 'giusti' in r else ii == r['giusto']
    return X, I, G, np.array([r['tipo'] for r in R]), np.array([r['bm'] for r in R], np.float32)
def punti(X, bm, P):
    z = SIN.index(P['sin']); t, s = X[..., 7], X[..., 8]; tit = np.where(t > 0, P['tit'] * (1 + P['titN'] * (t - 1)), 0); sin = np.where(s >= 0, P['titSin'] / (1 + .3 * np.maximum(s, 0)), 0)
    return P['cos'] * X[..., 0] + P['bm'] * X[..., 1 + z] / (bm[:, z, None] + P['bm0']) + P['bt'] * X[..., 4 + z] / (bm[:, 3 + z, None] + P['bm0']) + np.maximum(tit, sin) - (X[..., 0] < -5) * 99
def primo(M, P): X, I, G, t, bm = M; s = punti(X, bm, P); j = s.argmax(1); return G[np.arange(len(j)), j], s.max(1)
def misure(V, D, P):
    r = [];
    for L in LINGUE: g, _ = primo(V[L], P); t = V[L][3]; r.append((g[t != 'sin'].mean(), g[t == 'sin'].mean(), primo(D[L], P)[0].mean()))
    return np.array(r)
NOMI = ('sin', 'bm', 'bt', 'bm0', 'tit', 'titN', 'titSin'); GRI = (SIN, (0, .15, .3, .5, .8), (0, .15, .3, .5, .8), (0, 6), (0, .1, .25, .5), (0, .25), (0, .1, .25, .5))
def _val(c): P = dict(zip(NOMI, c), cos=_COS); m = misure(_V, _D, P).mean(0); return float(m.sum()), m.tolist(), P
def cerca(V, D, gri=GRI, cos=1):
    global _V, _D, _COS; _V, _D, _COS = V, D, cos
    with mp.get_context('fork').Pool(4) as p: return max(p.imap_unordered(_val, itertools.product(*gri), chunksize=32), key=lambda x: (x[0], -x[2]['tit'], -x[2]['bm']))
def riduci(M, n=250):      # la griglia grossa lavora su un campione, la misura finale su tutto
    k = np.random.default_rng(0).permutation(len(M[0]))[:n]; return tuple(x[k] for x in M)
def main():
    cart = sys.argv[1]; V, F, D = (carica(cart, p) for p in ('va', 'fuori_va', 'sviluppo')); q, m, P = cerca({L: riduci(V[L]) for L in LINGUE}, D); m = misure(V, D, P)
    print('pesi', P, 'R@1 titolo/sinonimo/sviluppo', m.mean(0).round(3)); S, rap = {}, {}
    for a, L in enumerate(LINGUE):
        ok, s = primo(V[L], P); X, I, G, t, bm = V[L]; X2 = X.copy(); X2[G] = [-9, 0, 0, 0, 0, 0, 0, 0, -1]; _, s2 = primo((X2, I, G, t, bm), P); _, sf = primo(F[L], P); dk, sd = primo(D[L], P)
        # soglia: giuste accettate - sbagliate accettate, contando anche le domande di sviluppo e quelle senza articolo in banca (articolo tolto; opere, luoghi, chiacchiere)
        c = np.unique(np.concatenate([s, s2, sf, sd])); u = [((s[ok] >= x).sum() - (s[~ok] >= x).sum()) / len(s) + ((sd[dk] >= x).sum() - (sd[~dk] >= x).sum()) / len(sd) - .25 * (s2 >= x).mean() - .5 * (sf >= x).mean() for x in c]; so = float(c[int(np.argmax(u))]) - 1e-4; S[L] = round(so, 4)
        rap[L] = {'R1': m[a].round(4).tolist(), 'accettate_giuste': float((ok & (s >= so)).mean()), 'accettate_sbagliate': float((~ok & (s >= so)).mean()), 'sviluppo_giuste': float((dk & (sd >= so)).mean()), 'sviluppo_sbagliate': float((~dk & (sd >= so)).mean()), 'tolte_accettate': float((s2 >= so).mean()), 'fuori_accettate': float((sf >= so).mean())}
        print(L, 'soglia', round(so, 3), {k: np.round(v, 3).tolist() for k, v in rap[L].items()})
    json.dump({'pesi': dict(P, tipo=.15, pos=.1), 'soglie': S, 'validazione': rap, 'R1': m.mean(0).tolist()}, open(os.path.join(QUI, '..', 'risultati', 'taratura.json'), 'w'), indent=1)
if __name__ == '__main__': main()
