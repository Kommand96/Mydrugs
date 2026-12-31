# riferimento per il cammino: passi, baricentro col controllo in anteprima (ZMP), cinematica inversa. cammino.py <uscita.bin> passi lunghezza T doppio alza
import sys; from ik import *
def anteprima(zmp,zc,dt,N=160,Qe=1.,R=1e-6):
    g=9.81; A=np.array([[1,dt,dt*dt/2],[0,1,dt],[0,0,1]]); B=np.array([[dt**3/6],[dt*dt/2],[dt]]); C=np.array([[1,0,-zc/g]])
    Bt=np.vstack([C@B,B]); It=np.array([[1],[0],[0],[0.]]); Ft=np.vstack([C@A,A]); At=np.hstack([It,Ft]); Q=np.zeros((4,4)); Q[0,0]=Qe
    P=Q.copy()
    for _ in range(4000): P=At.T@P@At-At.T@P@Bt@np.linalg.inv(R+Bt.T@P@Bt)@Bt.T@P@At+Q
    K=np.linalg.inv(R+Bt.T@P@Bt)@Bt.T@P; Gi=(K@It)[0,0]; Gx=K@Ft; Ac=At-Bt@K@At; X=-Ac.T@P@It; G=np.zeros(N); G[0]=-Gi
    for i in range(1,N): G[i]=(np.linalg.inv(R+Bt.T@P@Bt)@Bt.T@X)[0,0]; X=Ac.T@X
    out=[]
    x=np.array([zmp[0],0,0.]); s=0; Z=np.concatenate([zmp,np.full(N,zmp[-1])])
    for k in range(len(zmp)):
        out.append(x.copy()); p=(C@x)[0]; s+=p-Z[k]; u=-Gi*s-(Gx@x)[0]-G@Z[k+1:k+1+N] if k+1+N<=len(Z) else 0; x=A@x+B[:,0]*u
    return np.array(out)
def scrivi(f,c,T,Q,dt):
    n=len(Q); m=c.m; QD=np.zeros((n,m.nv)); 
    for i in range(1,n-1): mj.mj_differentiatePos(m,QD[i],2*dt,Q[i-1],Q[i+1])
    QDD=np.zeros_like(QD); QDD[1:-1]=(QD[2:]-QD[:-2])/(2*dt)
    with open(f,'wb') as h: 
        for a in ([n,dt],Q,QD,QDD,[0]*6): np.asarray(a,'<f8').ravel().tofile(h)
quint=lambda s:s**3*(10-15*s+6*s*s)
def cammino(c,passi=6,L=.3,T=.7,ds=.25,alza=.05,dt=.01,avvio=1.0,larga=1.0,com_giu=.02):
    P=c.piede; R0={k:P['calcn_'+k][1] for k in 'rl'}; off=np.array([0,c.com0[1]-P['calcn_r'][0][1]])     # centro d'appoggio, davanti al tallone
    pos={k:P['calcn_'+k][0].copy() for k in 'rl'}; mezzo=(pos['r']+pos['l'])/2
    for k in 'rl': pos[k][0]=mezzo[0]+(pos[k][0]-mezzo[0])*larga
    n0=int(round(avvio/dt)); nT=int(round(T/dt)); nd=int(round(ds*T/dt)); N=2*n0+passi*nT; t=np.arange(N)*dt
    piedi={k:np.tile(pos[k],(N,1)) for k in 'rl'}; zmp=np.zeros((N,2)); zmp[:]=mezzo[:2]+off; cur={k:pos[k].copy() for k in 'rl'}; stance='l'
    for i in range(passi):
        sw='r' if stance=='l' else 'l'; a=n0+i*nT; b=a+nT; passo=L if 0<i<passi-1 else L/2
        arr=cur[sw].copy(); arr[1]=cur[stance][1]-(passo if i<passi-1 else 0)
        zmp[a:b]=cur[stance][:2]+off
        for k in range(nd,nT): s=(k-nd)/(nT-nd); q=quint(s); piedi[sw][a+k]=cur[sw]+(arr-cur[sw])*q; piedi[sw][a+k][2]+=alza*64*(s*(1-s))**3
        piedi[sw][b:]=arr; cur[sw]=arr; stance=sw
    zmp[n0+passi*nT:]=(cur['r'][:2]+cur['l'][:2])/2+off
    # la ZMP passa da un piede all'altro in un quarto di passo
    kr=np.ones(max(1,nd)); kr/=kr.sum(); z=np.array([np.convolve(np.pad(zmp[:,j],(nd,nd),'edge'),kr,'same')[nd:-nd] for j in (0,1)]).T
    zc=c.com0[2]-com_giu; com=np.array([anteprima(z[:,j],zc,dt)[:,0] for j in (0,1)]).T
    Q=np.zeros((N,c.m.nq)); q=c.q0.copy(); w=np.full(len(c.nomi),.6); 
    peg=0
    for i in range(N):
        g=quint(min(1,i*dt/.8)); h=quint(min(1,(N-1-i)*dt/.8)); k=min(g,h)
        C=[('pos','calcn_'+s,piedi[s][i],100) for s in 'rl']+[('rot','calcn_'+s,R0[s],30) for s in 'rl']+[('com',0,np.array([com[i,0],com[i,1],c.com0[2]-com_giu*k]),100),('rot','torso',c.torso0,5),('rot','pelvis',c.pelviR0,2)]
        q=c.risolvi(q,C,peso_nom=w,giri=25 if i==0 else 6,tol=1e-5); Q[i]=q; peg=max(peg,np.linalg.norm(c.d.xpos[c.B('calcn_r')]-piedi['r'][i]),np.linalg.norm(c.d.subtree_com[0][:2]-com[i]))
    return t,Q,dict(piedi=piedi,zmp=z,com=com,peggiore=peg)
if __name__=='__main__':
    c=Corpo(); a=[float(x) for x in sys.argv[2:]]; t,Q,i=cammino(c,int(a[0]),*a[1:]); print('peggiore',i['peggiore'],'durata',t[-1]); scrivi(sys.argv[1],c,t,Q,.01)
