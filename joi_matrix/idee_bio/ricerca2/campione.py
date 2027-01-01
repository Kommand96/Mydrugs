import sys, json, numpy as np
sys.path[:0]=['/home/user/mydrugs/joi_matrix/sft/strumenti']; import addestra as A
meta=A.Modello.carica('/home/user/hannah/sft/modello.npz'); g=np.random.default_rng(71); M=[c[0] for c in json.load(open('/home/user/v700/cieca.json'))]; out=[]
for L in ['it','en','es','fr','de','nl','pt']:
    E=json.load(open(f'/dev/shm/bio/esoni_{L}.json')); R=np.load(f'/dev/shm/bio/esoni_{L}.npz')['R'].astype(np.float32); I=[m for m in M if m['L']==L]
    Xu,Xp,_=A.matrici([dict(u=m['q'],p='',r='x') for m in I]); s=meta.codifica_contesto(Xu,Xp)@R.T; vis=set()
    for i in range(len(I)): o=np.argsort(-s[i])[:12]; vis|=set(int(x) for x in g.choice(o,5,replace=False))
    caso=set(int(x) for x in g.choice(len(E),14,replace=False)); v=list(vis-caso); g.shuffle(v)
    for j in v[:62]: out.append((L,j,'top',E[j][0]))
    for j in caso: out.append((L,j,'caso',E[j][0]))
g.shuffle(out); out=[(L,int(j),k,t) for L,j,k,t in out]; json.dump(out,open('camp.json','w'),ensure_ascii=False); print(len(out)); open('camp.txt','w').write('\n'.join(f'{n} {t[:130]}' for n,(L,j,k,t) in enumerate(out)))
