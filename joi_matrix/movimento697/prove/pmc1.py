# cammino lento in equilibrio statico: peso su un piede, passo, peso sull'altro. lento.py passi L chiave=valore
import sys,time; from ik import *; from motore import *
O=dict(ts=1.6,tp=1.4,ta=.3,alza=.05,giu=.03,ki=0.,kc=0.,vedi=0,wb=1.,wt=1.,avvio=.6,cap=.03,entro=0.,dietro=0.,mostra=0,giri=200,bxy=0.,bz=0.,br=1.,mx=.02,ma=.07,mi=.05,kd=2.,kz=60.,kl=0.,wf=.5,wc=.5,wp=20.,kp=100.,kv=20.); O.update({k:float(v) for k,v in (x.split('=') for x in sys.argv[3:])}); G=type('G',(),O); passi=int(sys.argv[1]); L_=float(sys.argv[2])
quint=lambda s:s**3*(10-15*s+6*s*s); c=Corpo(); m=c.m; dt=.01; P0=c.piede; R0={k:P0['calcn_'+k][1] for k in 'rl'}; terra=P0['calcn_r'][0][2]
off=np.array([0,c.com0[1]-P0['calcn_r'][0][1]+G.dietro]); pie={k:P0['calcn_'+k][0].copy() for k in 'rl'}; com=c.com0.copy(); piani=[]   # (durata, com_a, piede, arrivo)
def dentro(k,s): return s*np.array([G.entro,0])
seq=[]; st='l'; seq.append((G.avvio,com.copy(),None,None)); zc=c.com0[2]-G.giu
f={k:v.copy() for k,v in pie.items()}
for i in range(passi):
    sw='r' if st=='l' else 'l'; sg=-1 if st=='l' else 1; x=np.r_[f[st][:2]+off+[sg*G.entro,0],zc]; seq.append((G.ts,x,None,None)); a=f[sw].copy(); a[1]=f[st][1]-(L_ if i<passi-1 else 0); seq.append((G.ta,x,None,None)); seq.append((G.tp,x,sw,a.copy())); f[sw]=a; st=sw
mm=(f['r'][:2]+f['l'][:2])/2+off; seq.append((G.ts,np.r_[mm,c.com0[2]],None,None)); seq.append((1.,np.r_[mm,c.com0[2]],None,None))
Cm=[com];Pr=[pie['r'].copy()];Pl=[pie['l'].copy()];App=[]
for d,x,sw,a in seq:
    n=int(round(d/dt)); c0=Cm[-1].copy(); p0=dict(r=Pr[-1].copy(),l=Pl[-1].copy())
    for i in range(1,n+1):
        s=quint(i/n); Cm.append(c0+(x-c0)*s); q_={k:v.copy() for k,v in p0.items()}
        if sw: u=i/n; h=quint(np.clip((u-.1)/.8,0,1)); q_[sw][:2]=p0[sw][:2]+(a[:2]-p0[sw][:2])*h; q_[sw][2]=terra+G.alza*(quint(min(1,u/.35)) if u<.65 else quint((1-u)/.35))
        Pr.append(q_['r']);Pl.append(q_['l']); App.append(sw)
Cm,Pr,Pl=map(np.array,(Cm,Pr,Pl)); N=len(Cm); wn=np.full(len(c.nomi),.6); q=c.q0.copy(); Q=[q.copy()]; peg=0; t0=time.time()
for i in range(1,N):
    C=[('pos','calcn_r',Pr[i],100),('pos','calcn_l',Pl[i],100)]+[('rot','calcn_'+s,R0[s],30) for s in 'rl']+[('com',0,Cm[i],100),('rot','torso',c.torso0,8),('rot','pelvis',c.pelviR0,2)]
    q=c.risolvi(q,C,peso_nom=wn,giri=3,tol=1e-5); Q.append(q.copy())
c.fk(Q[-1]); QD=np.zeros((N,m.nv)); [mj.mj_differentiatePos(m,QD[i],2*dt,Q[i-1],Q[i+1]) for i in range(1,N-1)]; QA=np.zeros_like(QD); QA[1:-1]=(QD[2:]-QD[:-2])/(2*dt); res=max(np.abs(c.fk(Q[i]) or c.d.xpos[c.B('calcn_r')]-Pr[i]).max() for i in range(0,N,20)); tik=time.time()-t0
M=Motore(); __import__('ctypes').c_int.in_dll(L,'joi_giri').value=int(G.giri); M.par[3]=G.wt; M.par[0]=G.kp; M.par[1]=G.kv; M.avvia(Q[0],1e9); cad=None; E=[]; massa=m.body_subtreemass[0]; g=9.81; om=np.sqrt(g/zc)
peso=np.ones(m.nv); peso[:2]=G.bxy; peso[2]=G.bz; peso[3:6]=G.br; off=np.array([0,c.com0[1]-P0['calcn_r'][0][1]]); lim=lambda x,a,b:np.minimum(np.maximum(x,a),b); Ac=np.zeros_like(Cm); Ac[1:-1]=(Cm[2:]-2*Cm[1:-1]+Cm[:-2])/dt/dt; Vc=np.gradient(Cm,dt,axis=0); su=1.
for i in range(1,N):
    co,ve=M.com[:3].copy(),M.com[3:].copy(); xr=Cm[i,:2]+Vc[i,:2]/om; pr=Cm[i,:2]-Ac[i,:2]/om**2; xi=co[:2]+ve[:2]/om; p=pr+(1+G.kd/om)*(xi-xr)
    app=App[i-1]; r_,l_=Pr[i,:2]+off,Pl[i,:2]+off; mx,ma,mi=G.mx,G.ma,G.mi
    lo=np.minimum(r_,l_)-[mx,ma]; hi=np.maximum(r_,l_)+[mx,mi]
    if app=='r': lo,hi=l_-[mx,ma],l_+[mx,mi]
    if app=='l': lo,hi=r_-[mx,ma],r_+[mx,mi]
    p=lim(p,lo,hi); a=np.zeros(3); a[:2]=om*om*(co[:2]-p); a[2]=G.kz*(Cm[i,2]-co[2])+2*np.sqrt(G.kz)*(Vc[i,2]-ve[2]); F=massa*(a+[0,0,g]); d_=l_-r_; f=float(np.clip((p-r_)@d_/(d_@d_),0,1)); f=1. if app=='r' else 0. if app=='l' else f
    # centro di pressione di ogni piede: sulla verticale di p, ma dentro il piede
    cr_,cl_=(lim(p,k-[mx,ma],k+[mx,mi]) for k in (r_,l_)); cop4=np.r_[cr_,cl_]
    mom=-G.kl*M.mom if hasattr(M,'mom') else np.zeros(3)
    v=M.passo(Q[i],QD[i],QA[i],forza=F,wf=(G.wf,)*3,carico=(F[2]*(1-f),F[2]*f),wc=G.wc,pressione=cop4,wp=G.wp,peso=peso); er=1000*(M.com[:2]-Cm[i][:2]); E.append(np.abs(er).max())
    if G.vedi and i%int(G.vedi)==0: c.fk(M.q); fo=M.forze(); print('%.2f %s com err %s xi-xr %s p %s cop %s carico %s/%s piedi %s %s'%(i*dt,app,er.round(),(1000*(xi-xr)).round(),(1000*p).round(),(1000*fo[8:10]).round(),M.car.round(),np.round([F[2]*(1-f),F[2]*f]),(1000*(c.d.xpos[c.B('calcn_r')]-Pr[i])).round(),(1000*(c.d.xpos[c.B('calcn_l')]-Pl[i])).round()))
    if not v: cad=i*dt; break
en=M.energia(); per=G.ts+G.tp+G.ta; print(sys.argv[1:],'CADE %.2f = passo %.1f'%(cad,(cad-G.avvio)/per) if cad else 'IN PIEDI','di %.1f s'%((N-1)*dt),'avanti %.2f m'%(c.com0[1]-M.com[1]),'errore com max %.0f mm'%max(E),'rms %.2f'%M.esito()[2],'W %.0f'%en[1],'iter %.1f'%M.esito()[4],'resti ik %.1f mm'%(1000*res),'ik %.0f s'%tik)
