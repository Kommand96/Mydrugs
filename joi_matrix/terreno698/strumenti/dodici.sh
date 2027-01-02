# dodici.sh <programma> <cartella> "angoli" "semi" [secondi]
mkdir -p $2; cd /dev/shm/tmp; for s in $4; do for a in $3; do echo $s $a; done; done | nice xargs -P 4 -L 1 sh -c "SEME=\$0 SCOSSA=\$0 SECONDI=${5:-900} $1 ${CA:-0 0 0} g \$1 > $2/g\$1_\$0.txt 2>&1"; echo fatto > $2/fatto
