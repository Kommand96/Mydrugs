import numpy as np,sys,glob
def leggi(f):
    b=np.fromfile(f); nx,k,nc=map(int,b[:3]); w,ws=b[3:5]; K=k+nc; i=8; G=b[i:i+nx*K].reshape(nx,K).T; i+=nx*K; W=b[i:i+nx]; i+=nx; lo=b[i:i+nx]; i+=nx; hi=b[i:i+nx]; i+=nx; y=b[i:i+k]; i+=k; f_=b[i:i+nc]; i+=nc; xp=b[i:i+nx]; return dict(G=G,W=W,lo=lo,hi=hi,y=y,f=f_,xp=xp,k=k,nc=nc,nx=nx,w=w,ws=ws)
def costo(Q,x): e=Q['G']@x; a=e[:Q['k']]-Q['y']; v=np.minimum(e[Q['k']:]+Q['f'],0); return Q['W']@(x*x)+Q['w']*a@a+Q['ws']*v@v
def primale(Q,x,n=200,tol=1e-8,vedi=False,eps=0.):
    G,W,lo,hi,k=Q['G'],Q['W'],Q['lo'],Q['hi'],Q['k']; R=np.r_[np.full(k,2*Q['w']),np.full(Q['nc'],2*Q['ws'])]; t=np.r_[Q['y'],-Q['f']]; x=np.clip(x,lo,hi); st=[]
    for it in range(n):
        e=G@x-t; att=np.ones(len(e),bool); att[k:]=e[k:]<0; z=R*e*att; g=2*W*x+G.T@z; J=costo(Q,x); xz=np.clip(-(G.T@z)/(2*W),lo,hi); phi=xz@(W*xz)+(G.T@z)@xz-z@t-.5*z@(z/R); gap=(J-phi)/J; st.append((J,gap))
        if gap<tol: break
        F=~(((x<=lo+eps)&(g>0))|((x>=hi-eps)&(g<0))); B=G[att][:,F]; D=1/(2*W[F]); H=np.diag(1/R[att])+(B*D)@B.T; u=np.linalg.solve(H,B@(D*g[F])); d=np.zeros(len(x)); d[F]=-D*g[F]+D*(B.T@u); p=np.clip(x+d,lo,hi)-x
        if g@p>=0: st.append('non scende'); break
        Gp=G@p; a=1.
        f=lambda a:costo(Q,x+a*p)
        # ricerca esatta
        l,h=0.,1.
        for _ in range(50): m1,m2=l+(h-l)/3,h-(h-l)/3; (l,h)=(l,m2) if f(m1)<f(m2) else (m1,h)
        a=(l+h)/2; a=1. if f(1.)<=f(a) else a
        x=x+a*p
        if vedi: print(it,'J %.6g gap %.2e passo %.3g liberi %d'%(J,gap,a,F.sum()))
    return x,st
if __name__=='__main__':
    for f in sorted(glob.glob('/dev/shm/tmp/qp_*.bin'))[::6]:
        Q=leggi(f); x,st=primale(Q,Q['xp'],vedi='-v' in sys.argv); print(f[-12:],'k',Q['k'],'nc',Q['nc'],'giri',len(st),'J da %.6g a %.6g gap %s'%(st[0][0],st[-1][0] if len(st[-1])==2 else -1,st[-1][1]),'W',Q['W'].min(),Q['W'].max(),'larghezza media dei limiti',(Q['hi']-Q['lo']).mean().round(3))
