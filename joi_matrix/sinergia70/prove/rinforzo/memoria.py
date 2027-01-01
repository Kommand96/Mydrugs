# Il grafo studia prima la memoria di conversazioni di Joi (battuta -> nodo più vicino alla risposta umana), poi le etichette. Stessa convalida di rl.py. GPL-3.0.   Uso: memoria.py [coppie per lingua]
import re, sys, collections; NP=int(sys.argv[1]) if len(sys.argv)>1 else 2500
s=open('rl.py').read(); i=s.index("    E1={}"); exec(compile(s[:i].replace("if __name__=='__main__':","if True:"),'m','exec'))
sys.path.insert(0,'/home/user/mydrugs/joi_matrix/sft/strumenti'); import addestra as AD; from vettori692 import frasi; from pezzi import pezzi; from tratti700 import nor
visti={r[2].strip().lower() for r in R}; X={q:[] for q in 'hctq'}; QA,QC,TOT=[],[],{}; rn=np.random.default_rng(5)
for L in LINGUE:
    c=AD.coppie([L])[L]; TOT[L]=len(c); c=[x for x in c if x['split']=='train' and x['fonte']!='prosocial' and 1<=len(x['u'].split())<=40 and 1<=len(x['r'].split())<=40 and x['u'].strip().lower() not in visti]; c=[c[j] for j in rn.permutation(len(c))[:NP]]
    u=[x['u'] for x in c]; h,k,tt=orig(u,'hct'); [X[q].append(z) for q,z in zip('hctq',(h,k,tt,forma(u)))]; pr=[(pezzi(x['r']) or [x['r']]) for x in c]
    for N,z,Q_ in ((APRE,0,QA),(CHIUDE,-1,QC)):
        n=[x for x in N if N[x][L][0]]; P0=nor(np.asarray(frasi([y for x in n for y in N[x][L]]),np.float32)); B=nor(np.asarray(frasi([p[z] for p in pr]),np.float32)); m=np.concatenate([P0,B]).mean(0); a=nor(B-m)@nor(P0-m).T; a=a.reshape(len(B),len(n),2).max(2); a-=a.mean(0); a=np.exp(a/.07); w=np.zeros((len(B),len(N)),np.float32); w[:,[list(N).index(x) for x in n]]=a/a.sum(1,keepdims=True); Q_.append(w)
    print(L,'coppie nella memoria',TOT[L],'usate',len(c),f'{time.time()-t:.0f} s',flush=True)
print('totale coppie',sum(TOT.values()))
X={q:np.concatenate(v).astype(np.float32) for q,v in X.items()}; QA,QC=torch.tensor(np.concatenate(QA)),torch.tensor(np.concatenate(QC)); U=torch.tensor(np.concatenate([(X[q]-X[q].mean(0))/sd[q] for q in 'hctq'],1)).float()
class B0: pass
base=None; O={}
def prova(nome,da,quota=1.):
    ra,rt=[],[]
    for k in range(5):
        te=torch.tensor((F==k)&ver); tg=[x for x in ids if fold[x]!=k]; keep=set(np.random.default_rng(k).permutation(tg)[:int(quota*len(tg))].tolist()); trn=(F!=k)&np.array([x<0 or x in keep for x in g]); tr=torch.tensor(trn); m=Grafo(V[tr],ya[tr],yc[tr],torch.tensor(w0[trn]).float(),l2=.003,da=da); a,c,p,_=m.scegli(V[te]); j=torch.arange(len(a)); x,y=ya[te][j,a],yc[te][j,c]; ra+=x.tolist(); rt+=(x*y).tolist()
    O[nome]=np.array(rt); print(f'{nome:52s} apertura {np.mean(ra):.3f} tutte e due {np.mean(rt):.3f} ({time.time()-t:.0f} s)',flush=True)
ns['A'],ns['C']=A,C; sc=ns['presuola'](U,QA,QC,.001); te=torch.tensor(ver); sa,sc_=(V[te]@sc[0].T+sc[1]),(V[te]@sc[2].T+sc[3]); j=torch.arange(int(te.sum())); print('solo memoria, nessuna etichetta: apertura',round(float(ya[te][j,sa.argmax(1)].mean()),3),'chiusura',round(float(yc[te][j,sc_.argmax(1)].mean()),3),'| sempre il nodo più comune: apertura',round(float(ya[te].mean(0).max()),3),'chiusura',round(float(yc[te].mean(0).max()),3),flush=True)
def dam(x): d=B0(); d.P=[x*sc[0],0*sc[1],x*sc[2],0*sc[3],torch.zeros(len(A),len(C))]; return d
prova('solo etichette (oggi)',None)
for x in (.3,1.): prova(f'memoria ×{x}, poi etichette',dam(x))
prova('solo etichette, metà',None,.5); prova('memoria ×1, poi metà etichette',dam(1.),.5)
b=O['solo etichette (oggi)']; r=np.random.default_rng(0)
for n in O:
    d=O[n]-(O['solo etichette, metà'] if 'metà' in n else b); print(n,'differenza',d.mean().round(3),np.percentile([d[r.integers(0,len(d),len(d))].mean() for _ in range(3000)],[2.5,97.5]).round(3))
