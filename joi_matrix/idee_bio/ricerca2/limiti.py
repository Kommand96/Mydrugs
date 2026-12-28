# Sapere che cosa non si sa fare: «mi chiede di fare o spiegare qualcosa» contro «sta chiacchierando». Addestrato con etichette deboli (origine), misurato sugli 80 messaggi etichettati a mano.
import sys, os, json, numpy as np, re
sys.path[:0]=['/home/user/mydrugs/joi_matrix/sft/strumenti']; import addestra as A
meta=A.Modello.carica('/home/user/hannah/sft/modello.npz'); g=np.random.default_rng(74); LL=['it','en','es','fr','de','nl','pt']
S=json.load(open('/home/user/v700/rr/scelti.json')); R={r['i']:r for r in json.load(open('/home/user/v700/rr/estratti.json'))['R']}
src=open('misura_prop.py').read(); CH=eval(re.search(r'CHIEDE=(\{.*?\})',src)[1])
w=json.load(open('/home/user/v700/w07.json')); neg={'en':[]}
for l in open('/home/user/hannah/sft/conversazioni.jsonl'): neg['en']+=[t for r,t in json.loads(l)['turni'] if r=='u'] if len(neg['en'])<60000 else []
set_u=set(neg['en'])
for L in LL[:1]+LL[2:]:
    neg[L]=[]
    for l in open(f'/home/user/hannah/sft/traduzioni_{L}.jsonl'):
        d=json.loads(l)
        if d.get('en') in set_u: neg[L].append(d['t'])
        if len(neg[L])>=8000: break
ciechi={r['q'].strip() for r in R.values()}; pos=[(m['L'],m['t'][:600]) for m in w if m['t'].strip() not in ciechi]
from collections import Counter; cp=Counter(L for L,_ in pos); ne=[]
for L in LL:
    v=[x for x in neg.get(L,[]) if x.strip()]; ne+=[(L,v[k][:600]) for k in g.choice(len(v),min(len(v),max(1500,2*cp[L])),replace=False)] if v else []
print('esempi: richieste',len(pos),dict(cp),'chiacchiere',len(ne))
def cod(q): Xu,Xp,_=A.matrici([dict(u=t,p='',r='x') for t in q]); return meta.codifica_contesto(Xu,Xp).astype(np.float64)
E=cod([t for _,t in pos+ne]); y=np.r_[np.ones(len(pos),bool),np.zeros(len(ne),bool)]
def fit(E,y,l=1.):
    Z=np.c_[E,np.ones(len(E))]; w=np.zeros(Z.shape[1]); D=np.eye(len(w))*l; D[-1,-1]=1e-6
    for _ in range(20): p=1/(1+np.exp(-Z@w)); w-=np.linalg.solve(Z.T@(Z*(p*(1-p))[:,None])+D,Z.T@(p-y)+D@w)
    return w
def auc(y,p): a,b=p[y],p[~y]; return (a[:,None]>b).mean()+.5*(a[:,None]==b).mean()
w_=fit(E,y); T=cod([R[i]['q'] for i in S]); t=np.array([i in CH for i in S]); p=T@w_[:-1]+w_[-1]; m=np.array([R[i]['f']=='msc' for i in S])
print('80 messaggi: richieste',t.sum(),'AUC %.3f'%auc(t,p)); 
for q in (0,): s=p>q; print('  soglia naturale: riconosciute %d su %d, prese per richieste a torto %d su %d'%((s&t).sum(),t.sum(),(s&~t).sum(),(~t).sum()))
print('  dialogo AUC -, wild: ',''.join('ok ' if (p[k]>0)==t[k] else 'NO ' for k in range(len(S)) if not m[k]))
for k,i in enumerate(S):
    if (p[k]>0)!=t[k]: print('   ',R[i]['L'],'richiesta' if t[k] else 'chiacchiera',R[i]['q'][:90])
np.save('p_richiesta.npy',p)
