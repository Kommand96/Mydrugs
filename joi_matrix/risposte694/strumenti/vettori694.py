#!/usr/bin/env python3
# Joi 6.9.4 — i vettori del trovatore 6.5.9 per gli esempi e per i messaggi di sviluppo di una lingua. Uso: python3 vettori694.py cartella lingua [fili]. GPL-3.0.
import sys, os, json, numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(Q, '..', '..', 'relazione692', 'strumenti'), os.path.join(Q, '..', '..', 'sinergia70', 'strumenti')]
import torch; from vettori692 import frasi; D, L = sys.argv[1:3]
R = [x['t'] for x in json.load(open(f'{D}/d/d_{L}.json'))]; E = json.load(open(f'{D}/tr/dev_en.json')); V = {t: t for t in E} if L == 'en' else json.load(open(f'{D}/tr/dev_{L}.json')); V = [V[t] for t in E]
X = frasi(R + V, voce=True).astype(np.float16); np.save(f'{D}/d/v_{L}.npy', X[:len(R)]); np.save(f'{D}/d/w_{L}.npy', X[len(R):]); json.dump(V, open(f'{D}/d/t_{L}.json', 'w'), ensure_ascii=False)
