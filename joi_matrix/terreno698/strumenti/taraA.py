# ricerca (CMA-ES) sui parametri del rialzarsi.  taraA.py <prova: args di alza separati da ;> <semi> <gruppi> <gen> <uscita.json> [partenza.json]
import sys,os,json,subprocess; sys.path.insert(0,'/dev/shm/py')
import numpy as np, cma
from concurrent.futures import ThreadPoolExecutor
CASI=[c.split() for c in sys.argv[1].split(';')]; SEMI=[int(x) for x in sys.argv[2].split(',')]; G=sys.argv[3].split(','); GEN=int(sys.argv[4]); OUT=sys.argv[5]
POSE=['alte','peso','passa1','passa2','passa3','passa4','mezza','spinge0','spinge1','spinge2','stacca','unita']
T={'su':['A_TSP0','A_TSP1','A_TSP2','A_TSTA','A_TUNI','A_DCM2','A_OLTRE2','A_PLAT2','A_S2','A_ANTI2'],'piede':['A_TPESO','A_TPASSA','A_TMEZZA','A_S1','A_DCM','A_OLTRE','A_ANTI','A_PARIA','A_PGAMBA','A_WF','A_WFZ','A_KD','A_WPOS','A_WROT'],'alte':['A_TALTE','A_MANI','A_TBAMB','A_TGOM'],'w':['A_WPOS','A_WROT','A_TETTO','A_PMANO','A_PPUNTA']}
BASE={'A_TSP0':.5,'A_TSP1':.35,'A_TSP2':.35,'A_TSTA':.25,'A_TUNI':.3,'A_TPESO':.5,'A_TPASSA':.11,'A_TMEZZA':.13,'A_SEGUE':0,'A_OLTRE':.06,'A_ANTI':.01,'A_PARIA':5,'A_PGAMBA':2,'A_WF':.18,'A_WFZ':.05,'A_KD':2.5,'A_AMAX':.26,'A_DCM2':.1,'A_OLTRE2':.08,'A_PLAT2':0,'A_S2':.03,'A_ANTI2':.005,'A_PLAT':0,'A_S1':.055,'A_DCM':.13,'A_TALTE':.9,'A_MANI':.5,'A_TBAMB':1.2,'A_TGOM':1.6,'A_WPOS':1,'A_WROT':3,'A_TETTO':.25,'A_PMANO':1,'A_PPUNTA':1}
ADD={'A_PLAT':.02,'A_ANTI':.015,'A_PLAT2':.02,'A_ANTI2':.02}; PP={'su':['spinge0','spinge1','spinge2','stacca','unita'],'piede':['peso','passa1','passa2','passa3','passa4','mezza'],'alte':['alte'],'w':[]}
start=json.load(open(sys.argv[6])) if len(sys.argv)>6 else {'par':dict(BASE),'dp':[[0]*10 for _ in POSE]}
start['dp']=[list(r)+[0]*(10-len(r)) for r in start['dp']]
for k in BASE: start['par'].setdefault(k,BASE[k])
VAR=[('t',k) for g in G for k in T[g]]+[('p',POSE.index(p),j) for g in G for p in PP[g] for j in range(10) if j<6 or g!='su' or p in('spinge0','spinge1','spinge2')]
def fatti(x):
    par=dict(start['par']); dp=[list(r) for r in start['dp']]
    for v,z in zip(VAR,x):
        if v[0]=='t': par[v[1]]=par[v[1]]+ADD[v[1]]*z if v[1] in ADD else par[v[1]]*float(np.exp(.35*z))
        else: dp[v[1]][v[2]]+=(8 if v[2]<3 else 4 if v[2]<6 else 12)*z
    return par,dp
PROG=os.environ.get('PROG','/dev/shm/tmp/alza')
def uno(a):
    par,dp,c,s=a; e=dict(os.environ,UNO='1',PASSI=os.environ.get('PASSI','450'),A_DP=','.join('%.3f'%z for r in dp for z in r),**{k:'%.4f'%v for k,v in par.items()})
    if s: e['SEME']=str(s)
    try: o=subprocess.run([PROG]+c,env=e,capture_output=True,text=True,timeout=60).stdout
    except subprocess.TimeoutExpired: return 9.
    v=[l for l in o.split('\n') if l.startswith('voto')]; return float(v[0].split()[1]) if v else 9.
def main():
    N=len(VAR); es=cma.CMAEvolutionStrategy(np.zeros(N),float(os.environ.get('SIG','.35')),{'popsize':int(os.environ.get('POP',4+int(3*np.log(N)))),'verbose':-9,'seed':1,'CMA_diagonal':N>25}); best=(1e9,None)
    with ThreadPoolExecutor(int(os.environ.get('NP',4))) as ex:
        for g in range(GEN):
            X=es.ask(); J=[(i,(*fatti(x),c,s)) for i,x in enumerate(X) for c in CASI for s in SEMI]; R=list(ex.map(uno,[j for _,j in J])); V=np.zeros(len(X)); ok=np.zeros(len(X))
            for (i,_),r in zip(J,R): V[i]+=r/(len(CASI)*len(SEMI)); ok[i]+=r<1
            V+=.004*np.array([np.sum(np.square(x)) for x in X]); es.tell(X,V); b=int(np.argmin(V))
            if V[b]<best[0]: best=(V[b],X[b]); p,d_=fatti(X[b]); json.dump({'par':p,'dp':d_,'f':float(V[b]),'ok':int(ok[b])},open(OUT,'w'))
            print(g,'migliore %.3f (%d/%d) media %.3f  assoluto %.3f'%(V[b],ok[b],len(CASI)*len(SEMI),V.mean(),best[0]),flush=True)
main()
