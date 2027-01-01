# con.sh <risultato.json> <comando…>: esegue con i parametri trovati (quelli già dati nell'ambiente vincono)
f=$1; shift; eval $(python3 -c "
import json,sys,os; r=json.load(open('$f')); print('export A_DP='+','.join('%.3f'%z for q in r['dp'] for z in list(q)+[0]*(10-len(q)))+' '+' '.join('%s=%.4f'%(k,v) for k,v in r['par'].items() if k not in os.environ))"); "$@"
