# copia veloce della dinamica del Brain (senza Phi, memoria KV e modello di sé) per esplorare; poi conferma sulla classe vera
import json,sys,re,numpy as np,time
from collections import Counter
conf=json.load(open(__import__('os').environ.get('CONV','/home/user/mydrugs/joi_matrix/joi65/prove/scala_brain/conversazione.json')))
NA,NB,conv=conf['NA'],conf['NB'],conf['conv']; T=len(conv); M=1024
def emb(t):
    v=np.zeros(M)
    for w in t.lower().split():
        h=0
        for c in w: h=(h*31+ord(c))&0xffffffff
        v[h%M]+=1 if h&1 else -1
    n=np.linalg.norm(v) or 1; v/=n; return v-v.mean()
STOP=set('''della delle degli dello dalla dalle dagli nella nelle negli nello sulla sulle sugli sullo alla alle agli allo
anche come dopo prima sono stato stata stati state essere aveva avere hanno questo questa questi queste quello quella quelli
quelle loro suoi sue suo sua mentre però perché quando dove tutto tutti tutte molto altri altre altro altra ancora sempre
solo cosa fino verso circa tra fra con per non una uno nel nei del dei dal dai sul sui gli che chi più era sia fra'''.split())
tok=lambda s:set(w for w in re.findall(r"[a-zàèéìòóù]+",s.lower()) if len(w)>3 and w not in STOP)
W=[tok(u) for u,_,_ in conv]; cnt=Counter(w for t in range(NA) for w in W[t]); voc=[w for w,_ in cnt.most_common(300)]; vi={w:i for i,w in enumerate(voc)}
Y0=np.zeros((T,300),np.float32)
for t in range(T):
    for w in W[t]:
        if w in vi: Y0[t,vi[w]]=1
def auc(sc,y):
    o=[]
    for j in range(y.shape[1]):
        p=y[:,j]>.5; a=p.sum(); b=len(p)-a
        if a<5: continue
        r=np.argsort(np.argsort(sc[:,j]))+1; o.append((r[p].sum()-a*(a+1)/2)/(a*b))
    return float(np.mean(o))
XU=np.array([emb(u) for u,_,_ in conv]); XR=np.array([emb(r) for _,r,_ in conv])
def analizza(S,K=range(6)):
    S=S.astype(np.float64); tr=np.arange(8,NA); te=np.arange(NA,T); mu=S[tr].mean(0); sd=S[tr].std(0)+1e-6; X=np.hstack([(S-mu)/sd,np.ones((T,1))])
    # ridge con autovalori (una fattorizzazione per tutti i lambda); lambda scelto dentro A (ultimo quinto)
    def fac(ix):
        G=X[ix]@X[ix].T; w,V=np.linalg.eigh(G); return w,V
    cut=8+int(len(tr)*.8); a=np.arange(8,cut); b=np.arange(cut,NA); fa=fac(a); ft=fac(tr); out=[]
    Kba=X[b]@X[a].T@fa[1]; Kte=X[te]@X[tr].T@ft[1]
    for k in K:
        Y=np.zeros_like(Y0); Y[k:]=Y0[:T-k]; best=None
        P=fa[1].T@Y[a]
        for l in [10,100,1e3,1e4,1e5]:
            s=auc(Kba@(P/(fa[0]+l)[:,None]),Y[b])
            if best is None or s>best[0]: best=(s,l)
        out.append(round(auc(Kte@((ft[1].T@Y[tr])/(ft[0]+best[1])[:,None]),Y[te]),3))
    Zc=S[tr]-S[tr].mean(0); ev=np.linalg.svd(Zc,compute_uv=False)**2
    return out,round(float(ev.sum()**2/(ev**2).sum()),1)
def corri(d,rho,a,seme=1,gate=.59,ric='ciclo',tau=None):
    rng=np.random.default_rng(seme); Win=rng.standard_normal((d,M)); HU=XU@Win.T*a*gate; HR=XR@Win.T*a*gate; s=np.zeros(d); S=np.zeros((T,d),np.float32)
    if ric=='pagina': Wr=rng.standard_normal((d,d))*rho/np.sqrt(d); f=lambda s:Wr@s
    elif ric=='strati':   # scale di tempo diverse: rho_i fra rho e un minimo
        r=np.tile(np.linspace(.3,rho,8),d//8+1)[:d]; perm=np.arange(d); g=np.array([np.roll(np.arange(i,d,8),1) for i in range(8)],dtype=object)
        inv=np.empty(d,int)
        for i in range(8): idx=np.arange(i,d,8); inv[idx]=np.roll(idx,1)
        f=lambda s:r*s[inv]
    else: f=lambda s:rho*np.roll(s,1)
    for t in range(T):
        s=np.tanh(f(s)+HU[t]); S[t]=s; s=np.tanh(f(s)+HR[t])
    return S
if __name__=='__main__':
    print('pagina d512 (guadagno ric. .1*.5/√3)',*analizza(corri(512,.03,1/3**.5,ric='pagina')),flush=True)
    for d in (512,2048):
        for rho in (.7,.85,.95):
            for a in (.2,.6):
                t=time.time(); S=corri(d,rho,a); r=analizza(S); print(d,rho,a,*r,'rms %.2f'%np.sqrt((S**2).mean()),'%.0fs'%(time.time()-t),flush=True)
