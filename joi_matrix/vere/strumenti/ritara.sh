#!/bin/bash
# 6.5.8: riesporta e ritara la ricerca della 6.5.7 col codificatore riaddestrato. GPL-3.0. Uso: ritara.sh <modello.npz> <cartella d'uscita>
set -e; M=$1; C=$2; Q=$(cd "$(dirname "$0")" && pwd); S=$Q/../../sapere; V=${JOI_VERE:-/home/user/vere}; export JOI_RIS=$Q/../risultati; mkdir -p "$C" "$C.comp"; [ -f "$JOI_RIS/taratura.json" ] || cp "$S/risultati/taratura.json" "$JOI_RIS/"
python3 "$S/strumenti/esporta_sapere.py" "$M" "$C" | tail -1
python3 - "$V" <<'P'
import sys, pickle, json, random
V = sys.argv[1]; U = pickle.load(open(V + '/umane.pkl', 'rb'))
for L, r in U.items(): json.dump({p: [[x[0], int(x[1]), 'umana'] for x in r if x[2] == q][:300] for p, q in (('umane', 'val'), ('umane_te', 'test'))}, open(f'{V}/prove_{L}.json', 'w'), ensure_ascii=False)
P
export JOI_SAPERE=$C
for L in en es fr de it pt nl; do for p in va fuori_va sviluppo; do echo "node $S/prove/tara_sapere.js componenti $L $p 500 $C.comp/${p}_$L.json"; done; echo "JOI_VITAE=$V node $S/prove/tara_sapere.js componenti $L umane 300 $C.comp/umane_$L.json"; done | xargs -P 3 -I{} sh -c '{}' | wc -l
# il protocollo ammette al massimo un punto perso sul sinonimo (6.5.7: 0,429)
JOI_MIN_SIN=${JOI_MIN_SIN:-0.4195} JOI_CAMPIONE=500 python3 "$S/strumenti/tara_sapere.py" "$C.comp"; python3 "$S/strumenti/esporta_sapere.py" "$M" "$C" | tail -1
