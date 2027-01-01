#!/bin/bash
# tempi.sh <giri> <prova...>: minimo e mediana (su più giri alternati) dei ms per passo, in cammino
N=$1; shift; for i in $(seq $N); do for p in "$@"; do r=$( (cat /dev/shm/tmp/KB.txt; printf "cammina 6 .25 0\ngira 0\n") | $( [[ $p == *.js ]] && echo node ) $p 2>&1 | head -1 | sed 's/.*maestro \([0-9.]*\) riflessi+pmc(rif) \([0-9.]*\) fisica \([0-9.]*\).*constraint \([0-9.]*\).*pos_kinematics \([0-9.]*\).*/\1 \2 \3 \4 \5/'); echo "$(basename $p) $r"; done; done | python3 -c "
import sys,collections; D=collections.defaultdict(list)
for l in sys.stdin: p=l.split(); D[p[0]].append([float(x) for x in p[1:]])
for k,v in D.items():
    t=sorted(a[0]+a[1]+a[2] for a in v); z=list(zip(*v)); print('%-14s totale min %.2f med %.2f | min maestro %.2f rif %.2f fisica %.2f vincoli %.2f cinem %.2f'%(k,t[0],t[len(t)//2],*[min(c) for c in z]))"
