# PMC in anello chiuso (prototipo da portare in C++): ripianifica ogni 10 ms a partire dai piedi e dal baricentro veri.
import sys,time; import ctypes; from ik import *; from motore import *
BASE=dict(ts=1.6,tp=1.2,ta=.1,alza=.05,giu=.03,kd=3.,mx=.02,ma=.07,mi=.05,kz=60.,wf=.5,wc=.5,wp=20.,kp=100.,kv=20.,wt=1.,br=1.,avvio=.5,tr=.3,avanti=0.,fuori=0.,av=0.,larga=.157,giri=60,wn=.6,wtor=8.,wpel=2.,fine=1.5)
lim=lambda x,a,b:np.minimum(np.maximum(x,a),b); quint=lambda s:s**3*(10-15*s+6*s*s)
def Rz(a): return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]])
def jerk(x,v,a,xf,T,dt):       # minimo strappo dallo stato di adesso a xf fermo in T; ritorna lo stato fra dt
    if T<=dt: T=dt
    D=xf-x-v*T-a*T*T/2; V=-v-a*T; A=-a; c3=(10*D-4*V*T+A*T*T/2)/T**3; c4=(-15*D+7*V*T-A*T*T)/T**4; c5=(6*D-3*V*T+A*T*T/2)/T**5; t=dt
    return x+v*t+a*t*t/2+c3*t**3+c4*t**4+c5*t**5, v+a*t+3*c3*t*t+4*c4*t**3+5*c5*t**4, a+6*c3*t+12*c4*t*t+20*c5*t**3
class PMC:
    def __init__(s,c,M,**k):
        s.c=c; s.M=M; s.__dict__.update(BASE); s.__dict__.update(k); m=c.m; s.m=m; s.dt=.01; P0=c.piede; s.R0={x:P0['calcn_'+x][1].copy() for x in 'rl'}; s.terra=P0['calcn_r'][0][2]; s.oc=np.array([0,c.com0[1]-P0['calcn_r'][0][1]])
        ctypes.c_int.in_dll(L,'joi_giri').value=int(s.giri); M.par[0]=s.kp; M.par[1]=s.kv; M.par[3]=s.wt; s.g=9.81; s.massa=m.body_subtreemass[0]; s.peso=np.ones(m.nv); s.peso[:3]=0; s.peso[3:6]=s.br
        s.nom=c.q0.copy(); s.q=c.q0.copy(); s.pie={x:P0['calcn_'+x][0].copy() for x in 'rl'}; s.yaw=dict(r=0.,l=0.); s.cr=c.com0.copy(); s.vr=np.zeros(3); s.ar=np.zeros(3); s.qd=np.zeros(m.nv); s.f=.5; s.vuole=[]; s.fase=('ferma',s.avvio,None); s.tf=0.; s.com_t=s.cr.copy(); s.sw=None; s.zc=c.com0[2]; s.coda=[]; s.wn_=np.full(len(c.nomi),s.wn)
        s.passi=0
    def centro(s,x,p=None,y=None): p=s.pie[x] if p is None else p; y=s.yaw[x] if y is None else y; return p[:2]+(Rz(y)@np.r_[s.oc,0])[:2]
    def cammina(s,n,L_,gira=0.):   # programma n passi
        s.coda=[(L_,gira)]*(n-1)+[(0.,0.)]; s.primo='l'
    def prossima(s):
        k,_,x=s.fase
        if k in('ferma','fine') and s.coda: st=s.primo; s.fase=('sposta',s.ts,st)
        elif k=='sposta': s.fase=('alza',s.ta,x)
        elif k=='alza':
            sw='r' if x=='l' else 'l'; L_,g=s.coda.pop(0); y=s.yaw[x]+g; lato=-1 if sw=='r' else 1; base=s.pie[x]; d=Rz(y)@np.array([lato*s.larga,-L_,0]); s.arr=np.r_[(base+d)[:2],s.terra]; s.ya=y; s.da=s.pie[sw].copy(); s.yda=s.yaw[sw]; s.sw=sw; s.fase=('passo',s.tp,x)
        elif k=='passo':
            s.passi+=1; s.sw=None; nuovo='r' if x=='l' else 'l'
            s.fase=('sposta',s.ts,nuovo) if s.coda else ('chiudi',s.ts,None)
        elif k=='chiudi': s.fase=('fine',1e9,None)
        s.tf=0.
    def passo(s):
        c,M,m,dt=s.c,s.M,s.m,s.dt; c.fk(M.q); d=c.d
        ve={x:d.xpos[c.B('calcn_'+x)].copy() for x in 'rl'}; yv={}
        for x in 'rl': R=d.xmat[c.B('calcn_'+x)].reshape(3,3)@s.R0[x].T; yv[x]=np.arctan2(R[1,0],R[0,0])
        if s.tf>=s.fase[1]-1e-9: s.prossima()
        k,T,x=s.fase; al=dt/s.tr
        for y in 'rl':             # i piedi d'appoggio: il riferimento segue dove sono davvero
            if y!=s.sw: s.pie[y][:2]+=al*(ve[y][:2]-s.pie[y][:2]); s.yaw[y]+=al*(yv[y]-s.yaw[y]); s.pie[y][2]+=al*(s.terra-s.pie[y][2])
        # dove deve andare il baricentro
        rest=max(T-s.tf,dt)
        if k in('sposta','alza','passo'):
            t=s.centro(x)+ (Rz(s.yaw[x])@np.array([(1 if x=='l' else -1)*s.fuori,-s.avanti,0]))[:2]; z=s.zc-s.giu
            if k!='sposta': rest=max(rest,.3)
        else: t=(s.centro('r')+s.centro('l'))/2; z=s.zc; rest=min(rest,1.) if k=='fine' else rest
        if k=='ferma': rest=.5; z=s.zc
        if s.coda or k in('sposta','alza','passo'): z=s.zc-s.giu
        s.cr[:2],s.vr[:2],s.ar[:2]=jerk(s.cr[:2],s.vr[:2],s.ar[:2],t,rest,dt); s.cr[2],s.vr[2],s.ar[2]=jerk(s.cr[2],s.vr[2],s.ar[2],z,max(.4,rest if k in('sposta','chiudi') else .8),dt)
        # il piede che si muove
        if s.sw:
            u=min(1,(s.tf+dt)/T); h=quint(lim((u-.1)/.8,0,1)); s.pie[s.sw][:2]=s.da[:2]+(s.arr[:2]-s.da[:2])*h; s.yaw[s.sw]=s.yda+(s.ya-s.yda)*h; s.pie[s.sw][2]=s.da[2]*(1-h)+s.terra*h+s.alza*(quint(min(1,u/.35)) if u<.65 else quint((1-u)/.35))
        # la posa
        ym=(s.yaw['r']+s.yaw['l'])/2; Q_=Rz(ym)
        C_=[('pos','calcn_'+y,s.pie[y],100) for y in 'rl']+[('rot','calcn_'+y,Rz(s.yaw[y])@s.R0[y],30) for y in 'rl']+[('com',0,s.cr,100),('rot','torso',Q_@c.torso0,s.wtor),('rot','pelvis',Q_@c.pelviR0,s.wpel)]
        q=c.risolvi(s.q,C_,peso_nom=s.wn_,giri=2,tol=1e-5); qd=np.zeros(m.nv); mj.mj_differentiatePos(m,qd,dt,s.q,q); qa=lim((qd-s.qd)/dt,-60,60)
        # le forze: punto di pressione che riporta il baricentro sul piano (componente divergente)
        co,vc=M.com[:3].copy(),M.com[3:].copy(); om=np.sqrt(s.g/s.cr[2]); xi=co[:2]+vc[:2]/om; xr=s.cr[:2]+s.vr[:2]/om; pr=s.cr[:2]-s.ar[:2]/om**2; p=pr+(1+s.kd/om)*(xi-xr)
        r_,l_=s.centro('r',ve['r'],yv['r']),s.centro('l',ve['l'],yv['l']); D_=l_-r_; f=lim((p-r_)@D_/(D_@D_),0,1)
        if s.sw=='r': f=1.
        if s.sw=='l': f=0.
        e=p-(r_+f*D_); cop=[]
        for y,o in (('r',r_),('l',l_)): R=Rz(yv[y])[:2,:2]; b=R.T@e; b=np.array([lim(b[0],-s.mx,s.mx),lim(b[1],-s.ma,s.mi)]); cop.append(o+R@b)
        p=(1-f)*cop[0]+f*cop[1]; a=np.zeros(3); a[:2]=s.g/co[2]*(co[:2]-p); a[2]=s.kz*(s.cr[2]-co[2])+2*np.sqrt(s.kz)*(s.vr[2]-vc[2])+s.ar[2]; F=s.massa*(a+[0,0,s.g]); a[:2]*=1
        v=M.passo(q,qd,qa,forza=F,wf=(s.wf,)*3,carico=(F[2]*(1-f),F[2]*f),wc=s.wc,pressione=np.r_[cop[0],cop[1]],wp=s.wp,peso=s.peso)
        s.q=q; s.qd=qd; s.tf+=dt; s.p=p; s.ve=ve; s.xe=xi-xr
        return v
def prova(L_=.1,n=6,gira=0.,seme=0,spinta=0.,vedi=0,c=None,tmax=60.,**k):
    c=c or Corpo(); M=Motore(); M.avvia(c.q0,1e9); s=PMC(c,M,**k); s.cammina(n,L_,gira); t=0; t0=time.time(); em=0; r=np.random.default_rng(seme); ist=r.uniform(1,8); dire=r.uniform(0,2*np.pi)
    while t<tmax:
        if spinta: at=ist<=t<ist+.15; L.jx_forza(M.x,spinta*np.cos(dire)*at,spinta*np.sin(dire)*at,0)
        v=s.passo(); t+=.01; em=max(em,np.abs(s.xe).max())
        if vedi and int(round(t*100))%vedi==0: fo=M.forze(); print('%.2f %s %s com-rif %s xi-xr %s p %s cop %s carico %s  z %.0f piedi-rif %s %s'%(t,s.fase[0],s.fase[2],(1000*(M.com[:2]-s.cr[:2])).round(),(1000*s.xe).round(),(1000*s.p).round(),(1000*fo[8:10]).round(),M.car.round(),1000*(M.com[2]-s.cr[2]),(1000*(s.ve['r']-s.pie['r'])).round(),(1000*(s.ve['l']-s.pie['l'])).round()))
        if not v: break
        if s.fase[0]=='fine' and s.tf>s.fine: break
    e=M.esito(); en=M.energia(); return dict(piedi=int(bool(v)),t=round(t,2),passi=s.passi,avanti=round(float(c.com0[1]-M.com[1]),3),errore=round(float(e[2]),2),xi=round(1000*em),W=round(float(en[1])),iter=round(float(e[4]),1),ms=round(float(e[3]),1),sec=round(time.time()-t0,1))
if __name__=='__main__': k=dict((a.split('=')[0],float(a.split('=')[1])) for a in sys.argv[1:]); k={a:(int(v) if a in('n','seme','vedi') else v) for a,v in k.items()}; print(' '.join(sys.argv[1:]),'→',prova(**k))
