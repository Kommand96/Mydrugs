import sys, json, numpy as np, pickle, time
sys.path[:0]=['/home/user/mydrugs/joi_matrix/sft/strumenti','/home/user/v700/rr']; import addestra as A; from etichette import N
import os; os.chdir('/home/user/v700/rr'); from misura import S,R,X,V,O; o=pickle.load(open('bio.pkl','rb')); os.chdir('/home/user/v700/bio')
C=json.load(open('camp.json')); LL=['it','en','es','fr','de','nl','pt']; E1=np.zeros((len(C),192),np.float32)
for L in LL:
    M=np.load(f'/dev/shm/bio/esoni_{L}.npz')['R']; ix=[n for n,c in enumerate(C) if c[0]==L]; E1[ix]=M[[C[n][1] for n in ix]]
y1=np.zeros(len(C),bool); y1[N]=True; l1=np.array([c[0] for c in C]); caso=np.array([c[2]=='caso' for c in C])
E2,y2,l2,g2=[],[],[],[]
for i in S:
    for j in range(len(V[i])):
        if V[i][j]>0: E2.append(o[i]['cand'][j]); y2.append(X[i][j]); l2.append(R[i]['L']); g2.append(i)
E2,y2,l2,g2=np.array(E2),np.array(y2),np.array(l2),np.array(g2)
def auc(y,p): a,b=p[y],p[~y]; return (a[:,None]>b).mean()+.5*(a[:,None]==b).mean()
def fit(E,y,l=.03):
    Z=np.c_[E,np.ones(len(E))]; w=np.zeros(Z.shape[1]); D=np.eye(len(w))*l; D[-1,-1]=1e-6
    for _ in range(25): p=1/(1+np.exp(-Z@w)); w-=np.linalg.solve(Z.T@(Z*(p*(1-p))[:,None])+D,Z.T@(p-y)+D@w)
    return w
pr=lambda w,E: 1/(1+np.exp(-(E@w[:-1]+w[-1])))
def perdi(y,p,q=.9): t=np.sort(p[y])[int((1-q)*y.sum())]; return 100*(p[~y]>=t).mean()
print('pezzi',len(C),'vita inventata',y1.sum(),'(a caso nella banca: %.0f%%)'%(100*y1[caso].mean()))
for l in (.03,.1,.3,1.):
    r=[]; q=[]
    for s in range(5):
        f=np.random.default_rng(s).permutation(len(C))%8; p=np.zeros(len(C))
        for k in range(8): p[f==k]=pr(fit(np.r_[E1[f!=k],E2],np.r_[y1[f!=k],y2],l),E1[f==k])
        r.append(auc(y1,p)); q.append(perdi(y1,p))
    print('penalità',l,'· pezzi, fuori campione: AUC %.3f, togliendone il 90%% si perde il %.0f%% del resto'%(np.mean(r),np.mean(q)))
a=[]
for L in LL: w=fit(np.r_[E1[l1!=L],E2[l2!=L]],np.r_[y1[l1!=L],y2[l2!=L]],.3); a.append((L,round(auc(y1[l1==L],pr(w,E1[l1==L])),2)))
print('lingua mai vista:',a)
w=fit(E1,y1,.3); print('solo pezzi -> frasi intere votate: AUC %.3f, togliendone il 90%% si perde il %.0f%% delle buone'%(auc(y2,pr(w,E2)),perdi(y2,pr(w,E2))))
w=fit(np.r_[E1,E2],np.r_[y1,y2],.3); np.save('w_nonse.npy',w)
