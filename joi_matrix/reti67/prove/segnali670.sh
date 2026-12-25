#!/bin/sh
# i segnali del Brain che guidano lo stile, 6.6 contro 6.7, su 12 individui: segnali670.sh brano670.js conversazione.json cartella [versioni]
D=$(dirname "$0"); mkdir -p "$3"; for v in ${4:-66 67}; do seq 1 12 | xargs -P4 -I{} sh -c "node $D/scala670.js $1 $2 $3/g{}_$v $v \$((100+{})) '' 260 >/dev/null"; done
python3 - "$3" <<'P'
import json,sys,numpy as np
R={v:[json.load(open(f'{sys.argv[1]}/g{i}_{v}.json')) for i in range(1,13)] for v in('66','67')}
for k in('converge','errore','anomalia','cancello','energia','tensione','continuita','salienza','recGain','errIngresso','temperatura','ms_passo'):
    f=lambda v:np.array([r[k][0] if isinstance(r[k],list) else r[k] for r in R[v]]); a,b=f('66'),f('67'); print(f'{k:12s} 6.6 {a.mean():7.3f} ({a.min():.2f}..{a.max():.2f})   6.7 {b.mean():7.3f} ({b.min():.2f}..{b.max():.2f})   differenza {np.mean(b-a):+.3f} ± {np.std(b-a,ddof=1)/12**.5:.3f}')
P
