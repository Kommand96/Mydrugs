# Dinamica fra moduli — le previsioni P1…P5 contro i risultati. GPL-3.0.   Uso: python3 conta690.py cartella_risultati uscita.json
import json, glob, sys, numpy as np
from collections import defaultdict
R = sys.argv[1]; L = lambda p: sum((json.load(open(f)) for f in sorted(glob.glob(f'{R}/{p}.*.json'))), []); O = {}; V = {}
def ic(v): v = np.array(v, float); e = 2.36 * v.std(ddof=1) / len(v) ** .5 if len(v) > 1 else 0; return f'{v.mean():.2f} ± {e:.2f}'
def per(X, *k): D = defaultdict(list); [D[tuple(x[i] for i in k)].append(x) for x in X]; return D
m = lambda D, k, c: float(np.mean([x[c] for x in D[k]]))
def tavola(X, titolo):
    D = per(X, 't', 'K'); T = list(dict.fromkeys(x['t'] for x in X)); Ks = sorted({x['K'] for x in X}); S = {}; print(f'\n== {titolo}: ordine r / aggancio / corsa')
    for t in T:
        s = [k for k in Ks if m(D, (t, k), 'r') >= .5 and m(D, (t, k), 'aggancio') >= .8]; S[t] = s[0] if s else None; print(f'{t:26s}' + '  '.join(f"K{k:g} {m(D,(t,k),'r'):.2f}/{m(D,(t,k),'aggancio'):.2f}/{m(D,(t,k),'corsa'):.2f}" for k in Ks) + f'   soglia {S[t]}')
    O[titolo] = {t: {str(k): {c: m(D, (t, k), c) for c in ('r', 'aggancio', 'corsa')} for k in Ks} for t in T}; O[titolo + ' soglia'] = S; return D, T, S
D, T, S = tavola(L('ritmo'), 'P1 ritmo')
V['P1a'] = all(m(D, (t, 0), 'r') < .2 and m(D, (t, 0), 'aggancio') < .2 for t in T); V['P1b'] = S['esponenziali'] is None or S['esponenziali'] >= 1.5 * S['fissi'] if S['fissi'] else False
print('corsa a K 3, quasi fissi', ic([x['corsa'] for x in D[('fissi', 3)]]), '· a K 4:', {t: ic([x['corsa'] for x in D[(t, 4)]]) for t in T}); V['P1c'] = abs(m(D, ('fissi', 3), 'corsa') - 1) >= .1; V['P1d'] = m(D, ('fissi', 4), 'corsa') >= .5 and m(D, ('esponenziali', 4), 'corsa') < .2 and m(D, ('pesanti', 4), 'corsa') < .2
X = L('durate')      # se la media di m è lontana da 0 lo stato non è mai cambiato: la misura vede solo il tremolio attorno allo stato fermo, e la durata vera è oltre la finestra (corretto dopo aver visto i risultati)
for x in X:
    if abs(x['media']) > .6: x['durata'] = 20000.; x['oltre'] = True
D = per(X, 't', 'K', 'N'); print('\n== P2 durata dello stato collettivo (tempi medi di una unità; > = oltre la finestra)'); O['P2'] = {}
for t in dict.fromkeys(x['t'] for x in X):
    for K in (0, 1.25): r = {N: [x['durata'] for x in D[(t, K, N)]] for N in (16, 32, 64, 128)}; O['P2'][f'{t} {K}'] = {N: float(np.mean(v)) for N, v in r.items()}; print(f'{t:13s} K {K:<4}', '  '.join(f'{N}: {ic(v)}{" >" if any(x["oltre"] for x in D[(t,K,N)]) else ""}' for N, v in r.items()), f' ×{np.mean(r[128])/np.mean(r[16]):.1f}')
P = O['P2']; V['P2a'] = P['esponenziali 1.25'][128] >= 20 * P['esponenziali 1.25'][16] and all(P[f'{t} 0'][128] < 1.5 * P[f'{t} 0'][16] for t in dict.fromkeys(x['t'] for x in X)); q = [P[f'{t} 1.25'][64] for t in dict.fromkeys(x['t'] for x in X)]; V['P2b'] = max(q) >= 3 * min(q)
X = L('dimensione'); D = per(X, 't', 'K', 'T'); print('\n== P3 dimensione effettiva (massimo 256)'); O['P3'] = {}
for t in dict.fromkeys(x['t'] for x in X):
    for K in (0, 3): O['P3'][f'{t} {K}'] = {str(T_): m(D, (t, K, T_), 'dim') for T_ in (150, 600, 2400)}; print(f'{t:13s} K {K}', '  '.join(f"{T_}: {ic([x['dim'] for x in D[(t,K,T_)]])}" for T_ in (150, 600, 2400)), ' spostati', ic([x['spostati'] for x in D[(t, K, 2400)]]))
P = O['P3']; V['P3a'] = P['fissi 0']['2400'] >= 5 * P['fissi 3']['2400']; V['P3b'] = all(P[f'{t} 0']['600'] >= 1.5 * P[f'{t} 0']['150'] for t in ('fissi', 'larghi', 'esponenziali', 'pesanti')) and P['fissi 3']['600'] < 1.5 * P['fissi 3']['150']
X = L('soli'); D = per(X, 't', 'modo'); print('\n== P4 senza influenza: correlazione fra moduli (spostati nel tempo)'); O['P4'] = {}
for (t, mo), v in D.items(): O['P4'][f'{t}, {mo}'] = {c: float(np.mean([x[c] for x in v])) for c in ('r', 'aggancio', 'insieme', 'spostati')}; print(f"{t:13s} {mo:16s} {ic([x['insieme'] for x in v])} ({ic([x['spostati'] for x in v])}) · r {m(D,(t,mo),'r'):.2f}" + (f" · r nei primi 20 tempi {np.mean([x['inizio'] for x in v]):.2f}" if v[0]['inizio'] else ''))
V['P4a'] = all(abs(m(D, k, 'insieme')) <= .05 for k in D if k[1] != 'ingresso comune'); V['P4b'] = all(m(D, k, 'insieme') > .3 for k in D if k[1] == 'ingresso comune')
D, T, S = tavola(L('joi'), 'P5 tempi di Joi'); a, b = S['tempi di Joi'], S['medie uguali, quasi fissi']; V['P5'] = b is not None and (a is None or a >= 1.5 * b)
print('\nprevisioni:', {k: 'CONFERMATA' if v else 'SBAGLIATA' for k, v in V.items()}); O['esiti'] = V; json.dump(O, open(sys.argv[2], 'w'), indent=1, default=lambda x: x.item())
