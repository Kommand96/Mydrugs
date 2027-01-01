#!/usr/bin/env python3
# Joi 6.9.3, prove del sonno: ricordi di persone vere (schede di Multi-Session Chat, sessioni 1-3) e, per la dimenticanza, quali tornano nelle sessioni dopo. Uso: sonno693.py <uscita.bin>    GPL-3.0.
import sys, json, struct, re, numpy as np
sys.path[:0] = ['/home/user/mydrugs/joi_matrix/sft/strumenti']; import addestra as A
m = A.Modello.carica('/home/user/hannah/sft/modello.npz'); P = []
FORTE = re.compile(r"\b(love|hate|died|death|lost|cancer|divorc\w*|marri\w*|baby|sick|scared|afraid|dream\w*|favou?rite|best|worst|cry|miss|fired|accident|proud|lonely|depress\w*|anxi\w*)\b", re.I)
for f in ('valid', 'test'):
    for l in open(f'/home/user/v692/dati/msc_{f}.jsonl'):
        d = json.loads(l); S = d['sessions']
        if len(S) < 4: continue
        for w in (1, 2):
            F = []
            for s in S[:3]:
                for p in s['personas']:
                    if int(p['speaker'][-1]) == w: F += [t for t in p['text'] if 3 <= len(t.split()) <= 25 and t not in F]
            D = [t['text'] for s in S[3:] for t in s['dialogue'] if int(t['speaker'][-1]) == w and len(t['text'].split()) >= 4]
            if len(F) >= 14 and len(D) >= 5: P.append((F[:40], D))
P = P[:240]; T = [t for F, D in P for t in F + D]; u = {t: i for i, t in enumerate(dict.fromkeys(T))}; L = list(u); print(len(P), 'persone,', len(L), 'frasi'); X = []
for i in range(0, len(L), 4096): Xu, Xp, _ = A.matrici([dict(u=t, p='', r=t) for t in L[i:i + 4096]]); X.append(m.codifica_contesto(Xu, Xp))
X = np.concatenate(X).astype(np.float32); X = (X - X.mean(0)) / X.std(0); X /= np.linalg.norm(X, axis=1, keepdims=True); q = []
with open(sys.argv[1], 'wb') as o:
    o.write(struct.pack('ii', len(P), X.shape[1]))
    for F, D in P:
        V = X[[u[t] for t in F]]; Z = X[[u[t] for t in D]]; c = (V @ Z.T).max(1); q += c.tolist(); o.write(struct.pack('i', len(F))); o.write(V.tobytes()); o.write(np.array([.6 if FORTE.search(t) else .1 for t in F], np.float32).tobytes()); o.write(c.astype(np.float32).tobytes())
json.dump([F for F, _ in P], open(sys.argv[1] + '.json', 'w')); print('coseno col dopo, quantili', np.quantile(q, [.1, .5, .8, .9]).round(2))
