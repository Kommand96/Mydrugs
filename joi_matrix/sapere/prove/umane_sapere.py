# M3 (una volta sola): domande umane di StackExchange, la risposta giusta fra 100. Codificatore con e senza ConceptNet, e BM25 sugli stessi cento. Uso: python3 umane_sapere.py
import os, sys, json, gzip, pickle, math, collections, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', 'strumenti'))
import addestra_sapere as A, dati_sapere as S
def bm25(R, idx, seme=1):
    Q, D = [S.gettoni(R[i]['q']) for i in idx], [S.gettoni(R[i]['r']) for i in idx]; df = collections.Counter(w for d in D for w in set(d)); n = len(D); m = np.mean([len(d) for d in D]); C = [collections.Counter(d) for d in D]; g = np.random.default_rng(seme); r = []
    f = lambda q, j: sum(math.log(1 + (n - df[w] + .5) / (df[w] + .5)) * C[j][w] * 2.2 / (C[j][w] + 1.2 * (.25 + .75 * len(D[j]) / m)) for w in q if w in C[j])
    for i in range(n): c = g.choice(np.delete(np.arange(n), i), 99, replace=False); s = f(Q[i], i); r.append(all(f(Q[i], j) < s for j in c))
    return float(np.mean(r))
def lingua(L):
    P = pickle.load(open(os.path.join(S.V, f'pronti_{L}.pkl'), 'rb')); parte = 'test' if 'test' in P['pr'] else 'te'; idx = [i for i, p in enumerate(P['pr']) if p == parte]
    R = json.load(gzip.open(os.path.join(S.V, 'scambi_en.json.gz'), 'rt')) if L == 'en' else [json.loads(l) for l in open(os.path.join(S.V, f'scambi_{L}.jsonl'))]
    r = {'n': len(idx), 'BM25': bm25(R, idx)}
    for n, f, c in (('senza ConceptNet', 'modello_senza.npz', False), ('con ConceptNet', 'modello_con.npz', True)): r[n] = A.scambi100(A.Modello.carica(os.path.join(S.V, f)), P, parte, c)
    return L, r
if __name__ == '__main__':
    with mp.get_context('fork').Pool(2) as p: o = dict(p.map(lingua, S.LINGUE, chunksize=1))
    o['media'] = {k: float(np.mean([o[L][k] for L in S.LINGUE])) for k in ('BM25', 'senza ConceptNet', 'con ConceptNet')}; print(json.dumps(o, indent=1)); json.dump(o, open(os.path.join(QUI, '..', 'risultati', 'umane.json'), 'w'), indent=1)
