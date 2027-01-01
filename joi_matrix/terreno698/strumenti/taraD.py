# taraD.py <fase di partenza> <arrivo> <secondi da reggere> <partenza.json> <uscita.json> <generazioni> <stati...> : come taraC, ma i motori restano accesi e la parte prima della fase SERVE si fa una volta sola
import sys,os,re,json,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from queue import Queue
sys.path.insert(0,'/dev/shm/py'); import cma
fa,ar,dopo,par,usc,gen=sys.argv[1:7]; ST=sys.argv[7:]; E=os.environ; NP=int(E.get('NP','4')); POP=int(E.get('POP','16')); SIG=float(E.get('SIG','.6')); PG=E.get('PROG','/dev/shm/tmp/voto2'); GP=E.get('GP','0 0 0').split(); SERVE=E['SERVE']
j=json.load(open(par)); MAN=[x.split(':') for x in E['MAN'].split(',') if x]; POSE=[int(x) for x in E.get('POSE','').split(',') if x]
SD=[4,4,4,1.5,1.5,1.5,6,4,6,5]; DEF=dict((a,float(b)) for a,b in re.findall(r'PROVA_\((\w+), ([-\d.]+)\)',open('/home/user/mydrugs/joi_matrix/motore_c/joi_alzata.cpp').read()))
dp=[list(r)+[0]*(10-len(r)) for r in j.get('dp',[])]
while len(dp)<32: dp.append([0]*10)
p0=dict(j['par'])
def monta(x):
    p=dict(p0); d=[list(r) for r in dp]; i=0
    for n,t,s in MAN:
        b=p0.get(n,p0.get(n[:-2],DEF.get(n[:-2],0))); p[n]=b*float(np.exp(np.clip(x[i]*float(s),-2.5,2.5))) if t=='l' else b+x[i]*float(s); i+=1
    for k in POSE:
        for c in range(10): d[k][c]+=x[i]*SD[c]*.5; i+=1
    return p,d
amb=dict(E); amb.update({k:'%.5f'%v for k,v in p0.items()}); amb['A_DP']=','.join('%.3f'%z for r in dp for z in r); amb['SERVE']=SERVE
MO=Queue()
def accendi(_): q=subprocess.Popen([PG,*GP,fa,ar,dopo,*ST],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env=amb); q.r=q.stdout.readline(); return q
with ThreadPoolExecutor(NP) as ex: Q=list(ex.map(accendi,range(NP)))
for q in Q: MO.put(q)
print('motori',Q[0].r.strip(),flush=True); NOMI=[n for n,_,_ in MAN]
def prova(x):
    p,d=monta(x); q=MO.get(); q.stdin.write(' '.join('%s %.5f'%(n,p[n]) for n in NOMI)+' | '+' '.join('%.3f'%z for r in d for z in r)+'\n'); q.stdin.flush(); o=q.stdout.readline().strip(); MO.put(q)
    return float(o.split()[0]),o
n=len(MAN)+10*len(POSE); f0,o0=prova(np.zeros(n)); print('partenza',o0,flush=True)
best=[f0,np.zeros(n),o0]; es=cma.CMAEvolutionStrategy(np.zeros(n),SIG,{'popsize':POP,'CMA_diagonal':True,'verbose':-9,'seed':int(E.get('SEME','1'))})
with ThreadPoolExecutor(NP) as ex:
    for g in range(int(gen)):
        X=es.ask(); R=list(ex.map(prova,X)); es.tell(X,[r[0] for r in R]); k=min(range(len(R)),key=lambda i:R[i][0])
        if R[k][0]<best[0]: best=[R[k][0],np.array(X[k]),R[k][1]]; p,d=monta(best[1]); json.dump({'f':best[0],'riga':best[2],'par':p,'dp':d},open(usc,'w'))
        print(g,'media %.3f'%np.mean([r[0] for r in R]),'qui',R[k][1][:170],'| migliore %.4f'%best[0],best[2].split('|')[0],'sigma %.2f'%es.sigma,flush=True)
for q in Q: q.stdin.close()
