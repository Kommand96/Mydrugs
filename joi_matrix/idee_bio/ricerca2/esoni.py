# Splicing: la banca tagliata in frasi («esoni»), codificate con il codificatore delle risposte della 6.5.5
import sys, os, gzip, json, struct, time, re, numpy as np
sys.path[:0]=['/home/user/mydrugs/joi_matrix/sft/strumenti','/home/user/mydrugs/joi_matrix/sinergia70/strumenti']
import addestra as A, caratteristiche as C; from pezzi import pezzi
from concurrent.futures import ProcessPoolExecutor
S='/home/user/hannah/sft/'
def fai(L):
    os.environ['OMP_NUM_THREADS']='1'; meta=A.Modello.carica(S+'modello.npz'); z=json.loads(gzip.open(S+f'esportato/banca_{L}.json.gz').read()); T,FO,F=z['testi'],z['fonti'],z['F']; ex={}; n1=0
    for t,f in zip(T,FO):
        if F[f]=='prosocial': continue
        p=pezzi(t); n1+=len(p)>1
        for k,x in enumerate(p):
            w=len(x.split())
            if w<1 or w>30: continue
            q=C.normalizza(x).strip(); e=ex.setdefault(q,[x,0,0,0]); e[1]+=1; e[2]+=k==0; e[3]+=k==len(p)-1
    E=list(ex.values()); X=[dict(u='x',p='',r=e[0]) for e in E]; R=[]
    for a in range(0,len(X),20000): _,_,Xr=A.matrici(X[a:a+20000]); R.append(meta.codifica_risposta(Xr).astype(np.float16))
    np.savez(f'esoni_{L}.npz',R=np.concatenate(R)); json.dump(E,open(f'esoni_{L}.json','w'),ensure_ascii=False); return L,len(T),n1,len(E)
if __name__=='__main__':
    t=time.time()
    with ProcessPoolExecutor(3) as p:
        for r in p.map(fai,['it','en','es','fr','de','nl','pt']): print(r,round(time.time()-t),flush=True)
