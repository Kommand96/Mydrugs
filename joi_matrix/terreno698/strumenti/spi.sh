# spi.sh <json> "angoli" "newton" : in piedi, una spinta di 0,25 s la butta giù; poi pensa e si rialza
cd /dev/shm/tmp; for a in $2; do for s in $3; do echo "$a $s"; done; done | xargs -P 4 -L 1 sh -c 'SEME=$(($2+$1)) SECONDI=${SECONDI:-900} bash /home/user/v698/con.sh '$1' ./pensa ${CA:-0 0 0} s $1 $2 | sed -u "s/^/a$1 N$2: /"' _
