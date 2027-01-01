#!/bin/bash
# Joi 6.5.9: ciò che segue la codifica dei brani, un lavoro pesante alla volta. GPL-3.0.  Uso: dopo_codifica.sh <numero del processo di codifica>
set -e; Q=$(cd "$(dirname "$0")" && pwd); V=${JOI_V659:-/home/user/v659}
while kill -0 "$1" 2>/dev/null; do sleep 10; done
python3 - "$V" <<'P'
import sys, os, pickle
V = sys.argv[1]; R = pickle.load(open(V + '/brani_scelti.pkl', 'rb')); a, b = len(os.listdir(V + '/vett')), -(-len(R) // 4000); print('pezzi', a, 'su', b); sys.exit(a != b)
P
date -u; OMP_NUM_THREADS=4 python3 -u "$Q/esporta_testi.py" pagina
while pgrep -f 'voci_quotidiane.py scarica' >/dev/null; do sleep 10; done
date -u; JOI=1 python3 -u "$Q/voci_quotidiane.py" pagina; date -u
for k in 0 1 2 3; do node --max-old-space-size=3500 "$Q/../prove/esempi.js" "$V/dom_2.json" "$V/esempi2.jsonl" $k 4 & done; wait; date -u; echo FINITO
