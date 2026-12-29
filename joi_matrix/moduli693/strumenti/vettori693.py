#!/usr/bin/env python3
# Joi 6.9.3: vettori (codificatore 6.5.5) di frasi vere per le prove del corpo fungiforme. Uso: vettori693.py <uscita.f32> msc|banca_<lingua> <quante>    GPL-3.0.
import sys, json, gzip, random, numpy as np
sys.path[:0] = ['/home/user/mydrugs/joi_matrix/sft/strumenti']; import addestra as A
m = A.Modello.carica('/home/user/hannah/sft/modello.npz'); esce, che, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); random.seed(693)
if che == 'msc': T = sorted({t['text'] for l in open('/home/user/v692/dati/msc_test.jsonl') for s in json.loads(l)['sessions'] for t in s['dialogue'] if 3 <= len(t['text'].split()) <= 40})
else: T = json.loads(gzip.open(f'/home/user/hannah/sft/esportato/banca_{che[6:]}.json.gz').read())['testi']
if n < len(T): T = random.sample(T, n)
Xu, Xp, Xr = A.matrici([dict(u=t, p='', r=t) for t in T]); V = (m.codifica_contesto(Xu, Xp) if che == 'msc' else m.codifica_risposta(Xr)).astype(np.float32); V.tofile(esce); json.dump(T, open(esce + '.json', 'w')); print(V.shape, 'norma', np.linalg.norm(V, axis=1).mean().round(3))
