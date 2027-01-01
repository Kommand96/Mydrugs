# gi.sh <json> "angoli" "semi" : tutta la catena da sdraiata (0 prona, 90/-90 sul fianco, 180 supina), con una piccola scossa diversa per seme
cd /dev/shm/tmp; for a in $2; do for s in $3; do echo "$a $s"; done; done | xargs -P 4 -L 1 sh -c 'SEME=$2 SCOSSA=$2 SECONDI=${SECONDI:-700} bash /home/user/v698/con.sh '$1' ${PR:-./pensa} ${CA:-0 0 0} g $1 | sed -u "s/^/g$1 s$2: /"' _
