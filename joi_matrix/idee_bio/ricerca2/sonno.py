# Sonno: sapere chi è l'altro (fatti delle sessioni passate) aiuta a scegliere la risposta? Dialoghi MSC in inglese, risposta vera fra 100. λ e k scelti su valid, misura su test.
import sys, json, numpy as np, time
sys.path[:0]=['/home/user/mydrugs/joi_matrix/sft/strumenti']; import addestra as A
meta=A.Modello.carica('/home/user/hannah/sft/modello.npz'); t0=time.time(); g=np.random.default_rng(73)
def dati(f,n):
    q,F=[],[]
    for l in open(f'/home/user/v692/dati/msc_{f}.jsonl'):
        d=json.loads(l)
        for a,b in zip(d['sessions'],d['sessions'][1:]):
            P={p['speaker']:p['text'] for p in a['personas']}; D=b['dialogue']
            for k in range(2,len(D)):
                if D[k]['speaker']!=D[k-1]['speaker'] and P.get(D[k-1]['speaker']): q.append((D[k-1]['text'],D[k-2]['text'],D[k]['text'],P[D[k-1]['speaker']],P.get(D[k]['speaker']) or ['.']))
    ix=g.choice(len(q),min(n,len(q)),replace=False); return [q[i] for i in ix]
def cod(q,come='r',chi=3):
    Xu,Xp,Xr=A.matrici([dict(u=u,p=p,r=r) for u,p,r,*_ in q]); c=meta.codifica_contesto(Xu,Xp); r=meta.codifica_risposta(Xr); fs=[x for e in q for x in e[chi]]; Xa,Xb,Xf=A.matrici([dict(u=x,p='',r=x) for x in fs]); return c,r,(meta.codifica_risposta(Xf) if come=='r' else meta.codifica_contesto(Xa,Xb)),np.cumsum([0]+[len(e[chi]) for e in q])
def segnali(c,r,f,o,B,mu):
    n=len(c); N=g.integers(0,n,(n,100)); N[:,0]=np.arange(n); base=np.einsum('id,ijd->ij',c,r[N]); ep=np.zeros((n,100)); sc=np.zeros((n,100)); pr=np.zeros((n,100)); ca=np.zeros((n,100)); alt=np.zeros((n,100))
    for i in range(n):
        f_=f[o[i]:o[i+1]]; R=r[N[i]]; S=f_@R.T; ep[i]=S.max(0); m=f_.mean(0); sc[i]=R@m; pr[i]=R@(mu+(m-mu)@B.T@B); w=np.exp(8*(f_@c[i])); ca[i]=(w/w.sum())@S; k=(i+n//2)%n; alt[i]=R@f[o[k]:o[k+1]].mean(0)
    return dict(base=base,episodio=ep,quadro=sc,**{'solo la parte prevedibile':pr},richiamo=ca,**{'controllo: il quadro di un altro':alt})
def mrr(s): return 1/(1+(s[:,1:]>s[:,:1]).sum(1)+.5*(s[:,1:]==s[:,:1]).sum(1))
va,te=dati('valid',2500),dati('test',4000); 
for come,chi,nome in (('r',3,'fatti di chi scrive, letti come frasi'),('c',3,'fatti di chi scrive, letti come messaggi a cui rispondere'),('r',4,'CONTROLLO POSITIVO: fatti di chi risponde')):
    V,T=cod(va,come,chi),cod(te,come,chi); mu=V[2].mean(0); U=np.linalg.svd(np.array([V[2][V[3][i]:V[3][i+1]].mean(0) for i in range(len(va))])-mu,full_matrices=False)[2][:24]
    SV,ST=segnali(*V,U,mu),segnali(*T,U,mu); b=mrr(ST['base']); print(f'\n{nome}: senza ricordi MRR {b.mean():.3f}, prima giusta {100*(b==1).mean():.1f}%')
    for k in list(SV)[1:]:
        l=max((0,.05,.1,.2,.35,.5,.75,1,1.5),key=lambda l:mrr(SV['base']+l*SV[k]).mean()); m=mrr(ST['base']+l*ST[k]); d=m-b; print(f'  {k:32s} λ {l:4}  MRR {m.mean():.3f}  prima giusta {100*(m==1).mean():.1f}%  differenza {d.mean():+.4f} ± {1.96*d.std()/len(d)**.5:.4f}')
print(round(time.time()-t0),'s')
