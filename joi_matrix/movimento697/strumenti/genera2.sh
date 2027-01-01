#!/bin/bash
# genera2.sh <da> <a> <processi> <pesi> <cartella>: sessioni in cui sceglie la rete
D=$1; A=$2; P=$3; mkdir -p $5; for k in $(seq 0 $((P-1))); do (for s in $(seq $((D+k)) $P $((A-1))); do /dev/shm/tmp/genera2 /dev/shm/corpo_dati $s 1 $5/m$k.txt $4 2>/dev/null; done) & done; wait; echo finito
