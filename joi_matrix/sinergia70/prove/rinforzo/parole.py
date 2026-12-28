# Un modello impara dai 640 voti quali frasi della banca stanno bene con un messaggio? Convalida per messaggio (10 parti, ripetuta 5 volte). GPL-3.0.
import sys, re; sys.argv=sys.argv[:1]; from misura import *; import torch; torch.set_num_threads(2); sys.path.insert(0,'/home/user/mydrugs/joi_matrix/sinergia70/strumenti'); from tratti700 import tratti
T=[];pos={}
def ix(t):
    if t not in pos: pos[t]=len(T); T.append(t)
    return pos[t]
Y,Gx,IM,IC,BASE=[],[],[],[],[]
for n,i in enumerate(S):
    r=R[i]
    for j in range(len(V[i])):
        c=r['cand'][j]; t=c['t']; Y.append(V[i][j]); Gx.append(n); IM.append(ix(r['q'][:600])); IC.append(ix(t)); BASE.append([c['cos'],np.log(len(t.split())),'?' in t,'!' in t,j/8,'?' in r['q'],np.log(1+len(r['q'].split()))])
Y,Gx,BASE=np.array(Y),np.array(Gx),np.array(BASE,float); H_,C_,E_=tratti(T,'hct'); c5=(E_[IM]*E_[IC]).sum(1,keepdims=True); ch=(H_[IM]*H_[IC]).sum(1,keepdims=True)
prod=lambda Z: Z[IM]*Z[IC]
INS={'coseno di oggi':BASE[:,:1],'+ forma':BASE,'+ forma, vicinanze':np.c_[BASE,c5,ch],'+ parole della risposta':np.c_[BASE,c5,ch,E_[IC]*4],'+ prodotti messaggio×risposta':np.c_[BASE,c5,ch,prod(E_)*60],'tutto':np.c_[BASE,c5,ch,E_[IC]*4,prod(E_)*60,prod(H_)*40]}
def rango(X,y,g,l2):     # logistica a coppie dentro lo stesso messaggio
    D=[];
    for n in np.unique(g):
        k=np.flatnonzero(g==n); D+=[X[a]-X[b] for a in k for b in k if y[a]>y[b]]
    D=torch.tensor(np.array(D)).float(); w=torch.zeros(D.shape[1],requires_grad=True); o=torch.optim.LBFGS([w],max_iter=60,line_search_fn='strong_wolfe')
    def f(): o.zero_grad(); l=torch.nn.functional.softplus(-D@w).mean()+l2*w.pow(2).sum(); l.backward(); return l
    o.step(f); return w.detach().numpy()
def valuta(p):
    n=t=0; m=[]
    for q in range(len(S)):
        k=np.flatnonzero(Gx==q); m.append(Y[k][np.argmax(p[k])])
        for a in k:
            for b in k:
                if Y[a]>Y[b]: n+=1; t+=(p[a]>p[b])+.5*(p[a]==p[b])
    m=np.array(m); return t/n,W@m,m[msc].mean()
def cv(X,quota=1.,rip=5,l2=.02):
    X=(X-X.mean(0))/(X[:, :9].std(0).mean() if 0 else np.maximum(X.std(0),1e-6)); X=X/np.sqrt(np.maximum(1,X.shape[1]/9)); O=[]
    for s in range(rip):
        rng=np.random.default_rng(s); f=rng.permutation(len(S))%10; p=np.zeros(len(Y))
        for k in range(10):
            tr=np.flatnonzero(f!=k); tr=rng.permutation(tr)[:int(len(tr)*quota)]; a=np.isin(Gx,tr); b=f[Gx]==k; p[b]=X[b]@rango(X[a],Y[a],Gx[a],l2)
        O.append(valuta(p))
    return np.mean(O,0)
print('voti',len(Y),'· riferimento: ordine attuale AUC %.3f media %.2f dialogo %.2f'%valuta(BASE[:,0]),flush=True)
for n,X in INS.items():
    for l2 in ((.02,) if X.shape[1]<12 else (.02,.2)): print(f'{n:34s} l2 {l2}  AUC %.3f  media %.2f  dialogo %.2f'%tuple(cv(X,l2=l2)),flush=True)
for q in (.25,.5,.75,1.): print('curva: con',int(72*q),'messaggi AUC %.3f media %.2f dialogo %.2f'%tuple(cv(INS['+ forma, vicinanze'],q)),'| tutto AUC %.3f media %.2f'%tuple(cv(INS['tutto'],q)[:2]),flush=True)
