# Prove rapide sui 640 candidati votati: (1) punteggio corretto come in BLAST (fondo per frase, E-value); (2) consenso come in un allineamento multiplo; (3) filtro «non-sé» per la vita inventata
import sys, os, gzip, struct, time
sys.path[:0]=['/home/user/mydrugs/joi_matrix/sft/strumenti','.']
import addestra as A, caratteristiche as C
from misura import *
S_='/home/user/hannah/sft/'; meta=A.Modello.carica(S_+'modello.npz'); t0=time.time(); g=np.random.default_rng(5)
H={i:np.where(X[i],0,V[i]) for i in S}; out={}
for L in sorted({R[i]['L'] for i in S}):
    z=json.loads(gzip.open(S_+f'esportato/banca_{L}.json.gz').read()); T=z['testi']; v=gzip.open(S_+f'esportato/vettori_{L}.bin.gz').read(); N,k=struct.unpack('<II',v[:8])
    B=(np.frombuffer(v,np.int8,N*k,8+4*N).reshape(N,k)*np.frombuffer(v,np.float32,N,8)[:,None]).astype(np.float32); ix={C.normalizza(t).strip():j for j,t in enumerate(T)}
    # fondo: battute vere di altri (validazione), che non c'entrano con questi messaggi
    P=[x for x in A.coppie([L])[L] if x['split']=='val' and x['fonte']!='prosocial']; P=[P[j] for j in g.permutation(len(P))[:1500]]
    for x in P: x['p']=''
    Xu,Xp,Xr=A.matrici(P); F=meta.codifica_contesto(Xu,Xp)
    I=[i for i in S if R[i]['L']==L]; Mx=[dict(u=R[i]['q'],p='',r='x') for i in I]; Yu,Yp,_=A.matrici(Mx); Q=meta.codifica_contesto(Yu,Yp)
    for q,i in zip(Q,I):
        J=[ix.get(C.normalizza(c['t']).strip(),-1) for c in R[i]['cand']]; ok=np.array(J)>=0; s=B@q; f=F@B[J].T                         # f: fondo di ogni candidata
        mu,sd=f.mean(0),f.std(0); topk=np.sort(f,0)[-10:].mean(0); r=np.array(J); cand=B[r]; sim=cand@cand.T
        out[i]=dict(cos=s[r],z=(s[r]-mu)/sd,csls=2*s[r]-topk,rango=(f>=s[r]).mean(0),cons=(sim.sum(1)-1)/(len(r)-1),q=q,cand=cand,ok=ok,zq=(s[r][0]-s.mean())/s.std(),stacco=s[r][0]-np.sort(s)[-200:].mean())
    print(L,N,len(I),round(time.time()-t0),flush=True)
import pickle; pickle.dump(out,open('bio.pkl','wb'))
