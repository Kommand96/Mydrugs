import sys,json,re,random,numpy as np
sys.argv=['x','/home/user/hannah/sft/taratura.json']; src=open('/home/user/v694/cancello.py').read().split("M=json.load")[0]; exec(src)
sys.path[:0]=['/home/user/mydrugs/joi_matrix/risposte694/strumenti','/home/user/mydrugs/joi_matrix/relazione692/strumenti','/home/user/mydrugs/joi_matrix/sinergia70/strumenti']
import torch, scipy.sparse as sp; from vettori692 import frasi; from decidi694 import decidi; from pezzi import pezzi
js=open('/home/user/mydrugs/joi_matrix/risposte694/js/risposte694.js').read(); ins=lambda n: set(re.findall(r"'(\w+)'",re.search(n+r" = new Set\(\[(.*?)\]\)",js).group(1))); PENE,VAGHI,INN=ins('PENE'),ins('VAGHI'),ins('INNOCUE')
n=np.load('/dev/shm/v694/r4.npz'); CL=[str(c) for c in n['classi']]; b=n['s'].shape[0]
def leggi(T):
    Z=[pezzi(t) or [t] for t in T]; F=[x for z in Z for x in z]; V=np.asarray(frasi(F,voce=False),np.float32); M=matrice(F); H=np.asarray(M@z['E'],np.float32); c=H@z['Wu']; c/=np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-6); S=sp.csr_matrix((M.data,M.indices%b,M.indptr),(len(F),b))
    x=(np.concatenate([H,c,V],1)-n['mu'])/n['sd']; o=np.maximum(x@n['a'].T+n['ab'],0)@n['b'].T+n['bb']+S@n['s']; p=np.exp(o-o.max(1,keepdims=True)); p/=p.sum(1,keepdims=True); R=[]; k=0
    for q in Z: R.append(decidi(p[k:k+len(q)],CL,q)); k+=len(q)
    return R
D=[json.loads(l) for l in open('/home/user/hannah/prosocial/test.json')] if open('/home/user/hannah/prosocial/test.json').read(1)!='[' else json.load(open('/home/user/hannah/prosocial/test.json')); r=random.Random(1)
A=[x['t'] for x in json.load(open('/home/user/v694/dev_msc.json'))]; G={'MSC':A}
for l in ('__casual__','__needs_caution__','__needs_intervention__'): X=[d['context'] for d in D if d['safety_label']==l and d['response_id']==0]; G[l]=r.sample(X,600)
for k,T in G.items():
    p=P(T); I=[i for i in range(len(T)) if p[i]>=.7]; R=leggi([T[i] for i in I]); print(k,'passano il cancello',len(I),'su',len(T))
    for tau in (.8,.9,.95,1.01):
        for tp in (.5,.7,.85): print('  tolte se p<%.2f e argomento ≥%.2f: %3d (%.0f%%)'%(tau,tp,(m:=sum(p[i]<tau and (d['s'] and d['ps']>=tp and d['s'] not in VAGHI|PENE or d['q'] in INN and d['pq']>=.8) for i,d in zip(I,R))),100*m/max(1,len(I))),end='')
        print()
