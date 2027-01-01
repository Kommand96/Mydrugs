import sys, os, json, numpy as np, re
sys.path[:0]=['/home/user/mydrugs/joi_matrix/sft/strumenti','/home/user/v700/rr']; import addestra as A; os.chdir('/home/user/v700/rr'); from misura import S,R,X,V,O; os.chdir('/home/user/v700/bio')
meta=A.Modello.carica('/home/user/hannah/sft/modello.npz'); w=np.load('w_nonse.npy'); g=np.random.default_rng(72); q=S[:40]; F=[]; ris={}
for L in ['it','en','es','fr','de','nl','pt']:
    I=[i for i in q if R[i]['L']==L]
    if not I: continue
    E=json.load(open(f'/dev/shm/bio/esoni_{L}.json')); M=np.load(f'/dev/shm/bio/esoni_{L}.npz')['R'].astype(np.float32); p=1/(1+np.exp(-(M@w[:-1]+w[-1]))); ok=p<np.quantile(p,.60); n=np.array([len(e[0].split()) for e in E]); do=np.array(['?' in e[0] for e in E])
    Xu,Xp,_=A.matrici([dict(u=R[i]['q'],p='',r='x') for i in I]); s=meta.codifica_contesto(Xu,Xp)@M.T
    for a,i in enumerate(I):
        z=np.where(ok&(n>=2),s[a],-9); top=np.argsort(-z); sing=[]; 
        for j in top:
            if all(M[j]@M[k]<.93 for k in sing): sing.append(int(j))
            if len(sing)==5: break
        ap=[int(j) for j in top[:4000] if not do[j]][:3]; ch=[int(j) for j in top[:8000] if do[j]][:3]
        c=[('uno',E[j][0]) for j in sing]+[('due',E[x][0]+' '+E[y][0]) for x,y in zip(ap,ch)]+[('intera%d'%O[str(i)][k],R[i]['cand'][O[str(i)][k]]['t']) for k in g.choice(len(O[str(i)]),2,replace=False)]
        o=g.permutation(len(c)); ris[i]=[c[k] for k in o]
json.dump(ris,open('spl.json','w'),ensure_ascii=False)
with open('spl.txt','w') as f:
    for i in q: f.write(f'## {i} [{R[i]["L"]}] {R[i]["q"][:330]}\n'+''.join(f'{"abcdefghij"[k]} {t[:170]}\n' for k,(_,t) in enumerate(ris[i])))
