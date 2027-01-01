# PMC in anello chiuso (prototipo da portare in C++): ripianifica ogni 10 ms a partire dai piedi e dal baricentro veri.
import sys,time; import ctypes; from ik import *; from motore import *
BASE=dict(td=.5,tp=.9,td0=1.0,rul=0.,dent=0.,kpie=0.,filt=1.,alza=.05,giu=.06,kd=3.,mx=.02,ma=.07,mi=.05,kz=60.,wf=.5,wc=.5,wp=20.,kp=100.,kv=20.,wt=1.,br=1.,avvio=.5,tr=.3,avanti=0.,fuori=0.,av=0.,larga=.157,giri=60,wn=.6,wtor=8.,wpel=2.,fine=1.5,mesc=0.,tal=2.,punta=1.,wdita=10.)
lim=lambda x,a,b:np.minimum(np.maximum(x,a),b); quint=lambda s:s**3*(10-15*s+6*s*s)
def Rz(a): return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]])
def jerk(x,v,a,xf,T,dt):       # minimo strappo dallo stato di adesso a xf fermo in T; ritorna lo stato fra dt
    if T<=dt: T=dt
    D=xf-x-v*T-a*T*T/2; V=-v-a*T; A=-a; c3=(10*D-4*V*T+A*T*T/2)/T**3; c4=(-15*D+7*V*T-A*T*T)/T**4; c5=(6*D-3*V*T+A*T*T/2)/T**5; t=dt
    return x+v*t+a*t*t/2+c3*t**3+c4*t**4+c5*t**5, v+a*t+3*c3*t*t+4*c4*t**3+5*c5*t**4, a+6*c3*t+12*c4*t*t+20*c5*t**3
class PMC:
    def __init__(s,c,M,**k):
        s.c=c; s.M=M; s.__dict__.update(BASE); s.__dict__.update(k); m=c.m; s.m=m; s.dt=.01; P0=c.piede; s.R0={x:P0['calcn_'+x][1].copy() for x in 'rl'}; s.terra=P0['calcn_r'][0][2]; s.ball=P0['calcn_r'][1].T@(P0['toes_r'][0]-P0['calcn_r'][0]); s.ballx={x:P0['calcn_'+x][1].T@(P0['toes_'+x][0]-P0['calcn_'+x][0]) for x in 'rl'}; s.Rt={x:P0['toes_'+x][1].copy() for x in 'rl'}; s.oc=np.array([0,c.com0[1]-P0['calcn_r'][0][1]])
        ctypes.c_int.in_dll(L,'joi_giri').value=int(s.giri); M.par[0]=s.kp; M.par[1]=s.kv; M.par[3]=s.wt; s.g=9.81; s.massa=m.body_subtreemass[0]; s.peso=np.ones(m.nv); s.peso[:3]=0; s.peso[3:6]=s.br
        s.nom=c.q0.copy(); s.q=c.q0.copy(); s.pie={x:P0['calcn_'+x][0].copy() for x in 'rl'}; s.yaw=dict(r=0.,l=0.); s.cr=c.com0.copy(); s.vr=np.zeros(3); s.ar=np.zeros(3); s.qd=np.zeros(m.nv); s.f=.5; s.vuole=[]; s.fase=('ferma',s.avvio,None); s.tf=0.; s.com_t=s.cr.copy(); s.sw=None; s.zc=c.com0[2]; s.coda=[]; s.wn_=np.full(len(c.nomi),s.wn)
        s.passi=0; s.pr=(s.centro('r')+s.centro('l'))/2; s.p0=s.pr.copy()
    def centro(s,x,p=None,y=None): p=s.pie[x] if p is None else p; y=s.yaw[x] if y is None else y; return p[:2]+(Rz(y)@np.r_[s.oc,0])[:2]
    def cammina(s,n,L_,gira=0.):   # programma n passi
        s.coda=[(L_,gira)]*(n-1)+[(0.,0.)]; s.primo='l'
    def appoggio(s,x,p=None,y=None):     # punto di pressione voluto sotto il piede x
        y=s.yaw[x] if y is None else y; return s.centro(x,p,y)+(Rz(y)@np.array([(-1 if x=='l' else 1)*s.dent,0,0]))[:2]
    def arrivo(s,x,base,y,L_,g):         # dove va l'altro piede, dato quello d'appoggio
        y=y+g; lato=-1 if x=='l' else 1; return np.r_[(base+Rz(y)@np.array([lato*s.larga,-L_,0]))[:2],s.terra],y
    def prossima(s):
        k,_,x=s.fase; s.p0=s.pr.copy()
        if k in('ferma','fine') and s.coda: s.fase=('sposta',s.td0,s.primo)
        elif k=='sposta':
            sw='r' if x=='l' else 'l'; L_,g=s.coda.pop(0); s.arr,s.ya=s.arrivo(x,s.pie[x],s.yaw[x],L_,g); c=s.c; c.fk(s.q); s.da=c.d.xpos[c.B('calcn_'+sw)].copy(); s.yda=s.yaw[sw]; s.sw=sw; s.fase=('passo',s.tp,x)
        elif k=='passo':
            s.passi+=1; s.sw=None; s.pie['r' if x=='l' else 'l'][:2]=s.arr[:2]; s.fase=('sposta',s.td,'r' if x=='l' else 'l') if s.coda else ('chiudi',s.td0,None)
        elif k=='chiudi': s.fase=('fine',1e9,None)
        s.tf=0.
    def piano(s):                        # i tratti futuri del punto di pressione: (durata, da, a); da qui la componente divergente voluta
        k,T,x=s.fase; med=lambda a,b:(a+b)/2; P={y:s.appoggio(y) for y in 'rl'}; Tr=[]; rest=max(T-s.tf,0)
        if k in('ferma','fine') : 
            Tr=[(rest,med(P['r'],P['l']),med(P['r'],P['l']))]; 
            if not s.coda: return Tr
        u=s.tf/T
        if k=='chiudi': m_=med(P['r'],P['l']); return [(rest,s.p0+(m_-s.p0)*u,m_)]
        pie={y:s.pie[y].copy() for y in 'rl'}; yaw=dict(s.yaw); coda=list(s.coda); pre=None
        if k in('ferma','fine'): x=s.primo; pre=Tr[-1][2]; Tr.append((s.td0,pre,P[x]))
        elif k=='sposta': Tr=[(rest,s.p0+(P[x]-s.p0)*u,P[x])]
        elif k=='passo': Tr=[(rest,P[x],P[x])]; o=s.sw; pie[o]=s.arr.copy(); yaw[o]=s.ya; pre=P[x]; nuovo=s.appoggio(o,pie[o],yaw[o]); Tr.append((s.td,pre,nuovo) if coda else (s.td0,pre,med(pre,nuovo))); x=o
        for i,(L_,g) in enumerate(coda[:4]):          # quattro passi avanti bastano: e^(−ωt) spegne il resto
            q_=s.appoggio(x,pie[x],yaw[x]); Tr.append((s.tp,q_,q_)); o='r' if x=='l' else 'l'; pie[o],yaw[o]=s.arrivo(x,pie[x],yaw[x],L_,g); n_=s.appoggio(o,pie[o],yaw[o]); ultimo=i==len(coda)-1; Tr.append((s.td,q_,n_) if not ultimo else (s.td0,q_,med(q_,n_))); x=o
        return Tr
    @staticmethod
    def divergente(Tr,om):               # ξ adesso perché tutto finisca fermo sull'ultimo punto
        xi=Tr[-1][2].copy()
        for D,a,b in reversed(Tr):
            if D<1e-9: continue
            e=np.exp(-om*D) if D<50 else 0.; xi=a*(1-e)+(b-a)/D*((1-e*(1+om*D))/om if D<50 else 0)+e*xi
        return xi
    def passo(s):
        c,M,m,dt=s.c,s.M,s.m,s.dt; c.fk(M.q); d=c.d
        ve={x:d.xpos[c.B('calcn_'+x)].copy() for x in 'rl'}; yv={}
        dita={x:d.xpos[c.B('toes_'+x)].copy() for x in 'rl'}
        for x in 'rl': R=d.xmat[c.B('calcn_'+x)].reshape(3,3)@s.R0[x].T; yv[x]=np.arctan2(R[1,0],R[0,0])
        if s.tf>=s.fase[1]-1e-9: s.prossima()
        k,T,x=s.fase; al=dt/s.tr
        for y in 'rl':             # i piedi d'appoggio: il riferimento segue dove sono davvero
            if y!=s.sw: s.pie[y][:2]+=al*(ve[y][:2]-s.pie[y][:2]); s.yaw[y]+=al*(yv[y]-s.yaw[y]); s.pie[y][2]+=al*(s.terra-s.pie[y][2])
        # dove deve andare il baricentro: la componente divergente che chiede il piano dei passi, fra dt; il baricentro la insegue
        om=np.sqrt(s.g/(s.zc-s.giu)); Tr=s.piano(); s.pr=Tr[0][1]; x0=s.divergente(Tr,om); D0,a0,b0=Tr[0]; x1=x0+om*(x0-(a0+(b0-a0)*min(1,dt/2/max(D0,dt))))*dt
        s.xr0=x0; s.cr[:2]+=(s.M.com[:2]-s.cr[:2])*s.mesc; vn=om*(x1-s.cr[:2]); s.ar[:2]=om*om*(s.cr[:2]-s.pr); s.vr[:2]=vn; s.cr[:2]+=vn*dt
        muove=bool(s.coda) or s.sw is not None or (k=='sposta'); z=s.zc-s.giu if muove else s.zc; s.cr[2],s.vr[2],s.ar[2]=jerk(s.cr[2],s.vr[2],s.ar[2],z,.8,dt)
        # il piede che si muove
        if s.sw:
            u=min(1,(s.tf+dt)/T); h=quint(lim((u-.1)/.8,0,1)); s.pie[s.sw][:2]=s.da[:2]+(s.arr[:2]-s.da[:2])*h; s.yaw[s.sw]=s.yda+(s.ya-s.yda)*h; s.pie[s.sw][2]=s.da[2]*(1-h)+s.terra*h+s.alza*(quint(min(1,u/.35)) if u<.65 else quint((1-u)/.35))
        # la posa
        ym=(s.yaw['r']+s.yaw['l'])/2; Q_=Rz(ym)
        # il piede dietro, mentre si scarica, può alzare il tallone: resta fermo l'avampiede e l'inclinazione è libera quanto serve
        o=('l' if x=='r' else 'r') if k=='sposta' else None; u_=quint(min(1,(s.tf+dt)/T)); C_=[]
        for y in 'rl':
            Ry=Rz(s.yaw[y])@s.R0[y]; asse=Rz(s.yaw[y])[:,0]; l=1.
            if s.tal<30:
                if y==o and s.passi+(1 if s.coda else 0)>0: l=1-u_
                elif y==s.sw: l=quint(min(1,max(0,(s.tf+dt)/T/.6)))
            wp_=30*np.eye(3)-(30-s.tal)*(1-l)*np.outer(asse,asse)
            if y==o: C_.append(('pos','calcn_'+y,s.pie[y]+Ry@s.ballx[y],100,s.ballx[y]))
            else: C_.append(('pos','calcn_'+y,s.pie[y],100))
            C_+= [('rot','calcn_'+y,Ry,wp_),('rot','toes_'+y,Rz(s.yaw[y])@s.Rt[y],s.wdita)]
        C_+=[('com',0,s.cr,100),('rot','torso',Q_@c.torso0,s.wtor),('rot','pelvis',Q_@c.pelviR0,s.wpel)]
        q=c.risolvi(s.q,C_,peso_nom=s.wn_,giri=2,tol=1e-5); qd=np.zeros(m.nv); mj.mj_differentiatePos(m,qd,dt,s.q,q); qa=lim((qd-s.qd)/dt,-60,60)
        # le forze: punto di pressione che riporta il baricentro sul piano (componente divergente)
        co,vc=M.com[:3].copy(),M.com[3:].copy(); om=np.sqrt(s.g/s.cr[2]); xi=co[:2]+vc[:2]/om; xr=s.xr0; pr=s.pr; p=pr+(1+s.kd/om)*(xi-xr)
        r_,l_=s.centro('r',ve['r'],yv['r']),s.centro('l',ve['l'],yv['l']); av={y:u_*s.punta if y==o and s.tal<30 else 0. for y in 'rl'}; r_=r_+av['r']*(dita['r'][:2]-r_); l_=l_+av['l']*(dita['l'][:2]-l_); D_=l_-r_; f=lim((p-r_)@D_/(D_@D_),0,1)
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
        if vedi and int(round(t*100))%vedi==0: fo=M.forze(); DG=np.array((ctypes.c_double*8).in_dll(L,'joi_diag')); print('giri %d scarto %.0e J %.0f'%(DG[4],DG[5],DG[0]),end=' '); print('%.2f %s %s com-rif %s xi-xr %s p %s cop %s carico %s  z %.0f piedi-rif %s %s'%(t,s.fase[0],s.fase[2],(1000*(M.com[:2]-s.cr[:2])).round(),(1000*s.xe).round(),(1000*s.p).round(),(1000*fo[8:10]).round(),M.car.round(),1000*(M.com[2]-s.cr[2]),(1000*(s.ve['r']-s.pie['r'])).round(),(1000*(s.ve['l']-s.pie['l'])).round()))
        if not v: break
        if s.fase[0]=='fine' and s.tf>s.fine: break
    e=M.esito(); en=M.energia(); return dict(piedi=int(bool(v)),t=round(t,2),passi=s.passi,avanti=round(float(c.com0[1]-M.com[1]),3),errore=round(float(e[2]),2),xi=round(1000*em),W=round(float(en[1])),iter=round(float(e[4]),1),ms=round(float(e[3]),1),sec=round(time.time()-t0,1))
if __name__=='__main__': k=dict((a.split('=')[0],float(a.split('=')[1])) for a in sys.argv[1:]); k={a:(int(v) if a in('n','seme','vedi') else v) for a,v in k.items()}; print(' '.join(sys.argv[1:]),'→',prova(**k))
