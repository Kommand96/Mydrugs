from qp import *
def duale(Q,z,n=100,tol=1e-5,lm=0.,vedi=False,scala=1.):
    G,W,lo,hi,k=Q['G'],Q['W'],Q['lo'],Q['hi'],Q['k']; reg=np.r_[np.full(k,1/(2*Q['w'])),np.full(Q['nc'],1/(2*Q['ws']))]; r=np.r_[Q['y'],-Q['f']]; st=[]; con=np.arange(len(r))>=k; z=z.copy(); z[con]=np.minimum(z[con],0); fq=lambda z:(lambda x:-(x@(W*x)+(G.T@z)@x-z@r-.5*z@(reg*z)))(np.clip(-(G.T@z)/(2*W),lo,hi)); mig=(np.inf,None)
    for it in range(n):
        c=G.T@z; x=np.clip(-c/(2*W),lo,hi); gr=-(G@x-r-reg*z); J=costo(Q,x); phi=fq(z); mig=min(mig,(J,it)); gap=(mig[0]+phi)/mig[0]; st.append((J,gap)); F=(x>lo)&(x<hi)
        if vedi: print(it,'J %.6g migliore %.6g duale %.6g gap %.1e liberi %d'%(J,mig[0],-phi,gap,F.sum()))
        if gap<tol: break
        att=~(con&(z>=-1e-12)&(gr<0))
        for _ in range(10):
            B=G[att][:,F]; H=np.diag(reg[att]+lm)+(B/(2*W[F]))@B.T; d=np.zeros(len(z)); d[att]=-np.linalg.solve(H,gr[att]); b=att&con&(z>=-1e-12)&(d>0)
            if not b.any(): break
            att&=~b
        d[con&(z>=-1e-12)&(d>0)]=0; amax=np.min(np.where(con&(d>0),-z/np.where(d>0,d,1),np.inf)); cd=G.T@d
        dphi=lambda a:-(np.clip(-(c+a*cd)/(2*W),lo,hi)@cd)+d@r+(z+a*d)@(reg*d)
        if dphi(0)>=0: st.append(('?',0)); break
        l,h=0.,1.
        while dphi(h)<0 and h<min(amax,1e6): l,h=h,2*h
        h=min(h,amax)
        if dphi(h)>0:
            for _ in range(60): q=(l+h)/2; (l,h)=(q,h) if dphi(q)<0 else (l,q)
        z=z+h*d; z[con]=np.minimum(z[con],0)
    return z,st
if __name__=='__main__':
    for f in sorted(glob.glob('/dev/shm/tmp/qp_*.bin'))[::4]:
        Q=leggi(f); K=Q['k']+Q['nc']; z,st=duale(Q,np.zeros(K)); print(f[-12:],'da zero: giri',len(st),'J %.6g'%min(s[0] for s in st if s[0]!='?'),end=' | '); 
        Q2=dict(Q); 
        # partenza dalle attivazioni precedenti: z = residui/reg
        e=Q['G']@Q['xp']-np.r_[Q['y'],-Q['f']]; reg=np.r_[np.full(Q['k'],.5),np.full(Q['nc'],1/(2*Q['ws']))]; z0=e/reg; z0[Q['k']:]=np.minimum(z0[Q['k']:],0); z,st2=duale(Q,z0); print('dalle attivazioni: giri',len(st2))
    Q=leggi('/dev/shm/tmp/qp_194.bin'); duale(Q,np.zeros(Q['k']+Q['nc']),40,vedi=True)
