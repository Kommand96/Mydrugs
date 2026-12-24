# Parità Python/JavaScript: stessi concetti, stesse caratteristiche, stessi vettori. Uso: python3 parita_sapere.py scrivi | confronta   (in mezzo: node parita_sapere.js)
import os, sys, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'strumenti'))
import addestra_sapere as A, dati_sapere as S
F = os.path.join(S.V, 'parita.json'); G = os.path.join(S.V, 'parita_js.json')
if sys.argv[1] == 'scrivi':
    m = A.Modello.carica(os.path.join(S.V, sys.argv[2])); sc = np.maximum(np.abs(m.E).max(1), 1e-9) / 127; m.E = (np.clip(np.round(m.E / sc[:, None]), -127, 127) * sc[:, None]).astype(np.float32); con = bool(m.meta['args']['concetti']); R = []
    for L in S.LINGUE:
        T, vuo = S.tavola(L), S.vuote_domanda(L); D = json.load(open(os.path.join(S.V, f'prove_{L}.json'))); tt = [x[0] for x in D['va'][:40]] + [x[0] for x in D['fuori_va'][:10]]; B = S.banca(L)[:20]; fr = [b['f'][-1][1] for b in B]
        H = lambda x: A.csr([S.caratteristiche(t) for t in x]); C = lambda x: A.csr([S.car_concetti(t, T, vuo) for t in x])
        q = m.q([H(tt), C(tt) if con else None]); f = m.torre([H(fr), C(fr) if con else None], ('Wl', 'Wkl'))
        R += [{'L': L, 't': t, 'tipo': 'q', 'c': S.car_concetti(t, T, vuo), 'v': [round(float(x), 5) for x in v]} for t, v in zip(tt, q)] + [{'L': L, 't': t, 'tipo': 'f', 'c': S.car_concetti(t, T, vuo), 'v': [round(float(x), 5) for x in v]} for t, v in zip(fr, f)]
    json.dump(R, open(F, 'w')); print(len(R), 'testi')
else:
    P, J = json.load(open(F)), json.load(open(G)); c = sum(a['c'] == b['c'] for a, b in zip(P, J)); d = [float(np.abs(np.array(a['v']) - b['v']).max()) for a, b in zip(P, J)]; print(f'concetti uguali {c}/{len(P)}, scarto massimo dei vettori {max(d):.2e}'); [print(a['L'], a['t'], a['c'][:6], b['c'][:6]) for a, b in zip(P, J) if a['c'] != b['c']][:5]; sys.exit(c != len(P) or max(d) > 1e-3)
