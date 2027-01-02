# tutti.sh <seme terreno> <primo seme> <quanti> <cartella>: i sei terreni, strada pensata
R=/home/user/mydrugs/joi_matrix/terreno698/strumenti; Z=$1; O=$4; mkdir -p $O /dev/shm/tmp/terr; T="${TERR:-colline gradini dune sassi prato riva}"
for t in $T; do [ -f /dev/shm/tmp/terr/${t}_$Z.bin ] || node $R/scrivi_terreno.js $t $Z /dev/shm/tmp/terr/${t}_$Z.bin > /dev/null; node $R/strade698.js $t $Z $2 $3 > $O/st_$t.txt; done
for i in $(seq 1 $3); do for t in $T; do sed -n ${i}p $O/st_$t.txt > $O/u_$t$i.txt; echo $t $i; done; done | nice xargs -P 4 -L 1 sh -c "env $(cat ${E:-/dev/shm/tmp/migliore.env}) PENSA=1 ${B:-/dev/shm/tmp/camp} /dev/shm/tmp/terr/\$0_$Z.bin $O/u_\$0\$1.txt 1 > $O/r_\$0\$1.txt 2>&1"; echo fatto > $O/fatto
