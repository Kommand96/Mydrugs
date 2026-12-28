import os, json, re, numpy as np
os.chdir('/home/user/v700/rr'); import sys; sys.path.insert(0,'.'); from misura import S,R,X,V,O,VV; os.chdir('/home/user/v700/bio')
Q=json.load(open('spl.json')); T={}
for l in open('voti_spl.txt'): p=l.split(); T[int(p[0])]={ord(t[0])-97:int(t[1]) for t in p[1:]}
q=S[:40]; w=np.array([1. if R[i]['f']=='msc' else 3. for i in q]); w/=w.sum(); m=np.array([R[i]['f']=='msc' for i in q]); v=lambda i,k: [T[i].get(n,0) for n,(a,_) in enumerate(Q[str(i)]) if a.startswith(k)]
def d(n,x): x=np.array(x,float); print(f'{n:52s} {w@x:.2f}  | dialogo {x[m].mean():.2f}  wild {x[~m].mean():.2f} | nessuna adatta {100*(x==0).mean():.0f}%'); return x
print('messaggi',len(q),'dialogo',m.sum())
a=d('frasi intere: la migliore fra 8 (prova di ieri)',[V[i].max() for i in q]); d('frasi intere oneste: la migliore fra 8',[np.where(X[i],0,V[i]).max() for i in q]); b=d('splicing: la migliore fra 5 pezzi e 3 coppie',[max(v(i,'uno')+v(i,'due')) for i in q]); d('  solo i 5 pezzi',[max(v(i,'uno')) for i in q]); d('  solo le 3 coppie',[max(v(i,'due')) for i in q])
d('frasi intere: in media',[V[i].mean() for i in q]); d('pezzi: in media',[np.mean(v(i,'uno')) for i in q]); d('coppie: in media',[np.mean(v(i,'due')) for i in q])
x=[]; 
for i in q:
    for n,(k,_) in enumerate(Q[str(i)]):
        if k.startswith('intera'): x.append((V[i][int(k[6:])],T[i].get(n,0)))
x=np.array(x); print('stesse frasi votate due volte:',len(x),'uguali %.0f%%'%(100*(x[:,0]==x[:,1]).mean()),'media prima %.2f dopo %.2f'%tuple(x.mean(0)))
g=np.random.default_rng(1); D=b-a; B=[(w[k]*D[k]).sum()/w[k].sum() for k in (g.integers(0,len(q),len(q)) for _ in range(4000))]; print('differenza splicing - intere %.2f [%.2f; %.2f]'%(w@D,*np.quantile(B,[.025,.975])))
