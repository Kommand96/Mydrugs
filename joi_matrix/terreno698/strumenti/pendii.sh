# pendii.sh <programma> <cartella> "pendenze" "direzioni" [seme] [strada m]: cammino pensato su piani inclinati; direzione 0 in salita, 180 in discesa, 90 di traverso. Parte girata verso la meta
mkdir -p $2; S=${5:-1}; for p in $3; do for d in $4; do python3 -c "
import math; d=$d*math.pi/180; x,y=math.sin(d)*${6:-1.5},math.cos(d)*${6:-1.5}; print($S,0,0,math.atan2(x,-y),1,x,y)" > $2/s_${p}_$d.txt; echo $p $d; done; done | nice xargs -P ${PAR:-4} -L 1 sh -c "PENSA=1 $1 p:\$0:90:0 $2/s_\$0_\$1.txt 1 2 > $2/r_\$0_\$1.txt 2>&1"; echo fatto > $2/fatto
