# Dinamica fra moduli — che cosa dicono i segnali presi dalla pagina: per quanti messaggi un modulo resta nello stesso stato (terzili: basso, medio, alto) e se i moduli vanno insieme. Il caso: gli stessi segnali spostati nel tempo uno rispetto all'altro. GPL-3.0.
# Uso: python3 misura_analisi.py misura.json uscita.json
import json, sys, numpy as np
from itertools import groupby
D = json.load(open(sys.argv[1])); R = D['R']; g = np.random.default_rng(0); n = len(R); S = {k: np.array([float(x[k]) for x in R]) for k in ('attenzione', 'memoria', 'corpo', 'emozione', 'tensione', 'energia', 'sorpresa')}
modo = np.array([x['m'] for x in R]); rami = sorted({x['ramo'] or '-' for x in R}); S['dialogo'] = None; O = {'n': n, 'moduli': {}, 'coppie': {}}
def stati(k):
    if k == 'dialogo': return np.array([rami.index(x['ramo'] or '-') for x in R])
    v = S[k]; return np.searchsorted(np.quantile(v, [1 / 3, 2 / 3]), v + 1e-12 * g.standard_normal(n), side='right')
durate = lambda s: np.array([len(list(b)) for _, b in groupby(s)]); Z = {k: stati(k) for k in S}
for k, s in Z.items():
    d = durate(s); c = np.array([[f(durate(g.permutation(s))) for f in (np.mean, lambda x: x.std() / x.mean())] for _ in range(200)]); O['moduli'][k] = dict(media=d.mean(), cv=d.std() / d.mean(), tratti=len(d)); fermo = k != 'dialogo' and np.quantile(S[k], .9) - np.quantile(S[k], .1) < 1e-3; O['moduli'][k]['fermo'] = bool(fermo); print(f'{k:11s} {"FERMO: non si usa · " if fermo else ""}stati {len(set(s))} · resta in media {d.mean():.2f} messaggi (mescolato {c[:,0].mean():.2f} ± {c[:,0].std():.2f}) · CV {d.std()/d.mean():.2f} (mescolato {c[:,1].mean():.2f})')
def mi(a, b): A, B = np.unique(a, return_inverse=True)[1], np.unique(b, return_inverse=True)[1]; T = np.zeros((A.max() + 1, B.max() + 1)); np.add.at(T, (A, B), 1); T /= T.sum(); p = T.sum(1, keepdims=True) * T.sum(0, keepdims=True); m = T > 0; return float((T[m] * np.log2(T[m] / p[m])).sum())
# il caso: i dialoghi interi rimessi in un altro ordine, solo fra dialoghi dello stesso tipo; così resta il legame dentro il dialogo e si toglie quello dovuto soltanto al tipo di conversazione. Il corpo in pochi minuti cambia appena e va in una direzione sola: fuori.
K = ['sorpresa', 'emozione', 'dialogo', 'tensione']; NP = 4000; dial = [list(b) for _, b in groupby(range(n), key=lambda i: R[i]['d'])]; tipo = [modo[b[0]] for b in dial]; prove = 0; soglia = .05 / 18
def cmi(x, y, m): return sum((m == k).mean() * mi(x[m == k], y[m == k]) for k in np.unique(m))
def ordine():
    o = []; q = {k: [b for b, t in zip(dial, tipo) if t == k] for k in set(tipo)}
    for k in q: b = q[k]; o.append((np.concatenate(b), np.concatenate([b[i] for i in g.permutation(len(b))])))
    return np.concatenate([a for a, _ in o]), np.concatenate([b for _, b in o])
print('valori (10%, 50%, 90%):', {k: [round(float(z), 3) for z in np.quantile(v, [.1, .5, .9])] for k, v in S.items() if v is not None}); print('\ninformazione in comune (bit) a parità di tipo di conversazione; fra parentesi quanto capita per caso; soglia p < %.4f (18 confronti)' % soglia)
for i, a in enumerate(K):
    for b in K[i + 1:]:
        for q, nome in ((0, 'insieme'), (1, a + ' poi ' + b), (-1, b + ' poi ' + a)):
            A, B = (Z[a], Z[b]) if q >= 0 else (Z[b], Z[a]); h = np.arange(n - abs(q)); h = h[[R[j]['d'] == R[j + abs(q)]['d'] for j in h]]; v = cmi(A[h], B[h + abs(q)], modo[h]); c = []
            for _ in range(NP if q == 0 else NP // 2):
                x, y = ordine(); w = np.empty(n, int); w[x] = y; c.append(cmi(A[h], B[w[h + abs(q)]], modo[h]))
            c = np.array(c); p = float((1 + (c >= v).sum()) / (1 + len(c))); O['coppie'][f'{a}|{b}|{q}'] = [v, float(c.mean()), p]; print(f'  {a} – {b} · {nome}: {v:.3f} ({c.mean():.3f}) p {p:.4f}{"  <-- legame" if p < soglia else ""}')
B = D.get('corpo') or []; t = np.array([x[0] for x in B]); d = np.diff(t); d = d[d > 0]
if len(d) > 5: O['azioni'] = dict(n=len(d), media=d.mean(), cv=d.std() / d.mean(), tempi=sorted(map(float, d))); print(f'\ncorpo, azioni in tempo continuo: {len(d)} tratti, media {d.mean():.1f} s di vita, CV {d.std()/d.mean():.2f}, minimo {d.min():.1f}, massimo {d.max():.1f}')
L = {m: durate(np.array([x["d"] for x in R]))[[i for i, (k, _) in enumerate(groupby(R, key=lambda x: x["d"])) if next(x for x in R if x["d"] == k)["m"] == m]] for m in sorted(set(modo))}; print('tratti di conversazione (messaggi):', {m: (round(float(v.mean()), 1), 'CV ' + str(round(float(v.std() / v.mean()), 2))) for m, v in L.items()}); print('stati del dialogo:', {r: int((Z['dialogo'] == i).sum()) for i, r in enumerate(rami)})
json.dump(O, open(sys.argv[2], 'w'), indent=1)
