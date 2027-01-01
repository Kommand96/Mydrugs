# ricerca (CMA-ES diagonale) sui parametri di una parte del rialzarsi, e misura di quante variazioni a caso riescono.
# taraB.py <stati separati da ,> <gruppo> <gen> <uscita.json> <partenza.json>   ambiente: PROG POP SIG NP PASSI MIRA FASE SOGLIA; gen=0: solo la quota di riusciti attorno alla partenza
import sys,os,json,subprocess; sys.path.insert(0,'/dev/shm/py')
import numpy as np
from concurrent.futures import ThreadPoolExecutor
ST=sys.argv[1].split(','); G=sys.argv[2].split(','); GEN=int(sys.argv[3]); OUT=sys.argv[4]; st=json.load(open(sys.argv[5])); E=os.environ
LOG={'mani':dict(A_TCHI=1.46,A_TMAN=1,A_TMP=1.,A_TMD=.3,A_TMS=.35,A_TMR=.4,A_TMZ=1.5,A_MLASC=.5,A_VUOTO=.1,A_PARIA=5,A_PGAMBA=2,A_WF=.18,A_WFZ=.05,A_KD=2.5,A_KZ=60,A_WPOS=1,A_WROT=3,A_PMANO=1,A_PBRA=3,A_TRAC=.6,A_MPA=.02,A_MAL=.05,A_KMAN=4,A_WPM=.1,A_TMPO=.3),
 'su':dict(A_TSP0=.5,A_TSP1=.35,A_TSP2=.35,A_TSTA=.25,A_TUNI=.3,A_DCM2=.1,A_OLTRE2=.08,A_S2=.045)}
ADD={'mani':dict(A_CX=(0,.02),A_CY=(-.02,.02),A_MXR=(.25,.03),A_MXL=(.15,.03),A_MYPO=(.36,.05),A_TMV=(.1,.05)),'su':dict(A_PLAT2=(0,.02),A_ANTI2=(.005,.02))}
POSE=['alte','peso','passa1','passa2','passa3','passa4','mezza','spinge0','spinge1','spinge2','stacca','unita','chino','mpeso','mpassa1','mpassa2','mpassa3','mpassa4','mpianta']
PP={'mani':['mpeso','mpassa1','mpassa2','mpassa3','mpianta','mezza'],'su':['spinge0','spinge1','spinge2','stacca','unita']}; J6=(0,1,2,3,4,5) if E.get('DP','1')=='1' else ()
V=[]
for g in G: V+=[('l',k,v) for k,v in LOG[g].items()]+[('a',k,*v) for k,v in ADD[g].items()]+[('p',POSE.index(p),j) for p in PP[g] for j in J6]
par=dict(st['par']); dp=[list(r)+[0]*(10-len(r)) for r in st.get('dp',[[0]*10 for _ in POSE])]
for v in V:
    if v[0]!='p': par.setdefault(v[1],v[2])
def fatti(x):
    p=dict(par); d=[list(r) for r in dp]
    for v,z in zip(V,x):
        if v[0]=='l': p[v[1]]=p[v[1]]*float(np.exp(.35*z))
        elif v[0]=='a': p[v[1]]=p[v[1]]+v[3]*z
        else: d[v[1]][v[2]]+=(8 if v[2]<3 else 4)*z
    return p,d
PROG=E.get('PROG','/dev/shm/tmp/alza'); FASE=E.get('FASE','6'); SO=float(E.get('SOGLIA','1.5'))
def uno(a):
    (p,d),s=a; e=dict(E,UNO='1',PASSI=E.get('PASSI','1400'),MIRA=E.get('MIRA','mezza'),A_DP=','.join('%.3f'%z for r in d for z in r),**{k:'%.5f'%v for k,v in p.items()})
    try: o=subprocess.run([PROG,'0','0','0','f','/home/user/v698/stati/%s.bin'%s,FASE],env=e,capture_output=True,text=True,timeout=90).stdout
    except subprocess.TimeoutExpired: return 4.
    v=[l for l in o.split('\n') if l.startswith('voto')]; return float(v[0].split()[1]) if v else 4.
def main():
    N=len(V); rng=np.random.default_rng(int(E.get('SEMECMA','1'))); pop=int(E.get('POP','18')); mu=pop//2; w=np.log(mu+.5)-np.log(np.arange(1,mu+1)); w/=w.sum(); me=1/np.sum(w**2); m=np.zeros(N); C=np.ones(N); sg=float(E.get('SIG','.4')); ps=np.zeros(N); pc=np.zeros(N); cs=(me+2)/(N+me+5); ds=1+cs; cc=(4+me/N)/(N+4+2*me/N); c1=min(1,(N+2)/3*2/((N+1.3)**2+me)); cm=min(1-c1,(N+2)/3*2*(me-2+1/me)/((N+2)**2+me)); chi=np.sqrt(N)*(1-1/(4*N)+1/(21*N*N)); print(N,'variabili',flush=True)
    with ThreadPoolExecutor(int(E.get('NP',4))) as ex:
        for g in range(max(GEN,1)):
            Z=rng.normal(size=(pop,N)); X=m+sg*np.sqrt(C)*Z; J=[(i,s) for i in range(pop) for s in ST]; R=np.array(list(ex.map(uno,[(fatti(X[i]),s) for i,s in J]))).reshape(pop,len(ST)); F=R.mean(1); ok=R<SO
            print(g,'quota riusciti %.2f  per stato %s  migliore %.3f (%d/%d) media %.3f sigma %.2f'%(ok.mean(),' '.join('%.2f'%z for z in ok.mean(0)),F.min(),ok[F.argmin()].sum(),len(ST),F.mean(),sg),flush=True)
            if GEN==0: break
            o=np.argsort(F)[:mu]; y=np.sqrt(C)*Z[o]; yw=w@y; m=m+sg*yw; ps=(1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(w@Z[o]); hs=np.linalg.norm(ps)/np.sqrt(1-(1-cs)**(2*g+2))<(1.4+2/(N+1))*chi; pc=(1-cc)*pc+hs*np.sqrt(cc*(2-cc)*me)*yw; C=(1-c1-cm)*C+c1*pc**2+cm*(w@(y**2)); sg*=np.exp(min(1,cs/ds*(np.linalg.norm(ps)/chi-1)))
            p,d=fatti(m); json.dump({'par':p,'dp':d,'sd':(sg*np.sqrt(C)).tolist(),'var':[list(map(str,v[:3])) for v in V],'quota':float(ok.mean()),'media':float(F.mean()),'gen':g},open(OUT,'w'))
main()
