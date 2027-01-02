# dieci.sh [env file]: i dieci pendii del tuner
export F=${1:-/dev/shm/tmp/migliore.env}
printf '%s\n' "8 0 0 0" "12 0 2 0" "16 0 0 0" "20 0 0 0" "10 90 1 0" "14 -90 0 0" "12 45 0 0" "15 -135 2 0" "6 20 3 0" "25 180 0 0" "10 0 2 90" "10 90 2 -90" | xargs -P 4 -L 1 sh -c 'bash /dev/shm/tmp/qd.sh $0 $1 $2 $3 $F' | sort | cut -c1-90
