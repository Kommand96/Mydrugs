#!/bin/bash
# girtab.sh n L g [n L g …]: esito e contatti di sequenze di passi tutti uguali
while [ $# -ge 3 ]; do echo "$1 $2 $3"; shift 3; done | xargs -P 4 -I{} bash -c 'o=$(mktemp /dev/shm/tmp/gtXXXX); timeout 60 /dev/shm/tmp/gira c {} > $o; echo "passi/L/g {}: $(tail -5 $o | grep esito) t $(tail -6 $o | head -1 | cut -c1-6) contatti $(grep -c "<" $o) primo>0.03 $(grep -m1 "max 0.0[3-9]\|max 0.[1-9]" $o | cut -c1-30)"; rm $o'
