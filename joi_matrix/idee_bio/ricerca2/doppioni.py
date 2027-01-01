# Ridondanza della banca (idea MMseqs2/CD-HIT): quante frasi hanno già una quasi gemella?
import sys, json, gzip, numpy as np
sys.path[:0]=['/home/user/mydrugs/joi_matrix/sft/strumenti']; import addestra as A
meta=A.Modello.carica('/home/user/hannah/sft/modello.npz'); T=json.loads(gzip.open('/home/user/hannah/sft/esportato/banca_it.json.gz').read())['testi']; R=[]
for a in range(0,len(T),20000): _,_,x=A.matrici([dict(u='x',p='',r=t) for t in T[a:a+20000]]); R.append(meta.codifica_risposta(x).astype(np.float32))
R=np.concatenate(R); R/=np.linalg.norm(R,axis=1,keepdims=True)+1e-9; m=np.zeros(len(R),np.float32); j=np.zeros(len(R),int); g=np.random.default_rng(1); ix=np.sort(g.choice(len(R),12000,replace=False))
for a in range(0,len(ix),2000):
    b=ix[a:a+2000]; s=R[b]@R.T; s[np.arange(len(b)),b]=-1; j[b]=s.argmax(1); m[b]=s.max(1)
v=m[ix]; print('frasi',len(R),{t:f'{100*(v>=t).mean():.0f}%' for t in (.8,.85,.9,.95)})
for t in (.8,.85,.9,.95):
    k=[i for i in ix if t<=m[i]<t+.02][:4]; print(t,[(T[i][:70],T[j[i]][:70]) for i in k])
