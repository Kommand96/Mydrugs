#!/usr/bin/env python3
# Joi 6.9.2 — traduce in locale (OPUS-MT) una lista inglese in una lingua. Uso: python3 traduci.py lista.json lingua uscita.json. GPL-3.0.
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sft', 'strumenti')); from traduci import Traduttore
L, l, OUT = sys.argv[1:4]; T = json.load(open(L)); V = json.load(open(OUT)) if os.path.exists(OUT) else {}; T = [t for t in T if t not in V]; M = Traduttore(l, threads=int(os.environ.get('FILI', 4))); t0 = time.time()
for i in range(0, len(T), 2048):
    b = sorted(T[i:i + 2048], key=len); V.update(zip(b, M.traduci(b))); json.dump(V, open(OUT, 'w'), ensure_ascii=False); print(l, i + len(b), len(T), round((i + len(b)) / (time.time() - t0)), 'al secondo', flush=True)
