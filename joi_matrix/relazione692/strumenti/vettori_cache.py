#!/usr/bin/env python3
# Joi 6.9.2 — calcola una volta sola i vettori delle frasi di un file di esempi. GPL-3.0.   Uso: python3 vettori_cache.py esempi.json vettori.npy
import json, sys, numpy as np, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from vettori692 import frasi
R = json.load(open(sys.argv[1])); np.save(sys.argv[2], frasi([r['t'] if isinstance(r, dict) else r for r in R], voce=True).astype(np.float16))
