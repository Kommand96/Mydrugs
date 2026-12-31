#!/bin/bash
# vaitab.sh <L> <gira> : 8 mete, quante ne raggiunge (tre alla volta)
R=$(mktemp -d /dev/shm/tmp/vtXXXX); un() { timeout 60 ${VITA:-/dev/shm/tmp/vita} /dev/shm/tmp/prev1.bin 30 3 $4 $5 | grep tipo | head -1 > $1/$6; }; export -f un
printf '%s\n' "0.0 -2.0 0" "1.2 -1.5 1" "-1.2 -1.5 2" "1.5 0 3" "-1.5 0 4" "-1.5 0.8 5" "0 1.5 6" "1.0 1.0 7" | LU=$1 GI=$2 xargs -P 4 -I{} bash -c "un $R $1 $2 {}"
echo "L $1 gira $2 AE $AE AP $AP ALLARGA $ALLARGA CHIUDE $CHIUDE: $(cat $R/* | grep -c fatto)/8 $(for i in 0 1 2 3 4 5 6 7; do grep -q fatto $R/$i && echo -n "$(cut -c1-7 $R/$i)ok" || echo -n "$(cut -c1-7 $R/$i)CADE"; done)"; rm -r "$R"
