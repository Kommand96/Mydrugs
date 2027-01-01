# v.sh <json> <fase> <arrivo> <dopo> <stati...>
j=$1; f=$2; a=$3; t=$4; shift 4; bash /home/user/v698/con.sh $j ${PG:-/dev/shm/tmp/voto} ${GP:-0 0 0} $f $a $t "$@"
