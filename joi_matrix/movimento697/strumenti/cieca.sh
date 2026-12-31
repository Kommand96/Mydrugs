#!/bin/bash
# le 18 prove cieche, 4 alla volta: cieca.sh <nat.js> <uscita>
cd /dev/shm/tmp; for g in "0 4 8 12" "1 5 9 13 17" "2 6 10 14" "3 7 11 15 16"; do (node $1 /dev/shm/corpo_dati $g 2>/dev/null > $2.$(echo $g | cut -d' ' -f1)) & done; wait; cat $2.[0-3] | sort -t: -k2 -n > $2; rm $2.[0-3]
python3 - $2 <<'P'
import json,sys
V={0:.6742,1:0,2:0}
for l in open(sys.argv[1]):
    r=json.loads(l); print(r['i'],'CADE %.2f'%r['durata'] if r['caduta'] else 'in piedi','errore %.3f'%r['errore_rms_gradi'],'iter %.1f'%r['iterazioni_medie'],'ms %.1f'%r['ms_totale'])
P
