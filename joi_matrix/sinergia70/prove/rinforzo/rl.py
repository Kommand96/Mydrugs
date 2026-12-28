# Sinergie con la ricompensa (RL a un passo, gradiente esatto) contro la perdita contrastiva di oggi. Stessi messaggi, stessi tratti, stessa convalida incrociata a 5 parti. GPL-3.0.
import json, os, sys, numpy as np, torch; Q='/home/user/mydrugs/joi_matrix/sinergia70/strumenti'; sys.path.insert(0,Q); import prova_cv as P; from grafo700 import *; torch.set_num_threads(4)
from tratti700 import tratti, forma
mancanti=0
def traduci(T): pass
P.traduci=traduci
class Lasca(dict):
    def __missing__(s,k): return None
P.TR={L:Lasca(v) for L,v in P.TR.items()}
class G2(Grafo):
    """perdita: 'contrasto' = −log E_p[r]; 'ricompensa' = −E_p[r] (REINFORCE con Z esatto); 'graduata' = −E_p[r'] con r' = 1 tutte e due giuste, .4 solo l'apertura, −.3 niente di giusto"""
    def __init__(s,V,ya,yc,w,modo,l2=.003,lf=.003,passi=80,da=None):
        d=V.shape[1]; P0=da.P if da else [torch.zeros(len(A),d),torch.zeros(len(A)),torch.zeros(len(C),d),torch.zeros(len(C)),torch.zeros(len(A),len(C))]; p=[x.clone().requires_grad_() for x in P0]; w=w/w.sum(); o=torch.optim.LBFGS(p,max_iter=passi,history_size=10,line_search_fn='strong_wolfe')
        def f():
            o.zero_grad(); sa,sc=V@p[0].T+p[1],V@p[2].T+p[3]; z=s.logz(sa,sc,p[4]); g=s.logz(sa,sc,p[4],ya,yc)
            if modo=='contrasto': l=(w*(z-g)).sum()
            else:
                pb=(g-z).exp(); l=-(w*pb).sum()
                if modo=='graduata': a=(s.logz(sa,sc,p[4],ya,torch.ones_like(yc))-z).exp(); l=-(w*(pb+.4*(a-pb)-.3*(1-a))).sum()
            l=l+l2*(p[0].pow(2).sum()+p[2].pow(2).sum())+lf*p[4].pow(2).sum(); l.backward(); return l
        o.step(f); s.P=[x.detach() for x in p]
orig=P.tratti; P.tratti=lambda m,q: orig([x for x in m],q)
def carica():
    R0=P.carica
    # righe senza traduzione saltate: si filtrano prima dei tratti
    import builtins
    return R0()
if __name__=='__main__':
    src=open(Q+'/prova_cv.py').read(); src=src.replace("    c = W + 'cache_x.npz'; T = list","    R = [r for r in R if r[2]]; c = W + 'cache_rl.npz'; T = list"); ns={'__name__':'pv','__file__':Q+'/prova_cv.py'}; exec(compile(src,'pv','exec'),ns); ns['traduci']=lambda T: None; ns['TR'].update({L:Lasca(v) for L,v in ns['TR'].items()})
    import time; t=time.time(); R,Z,E,O=ns['carica'](); print('righe',len(R),'messaggi',len(E),'tratti in',round(time.time()-t),'s',flush=True)
    ya,yc=bersagli([(r[3],r[4]) for r in R]); g=np.array([r[0] for r in R]); ver=np.array([r[5] for r in R]); ids=np.array(sorted(E)); fold={i:k%5 for k,i in enumerate(np.random.default_rng(0).permutation(ids))}; F=np.array([fold.get(x,-1) for x in g]); mu={q:Z[q].mean(0) for q in 'hctq'}; sd={q:Z[q].std() for q in 'hctq'}; V=torch.tensor(np.concatenate([(Z[q]-mu[q])/sd[q] for q in 'hctq'],1)).float(); w0=np.where(g<=-10000,.15,np.where(g<0,.5,np.where(ver,1.,.35)))
    E1={}
    for nome,modo,l2,scalda in (('contrasto (oggi)','contrasto',.003,False),('ricompensa da zero','ricompensa',.001,False),('ricompensa, dopo il contrasto','ricompensa',.001,True),('ricompensa, dopo, l2 .0003','ricompensa',.0003,True),('graduata, dopo il contrasto','graduata',.001,True)):
        ra,rc,rt,ii=[],[],[],[]
        for k in range(5):
            tr,te=torch.tensor(F!=k),torch.tensor((F==k)&ver); w=torch.tensor(w0[F!=k]).float(); b=G2(V[tr],ya[tr],yc[tr],w,'contrasto') if scalda else None; m=G2(V[tr],ya[tr],yc[tr],w,modo,l2=l2,da=b); a,c,p,_=m.scegli(V[te]); i=torch.arange(len(a)); x,y=ya[te][i,a],yc[te][i,c]; ra+=x.tolist(); rc+=y.tolist(); rt+=(x*y).tolist()
        E1[nome]=np.array(rt); print(f"{nome:34s} apertura {np.mean(ra):.3f}  chiusura {np.mean(rc):.3f}  tutte e due {np.mean(rt):.3f}  su {len(rt)}  ({time.time()-t:.0f} s)",flush=True)
    b=E1['contrasto (oggi)']; rng=np.random.default_rng(0)
    for n,v in E1.items(): d=v-b; B=[d[rng.integers(0,len(d),len(d))].mean() for _ in range(3000)]; print(n,'differenza',d.mean().round(3),np.percentile(B,[2.5,97.5]).round(3))
