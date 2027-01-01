# V3: domande umane, la risposta giusta fra 100. BM25, codificatore 6.5.7, codificatore 6.5.8, somma (peso scelto sulla validazione). Uso: python3 umane_finali.py val|test   (test: una volta sola)
import os, sys, json, gzip, pickle, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', 'strumenti'))
import addestra_umane as U; A, S = U.A, U.S; from caratteristiche import gettoni
PESI = (.1, .2, .3, .5, .8, 1.2, 2); parte = sys.argv[1]
def lingua(L):
    P = pickle.load(open(os.path.join(S.V, f'pronti_{L}.pkl'), 'rb')); H = pickle.load(open(os.path.join(U.V, f'umane_{L}.pkl'), 'rb')); R = json.load(gzip.open(os.path.join(S.V, 'scambi_en.json.gz'), 'rt')) if L == 'en' else [json.loads(l) for l in open(os.path.join(S.V, f'scambi_{L}.jsonl'))]
    K = {'StackExchange': ({'q': P['M']['Qr'], 'r': P['M']['Ar'], 'p': np.array(P['pr']), 'gq': [gettoni(d['q']) for d in R], 'gr': [gettoni(d['r']) for d in R]}), 'Aya e OASST2': H}; o = {}
    for n, D in K.items():
        p = parte if parte in set(D['p']) else 'te'; i = np.where(D['p'] == p)[0]; b = U.bm(D, i); bn = b / (b.max(1, keepdims=True) + 6); r = {'n': len(i), 'BM25': U.cento(b).mean()}
        for k, f in (('6.5.7', U.BASE), ('6.5.8', os.path.join(U.V, 'modello_umane.npz'))):
            m = A.Modello.carica(f); s = m.q([x[i] for x in D['q']]) @ m.a([None, D['r'][0][i], None, D['r'][1][i]]).T; r['codificatore ' + k] = U.cento(s).mean()
            for w in PESI: r[f'somma {k} w={w}'] = U.cento(s + w * bn).mean()
        o[n] = {k: round(float(v), 4) for k, v in r.items()}
    m = {k: A.Modello.carica(f) for k, f in (('6.5.7', U.BASE), ('6.5.8', os.path.join(U.V, 'modello_umane.npz')))}; o['articoli'] = {k: U.articoli(x, P, H, parte) for k, x in m.items()}; return L, o
with mp.get_context('fork').Pool(2) as p: O = dict(p.map(lingua, S.LINGUE, chunksize=1))
F = os.path.join(QUI, '..', 'risultati', f'umane_{parte}.json'); ris = {'lingue': O, 'media': {n: {k: round(float(np.mean([O[L][n][k] for L in O])), 4) for k in O['it'][n] if k != 'n'} for n in ('StackExchange', 'Aya e OASST2')}, 'articoli': {k: [round(float(np.mean([O[L]['articoli'][k][j] for L in O])), 4) for j in (0, 1)] for k in ('6.5.7', '6.5.8')}}
if parte == 'val': w = max(PESI, key=lambda w: sum(ris['media'][n][f'somma 6.5.8 w={w}'] for n in ris['media'])); ris['peso'] = w
json.dump(ris, open(F, 'w'), indent=1); print(json.dumps({k: v for k, v in ris.items() if k != 'lingue'}, indent=0))
