from qp import *
def duale2(Q,z,n=100,tol=1e-5,arco=True,lm=0.,vedi=False,molle=1.):
    G,W,lo,hi,k=Q['G'],Q['W'],Q['lo'],Q['hi'],Q['k']; reg=np.r_[np.full(k,1/(2*Q['w'])),np.full(Q['nc'],1/(2*Q['ws']*molle))]; r=np.r_[Q['y'],-Q['f']]; con=np.arange(len(r))>=k; z=z.copy(); z[con]=np.minimum(z[con],0); P=lambda z:np.where(con,np.minimum(z,0),z); X=lambda z:np.clip(-(G.T@z)/(2*W),lo,hi)
    fq=lambda z:(lambda x:-(x@(W*x)+(G.T@z)@x-z@r-.5*z@(reg*z)))(X(z)); mig=np.inf; f0=fq(z); st=0
    for it in range(n):
        x=X(z); gr=-(G@x-r-reg*z); J=costo(Q,x); mig=min(mig,J); gap=(mig+f0)/mig; F=(x>lo)&(x<hi)
        if vedi: print(it,'J %.6g duale %.6g gap %.1e liberi %d'%(J,-f0,gap,F.sum()))
        if gap<tol: break
        att=~(con&(z>=-1e-12)&(gr<0)); B=G[att][:,F]; H=np.diag(reg[att]+lm)+(B/(2*W[F]))@B.T; d=np.zeros(len(z)); d[att]=-np.linalg.solve(H,gr[att])
        if arco:
            a=1.; best=None
            # sale e scende finché migliora: ricerca sull'arco proiettato
            v=fq(P(z+a*d))
            if v<f0:
                while True:
                    v2=fq(P(z+2*a*d))
                    if v2<v: a*=2; v=v2
                    else: break
            else:
                while v>=f0-1e-4*a*abs(gr@d) and a>1e-10: a*=.5; v=fq(P(z+a*d))
            z=P(z+a*d); f0=v
            if a<=1e-10: break
    return z,it+1,mig
if __name__=='__main__':
    for da in (20,188,200):
        for nome,op in (('arco',dict()),('arco molle/100',dict(molle=.01))):
            z=None; g=[]
            for i in range(da,da+12):
                Q=leggi('/dev/shm/tmp/qp_%d.bin'%i); K=Q['k']+Q['nc']; z0=np.zeros(K); 
                if z is not None: z0[:Q['k']]=z[:Q['k']]; z0[Q['k']:]=z[Q['k']:] if len(z)==K else 0
                z,it,J=duale2(Q,z0,150,**op); g.append(it)
            print(da,nome,g,'J %.5g'%J)
