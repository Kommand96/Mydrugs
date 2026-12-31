# quanto costa reggere ferma una posa: attivazioni minime con le forze dei contatti nei coni d'attrito.  sforzo(v) dopo fai(v)
exec(open('/home/user/v698/alz/pose.py').read().split("if __name__=='__main__':")[0])
from scipy.optimize import lsq_linear
MUS=[i for i in range(m.nu) if m.actuator_dyntype[i]!=0 or m.actuator_gaintype[i]==mj.mjtGain.mjGAIN_MUSCLE]
ALT=[i for i in range(m.nu) if i not in set(MUS)]
def contatti(gs, sog=.012):      # punti a terra delle parti indicate: gli estremi più bassi
    P_=[]
    for g in gs:
        t=m.geom_type[g]; s=m.geom_size[g]; x=d.geom_xpos[g]; R=d.geom_xmat[g].reshape(3,3); c=[]
        if t==mj.mjtGeom.mjGEOM_CAPSULE: c=[x+R[:,2]*s[1]*k-[0,0,s[0]] for k in(-1,1)]
        elif t==mj.mjtGeom.mjGEOM_SPHERE: c=[x-[0,0,s[0]]]
        elif t==mj.mjtGeom.mjGEOM_BOX: c=[x+R@(s*np.array([a,b,e])) for a in(-1,1) for b in(-1,1) for e in(-1,1)]
        else: c=[np.array([x[0],x[1],basso(g)])]
        for p in c:
            if p[2]<sog: P_.append((int(m.geom_bodyid[g]),p))
    return P_
def statica(gs, mu=.8, sog=.012, pesi_alt=1e-3):
    d.qvel[:]=0; d.act[:]=0; mj.mj_forward(m,d)
    A=np.zeros((m.nu,m.nv)); mj.mju_sparse2dense(A,d.actuator_moment,d.moment_rownnz,d.moment_rowadr,d.moment_colind)
    f0=d.actuator_force.copy(); d.act[:]=1; mj.mj_fwdActuation(m,d); f1=d.actuator_force.copy(); d.act[:]=0
    g=d.qfrc_bias-d.qfrc_passive-A[MUS].T@f0[MUS]      # da bilanciare
    M_=A[MUS].T*(f1[MUS]-f0[MUS])
    C=contatti(gs,sog); Jt=[]
    for b,p in C:
        J=np.zeros((3,m.nv)); mj.mj_jac(m,d,J,None,p,b)
        for a,q in[(1,0),(-1,0),(0,1),(0,-1)]: Jt.append(J.T@np.array([mu*a,mu*q,1.])*100)
    # vincoli delle giunture dipendenti: proietta sulle libere
    F=np.zeros((m.nv,m.nv)); T=np.eye(m.nv); 
    for e in range(m.neq):
        if m.eq_type[e]==mj.mjtEq.mjEQ_JOINT and m.eq_obj2id[e]>=0:
            a,b=m.eq_obj1id[e],m.eq_obj2id[e]; x=d.qpos[m.jnt_qposadr[b]]; c=m.eq_data[e][:5]; k=c[1]+2*c[2]*x+3*c[3]*x*x+4*c[4]*x**3
            T[:,m.jnt_dofadr[b]]+=k*T[:,m.jnt_dofadr[a]]; 
    dip_=[m.jnt_dofadr[m.eq_obj1id[e]] for e in range(m.neq) if m.eq_type[e]==mj.mjtEq.mjEQ_JOINT and m.eq_obj2id[e]>=0]
    dita={m.jnt_dofadr[j] for j in range(m.njnt) if any((nome(mj.mjtObj.mjOBJ_JOINT,j) or '').startswith(z) for z in ['mcp','pm','md','cmc','mp_','ip'])}
    lib=[i for i in range(m.nv) if i not in set(dip_) and i not in dita]
    T=T[:,lib]; w=np.where(np.array(lib)<6,1.,1.)
    B=np.concatenate([T.T@M_, T.T@np.array(Jt).T],1) if Jt else T.T@M_
    n=len(MUS); k=B.shape[1]-n; reg=np.diag(np.r_[np.full(n,.35),np.full(k,.02)])
    r=lsq_linear(np.r_[B,reg],np.r_[T.T@g,np.zeros(n+k)],bounds=(0,np.r_[np.full(n,1.),np.full(k,50)]),method='trf',tol=1e-6,max_iter=60)
    a=r.x[:n]; res=B@r.x-T.T@g; fz={}
    for i,(b,p) in enumerate(C): fz[b]=fz.get(b,0)+100*r.x[n+4*i:n+4*i+4].sum()
    return a,res,lib,fz
def racconta(tit,gs):
    a,res,lib,fz=statica(gs); o=np.argsort(-np.abs(res))[:6]; nm=lambda i: nome(mj.mjtObj.mjOBJ_JOINT,m.dof_jntid[i])
    print(f'{tit:10s} sforzo {np.sum(a**2):5.1f}  pieni {np.sum(a>.95):3d}  manca '+' '.join(f'{nm(lib[i])}[{lib[i]}]:{res[i]:.0f}' for i in o)+' | '+' '.join(f'{nome(mj.mjtObj.mjOBJ_BODY,b)}:{f:.0f}' for b,f in fz.items() if f>5))
    return a,res
TUTTI=[g for g in COL]
if __name__=='__main__':
    import time
    L=open('/home/user/mydrugs/joi_matrix/motore_c/joi_alzata.cpp').read(); import re
    for n,becc,alt,sch,br,ga in re.findall(r'K_(\w+) = \{([-\d.]+), ([-\d.]+), ([-\d.]+), \{([^}]*)\}, \{([^}]*)\}\}',L):
        v=np.r_[np.radians(float(becc)),float(alt),np.radians(float(sch)),np.radians([float(x) for x in br.split(',')]),np.radians([float(x) for x in ga.split(',')])]; fai(v); racconta(n,TUTTI)
    b=L[L.index('K_ORSO[NO]'):]; b=b[:b.index('};')]
    for becc,alt,sch,br,ga in re.findall(r'\{([-\d.]+), ([-\d.]+), ([-\d.]+), \{([^}]*)\}, \{([^}]*)\}\}',b):
        v=np.r_[np.radians(float(becc)),float(alt),np.radians(float(sch)),np.radians([float(x) for x in br.split(',')]),np.radians([float(x) for x in ga.split(',')])]; fai(v); racconta('orso',TUTTI)
    fai(rip); t=time.time(); racconta('in piedi',TUTTI); print(time.time()-t)
