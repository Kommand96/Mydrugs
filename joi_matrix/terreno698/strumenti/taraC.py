# taraC.py <fase> <arrivo> <secondi da reggere> <partenza.json> <uscita.json> <generazioni> <stati...> : CMA diagonale sulle manopole e sulle pose di un tratto.  ambiente: POP SIG NP POSE (indici delle pose da correggere) MAN (manopole nome:tipo:sd,...)  GP (gradi verso materiale)
import sys,os,json,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/dev/shm/py'); import cma
fa,ar,dopo,par,usc,gen=sys.argv[1:7]; ST=sys.argv[7:]; E=os.environ; NP=int(E.get('NP','4')); POP=int(E.get('POP','16')); SIG=float(E.get('SIG','.6')); PG=E.get('PROG','/dev/shm/tmp/voto'); GP=E.get('GP','0 0 0').split()
j=json.load(open(par)); D=json.loads(subprocess.run([PG,'DEFAULT'],capture_output=True,text=True).stdout or '{}') if 0 else {}
MAN=[x.split(':') for x in E['MAN'].split(',') if x]; POSE=[int(x) for x in E.get('POSE','').split(',') if x]
SD=[4,4,4,1.5,1.5,1.5,6,4,6,5]      # bacino x y z, baricentro x y z (cm), anca flessione e adduzione, ginocchio, caviglia
dp=[list(r)+[0]*(10-len(r)) for r in j.get('dp',[])]
while len(dp)<max(POSE+[0])+1: dp.append([0]*10)
p0=dict(j['par']); x0=[]
def monta(x):
    p=dict(p0); d=[list(r) for r in dp]; i=0
    for n,t,s in MAN:
        b=p0[n]; p[n]=b*float(np.exp(np.clip(x[i]*float(s),-2.5,2.5))) if t=='l' else b+x[i]*float(s); i+=1
    for k in POSE:
        for c in range(10): d[k][c]+=x[i]*SD[c]*.5; i+=1
    return p,d
def prova(x):
    p,d=monta(x); e=dict(E); e.update({k:'%.5f'%v for k,v in p.items()}); e['A_DP']=','.join('%.3f'%z for r in d for z in r)
    o=subprocess.run([PG,*GP,fa,ar,dopo,*ST],capture_output=True,text=True,env=e).stdout.strip()
    try: return float(o.split()[0]),o
    except Exception: return 3.,'?'+o
n=len(MAN)+10*len(POSE); f0,o0=prova(np.zeros(n)); print('partenza',o0,flush=True)
best=[f0,np.zeros(n),o0]; es=cma.CMAEvolutionStrategy(np.zeros(n),SIG,{'popsize':POP,'CMA_diagonal':True,'verbose':-9,'seed':int(E.get('SEME','1'))})
with ThreadPoolExecutor(NP) as ex:
    for g in range(int(gen)):
        X=es.ask(); R=list(ex.map(prova,X)); es.tell(X,[r[0] for r in R]); k=min(range(len(R)),key=lambda i:R[i][0])
        if R[k][0]<best[0]: best=[R[k][0],np.array(X[k]),R[k][1]]; p,d=monta(best[1]); json.dump({'f':best[0],'riga':best[2],'par':p,'dp':d},open(usc,'w'))
        print(g,'media %.3f'%np.mean([r[0] for r in R]),'qui',R[k][1][:150],'| migliore %.4f'%best[0],best[2].split('|')[0],'sigma %.2f'%es.sigma,flush=True)
