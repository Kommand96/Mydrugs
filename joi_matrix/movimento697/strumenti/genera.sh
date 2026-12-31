#!/bin/bash
# genera.sh <da> <a> <processi>: sessioni di movimenti, in file esp/m<k>.txt
D=$1; A=$2; P=$3; for k in $(seq 0 $((P-1))); do (for s in $(seq $((D+k)) $P $((A-1))); do /dev/shm/tmp/genera /dev/shm/corpo_dati $s 1 /home/user/v697/esp/m$k.txt 2>/dev/null; done) & done; wait; echo finito
