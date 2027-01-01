# la rete a impulsi di oggi aggiunge qualcosa a una catena con più contesto o a una piccola rete di contesto? stessa lettura e stessa validazione incrociata della 6.5.2
import sys,json,re,numpy as np; sys.path.insert(0,'/home/user/mydrugs/joi_matrix/lcn652')
import valuta as v
src=open('tetto_lcn.py').read(); pre=src.split("for K in(1,2,3,4,6)")[0].replace('set_num_threads(4)','set_num_threads(2)'); exec(pre)
def tavola(K):
    s=re.sub(r'    out=\[\][\s\S]*?return out','    return p',src[src.index('def ngram'):src.index('for K in(1,2,3,4,6)')]); g=dict(globals()); exec(s,g); return g['ngram'](K)
exec(src[src.index('def dati(R)'):src.index('for h,pp in')])
def gru(h,pp):
    m=G(h,pp); op=torch.optim.AdamW(m.parameters(),4e-3); sc=torch.optim.lr_scheduler.OneCycleLR(op,6e-3,total_steps=3*len(Xt)//256+3); o=torch.argsort(lung+torch.rand(len(lung)))
    for ep in range(3):
        F=list(o.split(256))
        for j in torch.randperm(len(F)).tolist():
            ix=F[j]; l=int(lung[ix].max()); lo=nn.functional.cross_entropy(m(Xt[ix,:l]).reshape(-1,11),Yt[ix,:l].reshape(-1),ignore_index=-1); op.zero_grad(); lo.backward(); op.step(); sc.step()
    m.eval(); R={}
    with torch.no_grad():
        for s in V: X,Y=V[s]; z=m(X).log_softmax(-1); k=Y>=0; k[:,0]=False; R[s]=z[k].numpy()
    return R
def basi(p): return {s:np.array([np.log(p(h)+1e-9) for h,c in eventi(C[s]) if len(h)>1]) for s in('dev','test')}
R=json.load(open('/home/user/joi65/lcn/car_pagina.json')); rd={s:v.prepara(R[s],R['counts'],1,R.get('eps',.05)) for s in('dev','test')}
def con(B,rows):
    assert len(B)==len(rows),(len(B),len(rows))
    return [(b,cand,B[i][cand],f,has,ci) for i,(b,cand,base,f,has,ci) in enumerate(rows)]
def cv(rows):
    n=len(rows)//10; P=[[r for i,r in enumerate(rows) if (i//n)%2==p] for p in(0,1)]; return sum(v.ll_acc(P[1-p],v.adatta(P[p]))[0]*len(P[1-p]) for p in(0,1))/len(rows)
print('rete di oggi: sviluppo',round(cv(rd['dev']),4),flush=True)
for n,B in(('catena ordine 1',basi(tavola(1))),('catena ordine 2',basi(tavola(2))),('catena ordine 3',basi(tavola(3))),('catena ordine 4',basi(tavola(4))),('GRU 32 solo livelli',gru(32,False)),('GRU 128 con parole',gru(128,True)),('GRU 128 con parole, altro avvio',gru(128,True))):
    D=con(B['dev'],rd['dev']); Te=con(B['test'],rd['test']); z=np.zeros(v.NL+100); th=v.adatta(D)
    print(n,'| da sola: sviluppo %.4f test %.4f/%.3f'%(v.ll_acc(D,z)[0],*v.ll_acc(Te,z)),'| con la rete a impulsi: sviluppo (incrociata) %.4f test %.4f/%.3f'%(cv(D),*v.ll_acc(Te,th)),flush=True)
