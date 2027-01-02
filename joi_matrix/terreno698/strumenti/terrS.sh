# terrS.sh <env file> <primo seme> <quanti> [seme terreno]: come nella pagina, con la strada scelta dal sentiero
R=/home/user/mydrugs/joi_matrix/terreno698/strumenti; Z=${4:-1}
for t in prato colline dune sassi gradini riva; do [ -f /dev/shm/tmp/terr/${t}_$Z.bin ] || node $R/scrivi_terreno.js $t $Z /dev/shm/tmp/terr/${t}_$Z.bin > /dev/null; node $R/strade698.js $t $Z $2 $3 > /dev/shm/tmp/st_$t.txt; done
for t in colline dune sassi gradini prato riva; do echo $t; done | nice xargs -P 4 -I{} sh -c "env $(cat $1) /dev/shm/tmp/camm /dev/shm/tmp/terr/{}_$Z.bin /dev/shm/tmp/st_{}.txt $3 > /dev/shm/tmp/cm_{}.txt 2>&1"
for t in prato colline dune sassi gradini riva; do tail -1 /dev/shm/tmp/cm_$t.txt | sed 's#.*terr/##'; grep "CADUTA\|ferm" /dev/shm/tmp/cm_$t.txt | cut -c1-110; done
