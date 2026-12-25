# quanto si può prevedere del livello successivo con più contesto: catene di ordine 1-4 e una piccola GRU; stessi 4705 passaggi (sviluppo) e 4622 (test) della rete a impulsi
import json,torch,torch.nn as nn,numpy as np,time,sys
torch.set_num_threads(4); torch.manual_seed(1)
C=json.load(open('/home/user/joi65/lcn/corpus_lcn.json'))
def eventi(R):
    for r in R:
        q=[0]+[x[0] for x in r]+[10]
        for i in range(len(q)-1):
            if q[i]!=q[i+1] and q[i]!=10: yield q[:i+1],q[i+1]
from collections import defaultdict
def ngram(K):
    N=[defaultdict(lambda:np.zeros(11)) for _ in range(K+1)]
    for h,c in eventi(C['train']):
        for k in range(1,K+1): N[k][tuple(h[-k:])][c]+=1
    def p(h):
        b=h[-1]; pr=np.ones(11); pr[0]=0; pr[b]=0; pr/=pr.sum()
        for k in range(1,K+1):
            if k>len(h): break
            n=N[k].get(tuple(h[-k:])); 
            if n is not None: pr=(n+8*pr)/(n.sum()+8)
        return pr
    out=[]
    for s in('dev','test'):
        L=[(np.log(p(h)[c]),p(h).argmax()==c) for h,c in eventi(C[s])]; out+=[round(float(np.mean([x[0] for x in L])),4),round(float(np.mean([x[1] for x in L])),4)]
    return out
for K in(1,2,3,4,6): print('catena ordine',K,'sviluppo ll/acc, test ll/acc',ngram(K),flush=True)
def dati(R):
    L=max(len(r) for r in R)+2; X=torch.zeros(len(R),L,2,dtype=torch.long); Y=torch.full((len(R),L),-1)
    for i,r in enumerate(R):
        q=[0]+[x[0] for x in r]+[10]; w=[0]+[min(x[1],7) for x in r]
        for t in range(len(q)-1):
            X[i,t,0]=q[t]; X[i,t,1]=w[t]
            if q[t]!=q[t+1]: Y[i,t]=q[t+1]
    return X,Y
class G(nn.Module):
    def __init__(s,h,parole=True): super().__init__(); s.a=nn.Embedding(11,32); s.b=nn.Embedding(8,16); s.g=nn.GRU(48,h,batch_first=True); s.o=nn.Linear(h,11); s.pp=parole; s.d=nn.Dropout(.1)
    def forward(s,X):
        w=X[...,1] if s.pp else X[...,1]*0
        z=s.o(s.d(s.g(torch.cat([s.a(X[...,0]),s.b(w)],-1))[0])); m=torch.zeros_like(z,dtype=torch.bool); m[...,0]=True; m.scatter_(-1,X[...,:1],True); return z.masked_fill(m,-1e9)
Xt,Yt=dati(C['train']); V={s:dati(C[s]) for s in('dev','test')}; lung=(Yt.shape[1]-(Yt.flip(1)>=0).int().argmax(1))
for h,pp in((32,False),(128,False),(128,True)):
    t0=time.time(); m=G(h,pp); op=torch.optim.AdamW(m.parameters(),4e-3); n=3*len(Xt)//256; sc=torch.optim.lr_scheduler.OneCycleLR(op,6e-3,total_steps=n+3); ord_=torch.argsort(lung+torch.rand(len(lung)))
    for ep in range(3):
        fasci=list(ord_.split(256)); 
        for j in torch.randperm(len(fasci)).tolist():
            ix=fasci[j]; l=int(lung[ix].max()); z=m(Xt[ix,:l]); lo=nn.functional.cross_entropy(z.reshape(-1,11),Yt[ix,:l].reshape(-1),ignore_index=-1); op.zero_grad(); lo.backward(); op.step(); sc.step()
    m.eval(); o=[]
    with torch.no_grad():
        for s in V:
            X,Y=V[s]; z=m(X).log_softmax(-1); k=Y>=0; o+=[round(float(z[k].gather(1,Y[k][:,None]).mean()),4),round(float((z[k].argmax(1)==Y[k]).float().mean()),4)]
    print('GRU',h,'con numero di parole' if pp else 'solo livelli',o,sum(p.numel() for p in m.parameters()),'pesi','%.0fs'%(time.time()-t0),flush=True)
