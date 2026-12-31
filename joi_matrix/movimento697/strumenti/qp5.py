import numpy as np,glob,sys,time
from qp import leggi,costo
from concurrent.futures import ProcessPoolExecutor
def dualeN(Q,z,n=60,tol=1e-4,sig=1.,ottimo=None,ps=False):
    # Newton duale con ricerca esatta; sig scala i pesi (continuazione). Ritorna z, giri, J migliore, x migliore
    G,W,lo,hi,k=Q['G'],Q['W'],Q['lo'],Q['hi'],Q['k']; reg=np.r_[np.full(k,1/(2*Q['w'])),np.full(Q['nc'],1/(2*Q['ws']))]/sig; r=np.r_[Q['y'],-Q['f']]; con=np.arange(len(r))>=k; z=z.copy(); z[con]=np.minimum(z[con],0); mig=np.inf; xm=None
    for it in range(n):
        c=G.T@z; x=np.clip(-c/(2*W),lo,hi); gr=-(G@x-r-reg*z); J=costo(Q,x)
        if J<mig: mig=J; xm=x
        e=G@x-r; Js=W@(x*x)+.5*(np.where(con,np.minimum(e,0),e)**2/reg).sum(); phi=x@(W*x)+c@x-z@r-.5*z@(reg*z); gap=(Js-phi)/Js
        if ottimo is not None:
            if mig<ottimo*1.01+.05: break
        elif gap<tol: break
        F=(x>lo)&(x<hi); att=~(con&(z>=-1e-12)&(gr<0))
        for _ in range(10):
            B=G[att][:,F]; H=np.diag(reg[att])+(B/(2*W[F]))@B.T; d=np.zeros(len(z)); d[att]=-np.linalg.solve(H,gr[att]); b=att&con&(z>=-1e-12)&(d>0)
            if not b.any(): break
            att&=~b
        d[con&(z>=-1e-12)&(d>0)]=0; amax=np.min(np.where(con&(d>0),-z/np.where(d>0,d,1),np.inf)); cd=G.T@d
        dphi=lambda a:-(np.clip(-(c+a*cd)/(2*W),lo,hi)@cd)+d@r+(z+a*d)@(reg*d)
        if dphi(0)>=0: break
        l,h=0.,1.
        while dphi(h)<0 and h<min(amax,1e6): l,h=h,2*h
        h=min(h,amax)
        if dphi(h)>0:
            for _ in range(50): q=(l+h)/2; (l,h)=(q,h) if dphi(q)<0 else (l,q)
        z=z+h*d; z[con]=np.minimum(z[con],0)
    return z,it+1,mig,xm
def ottimi(f):
    Q=leggi(f); K=Q['k']+Q['nc']; z=np.zeros(K); 
    for s in (.01,.1,1.): z,_,J,x=dualeN(Q,z,150,1e-9,s)
    return J,z,x
if __name__=='__main__':
    F=sorted(glob.glob('/dev/shm/tmp/qb/qp_*.bin'))
    with ProcessPoolExecutor(4) as e: O=list(e.map(ottimi,F,chunksize=4))
    import pickle; pickle.dump(O,open('/dev/shm/tmp/qb/ott.pk','wb')); print('J*',np.array([o[0] for o in O]).round(0).astype(int).tolist())
