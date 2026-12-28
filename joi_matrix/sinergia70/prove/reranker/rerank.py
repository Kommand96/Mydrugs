from misura import *
H={i:np.where(X[i],0,V[i]) for i in S}; GV=np.array([VV[i]['v700'] for i in S],float)
muti=[D['nomi']['apre'].index(x) for x in D['nomi']['apre'] if 'sapere' in x or 'allarme' in x]
def punti(i,kap,beta,modo):
    r=R[i]; C=r['cand'][:len(V[i])]; pa,pc,P=G(i); A=np.array([c['a'] for c in C]); B=np.array([c['c'] for c in C]); cos=np.array([c['cos'] for c in C])
    if modo=='cos': return cos*beta
    qa=np.exp(kap*A); qa[A<=-1]=0; qa/=qa.sum(1,keepdims=True); qc=np.exp(kap*B); qc[B<=-1]=0; qc/=qc.sum(1,keepdims=True)
    pr_a=np.array([p for p in pa]); base_a=PA; base_c=PC
    if modo=='apre': g=np.log((qa*pa/base_a).sum(1)+1e-9)
    elif modo=='coppia': g=np.log((qa*pa/base_a).sum(1)+1e-9)+np.log((qc*pc/base_c).sum(1)+1e-9)
    elif modo=='max': g=np.maximum(np.log((qa*pa/base_a).sum(1)+1e-9),np.log((qc*pc/base_c).sum(1)+1e-9))
    return g+beta*cos
PA=np.mean([r['pa'] for r in D['R']],0)+1e-3; PC=np.mean([r['pc'] for r in D['R']],0)+1e-3
def auc(f):   # dentro lo stesso messaggio: la candidata adatta sta sopra quella fuori luogo?
    n=t=0
    for i in S:
        p=f(i)
        for a in range(len(p)):
            for b in range(len(p)):
                if V[i][a]>V[i][b]: n+=1; t+=(p[a]>p[b])+.5*(p[a]==p[b])
    return t/n,n
print('ordine attuale AUC %.3f su %d coppie'%auc(lambda i:punti(i,0,1,'cos')))
for modo in ('apre','coppia','max'):
    for kap in (10,20,40):
        for beta in (0,20): f=lambda i:punti(i,kap,beta,modo); v=[V[i][int(np.argmax(f(i)))] for i in S]; h=[H[i][int(np.argmax(f(i)))] for i in S]; print(f'{modo:7s} κ={kap} β={beta:2d}  AUC {auc(f)[0]:.3f}  media {W@np.array(v):.2f}  onesta {W@np.array(h):.2f}  dialogo {np.array(v)[msc].mean():.2f}')
# bootstrap della differenza grafo − tetto della banca
rng=np.random.default_rng(1); d=GV-np.array([V[i].max() for i in S]); B=[]
for _ in range(4000):
    a=rng.choice(np.flatnonzero(msc),40); b=rng.choice(np.flatnonzero(~msc),40); B.append(.25*d[a].mean()+.75*d[b].mean())
print('grafo − tetto banca',round(W@d,2),np.percentile(B,[2.5,97.5]).round(2))
for nome,m in (('dialogo',msc),('wild',~msc)): print(nome,'il grafo è fuori luogo',int((GV[m]==0).sum()),'volte; in quante la banca ha una candidata onesta adatta',int(((GV==0)&(np.array([H[i].max() for i in S])>0))[m].sum()),', qualunque',int(((GV==0)&(np.array([V[i].max() for i in S])>0))[m].sum()))
