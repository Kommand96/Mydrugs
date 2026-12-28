from misura import *; import pickle, warnings; warnings.filterwarnings('ignore')
def roc_auc_score(y,p): y=np.asarray(y,bool); p=np.asarray(p); a,b=p[y],p[~y]; return (a[:,None]>b).mean()+.5*(a[:,None]==b).mean()
class LR:   # logistica con penalità L2, Newton
    def __init__(s,C): s.l=1/C
    def fit(s,E,y):
        s.m,s.s=(E.mean(0),E.std(0)+1e-9) if E.shape[1]<50 else (E.mean(0),1.); Z=np.c_[(E-s.m)/s.s,np.ones(len(E))]; w=np.zeros(Z.shape[1]); D=np.eye(len(w))*s.l; D[-1,-1]=1e-6
        for _ in range(25): p=1/(1+np.exp(-Z@w)); w-=np.linalg.solve(Z.T@(Z*(p*(1-p))[:,None])+D,Z.T@(p-y)+D@w)
        s.w=w; return s
    def predict_proba(s,E): p=1/(1+np.exp(-np.c_[(E-s.m)/s.s,np.ones(len(E))]@s.w)); return np.c_[1-p,p]
o=pickle.load(open('bio.pkl','rb'))
# (3) sé / non-sé: fra le frasi votate buone, quelle in cui Joi si inventa una vita (segnate *)
E,y,gr=[],[],[]
for i in S:
    for j in range(len(V[i])):
        if V[i][j]>0: E.append(o[i]['cand'][j]); y.append(X[i][j]); gr.append(i)
E,y,gr=np.array(E),np.array(y),np.array(gr); r=[]
for s in range(5):
    p=np.zeros(len(y)); u=np.random.default_rng(s).permutation(np.unique(gr)); f=dict(zip(u,np.arange(len(u))%8)); ff=np.array([f[x] for x in gr])
    for k in range(8): m=ff!=k; p[~m]=LR(30).fit(E[m],y[m]).predict_proba(E[~m])[:,1]
    r.append(roc_auc_score(y,p))
print('vita inventata:',y.sum(),'su',len(y),'· AUC fuori campione %.3f'%np.mean(r)); t=np.sort(p[y])[int(.1*y.sum())]; print('togliendone il 90%% si perdono buone: %.0f%%'%(100*(p[~y]>=t).mean()))
# (4) gangli della base in piccolo: prove raccolte da più letture, poi parlare o trattenersi
Z=np.array([[o[i]['cos'][0],o[i]['cons'].mean(),o[i]['cons'][0],o[i]['cos'][0]-o[i]['cos'][5],np.log(len(R[i]['q'].split())),'?' in R[i]['q']] for i in S],float); b=np.array([V[i][0]>0 for i in S]); q=np.zeros((20,len(b)))
for s in range(20):
    ff=np.random.default_rng(s).permutation(len(b))%8
    for k in range(8): m=ff!=k; q[s,~m]=LR(.3).fit(Z[m],b[m]).predict_proba(Z[~m])[:,1]
q=q.mean(0); print('parlare o trattenersi: AUC fuori campione %.3f (solo coseno %.3f)'%(roc_auc_score(b,q),roc_auc_score(b,Z[:,0])))
for tieni in (.9,.8,.7): t=np.sort(q[b])[int((1-tieni)*b.sum())]; print(f'  tenendo il {100*(q[b]>=t).mean():.0f}% delle risposte buone si fermano il {100*(q[~b]<t).mean():.0f}% di quelle fuori luogo')
