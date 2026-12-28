#!/usr/bin/env python3
# Joi 7.0 — vettori (trovatore 6.5.9) di battute e pezzi, una volta sola. Uso: python3 vettori700.py cartella lingua…     GPL-3.0.
import json, os, sys, numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [Q, os.path.join(Q, '..', '..', 'relazione692', 'strumenti')]
from pezzi import pezzi; from vettori692 import frasi
D = sys.argv[1]
for L in sys.argv[2:]:
    R = json.load(open(f'{D}/c_{L}.json')); ix = {}; no = lambda t: ix.setdefault(t, len(ix)); E = []
    for x in R: E.append(dict(sp=x['sp'], f=x['f'], u=no(x['u']), p=no(x['p']) if x['p'] else -1, c=[[no(z) for z in pezzi(c)[:4]] for c in x['c']], cos=x['cos']))
    T = list(ix); V = frasi(T, voce=True); np.save(f'{D}/v_{L}.npy', V.astype(np.float16)); json.dump(dict(T=T, E=E), open(f'{D}/e_{L}.json', 'w'), ensure_ascii=False); print(L, len(R), 'esempi', len(T), 'testi', flush=True)
