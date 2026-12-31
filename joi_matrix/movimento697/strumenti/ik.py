# Joi 6.9.7 — cinematica inversa del corpo intero, con jacobiani esatti. Strumento per addestrare il PMC.
import sys; sys.path.insert(0,'/dev/shm/py')
import numpy as np, mujoco as mj
class Corpo:
    def __init__(s, f='/dev/shm/corpo_dati/joi_cmc.mjb'):
        s.m=m=mj.MjModel.from_binary_path(f); s.d=mj.MjData(m); s.q0=m.key_qpos[0].copy()
        J=lambda n:m.joint(n).id
        lati=lambda L:[x+'_'+l for l in 'rl' for x in L]
        s.nomi=['flex_extension','lat_bending','axial_rotation']+lati(['elv_angle','shoulder_elv','shoulder_rot','elbow_flexion','pro_sup','deviation','flexion'])+lati(['hip_flexion','hip_adduction','hip_rotation','knee_angle','ankle_angle','subtalar_angle','mtp_angle'])
        s.dof=np.array([m.jnt_dofadr[J(n)] for n in s.nomi]); s.adr=np.array([m.jnt_qposadr[J(n)] for n in s.nomi]); s.lim=np.array([m.jnt_range[J(n)] for n in s.nomi])
        s.dip=[(m.jnt_qposadr[m.eq_obj1id[e]],m.jnt_dofadr[m.eq_obj1id[e]],m.jnt_qposadr[m.eq_obj2id[e]],m.jnt_dofadr[m.eq_obj2id[e]],m.eq_data[e,:5].copy()) for e in range(m.neq) if m.eq_type[e]==mj.mjtEq.mjEQ_JOINT and m.eq_obj2id[e]>=0]
        s.n=6+len(s.nomi); s.B=lambda n:m.body(n).id
        q=s.dipendenti(s.q0.copy()); s.fk(q); s.q0=q
        s.piede={b:(s.d.xpos[s.B(b)].copy(),s.d.xmat[s.B(b)].reshape(3,3).copy()) for b in ('calcn_r','calcn_l','toes_r','toes_l')}
        s.com0=s.d.subtree_com[0].copy(); s.pelvi0=s.d.xpos[s.B('pelvis')].copy(); s.torso0=s.d.xmat[s.B('torso')].reshape(3,3).copy(); s.pelviR0=s.d.xmat[s.B('pelvis')].reshape(3,3).copy()
    def dipendenti(s,q):
        for _ in range(3):
            for a,_,b,_,c in s.dip: x=q[b]; q[a]=c[0]+x*(c[1]+x*(c[2]+x*(c[3]+x*c[4])))
        return q
    def riduci(s,q):                                   # dq = R dv, dv: 6 base + articolazioni libere
        R=np.zeros((s.m.nv,s.n)); R[:6,:6]=np.eye(6); R[s.dof,6+np.arange(len(s.dof))]=1
        for _ in range(3):
            for a,da,b,db,c in s.dip: x=q[b]; R[da]=(c[1]+x*(2*c[2]+x*(3*c[3]+x*4*c[4])))*R[db]
        return R
    def fk(s,q): s.d.qpos[:]=q; mj.mj_kinematics(s.m,s.d); mj.mj_comPos(s.m,s.d)
    def muovi(s,q,dv):
        q=q.copy(); v=np.zeros(s.m.nv); v[:6]=dv[:6]; v[s.dof]=dv[6:]; mj.mj_integratePos(s.m,q,v,1.0); q[s.adr]=np.clip(q[s.adr],s.lim[:,0]+.01,s.lim[:,1]-.01); return s.dipendenti(q)
    def jac(s,b,p=None):
        P=np.zeros((3,s.m.nv)); W=np.zeros((3,s.m.nv)); mj.mj_jac(s.m,s.d,P,W,s.d.xpos[b] if p is None else p,b); return P,W
    @staticmethod
    def rot(R,Rt):                                     # vettore di rotazione che porta R su Rt (mondo)
        E=Rt@R.T; w=np.array([E[2,1]-E[1,2],E[0,2]-E[2,0],E[1,0]-E[0,1]])/2; c=(np.trace(E)-1)/2; n=np.linalg.norm(w); return w*(np.arctan2(n,c)/n if n>1e-9 else 1)
    def risolvi(s,q,compiti,nom=None,peso_nom=None,giri=15,tol=1e-6):
        """compiti: (tipo, corpo, bersaglio, peso[, punto locale]) con tipo pos, rot, com, h, pelvi_rot; nom: posa comoda (articolazioni), peso_nom"""
        nom=s.q0[s.adr] if nom is None else nom; w=np.full(len(s.nomi),.02) if peso_nom is None else peso_nom
        for g in range(giri):
            s.fk(q); R=s.riduci(q); A=[];b=[]
            for c in compiti:
                t,B,y,p=c[:4]
                if t=='com': P=np.zeros((3,s.m.nv)); mj.mj_jacSubtreeCom(s.m,s.d,P,0); k=len(y); A.append(p*P[:k]@R); b.append(p*(y-s.d.subtree_com[0][:k])); continue
                i=s.B(B); x=s.d.xpos[i]+s.d.xmat[i].reshape(3,3)@c[4] if len(c)>4 else None; P,W=s.jac(i,x)
                if t=='pos': A.append(p*P@R); b.append(p*(y-(s.d.xpos[i] if x is None else x)))
                elif t=='h': A.append(p*P[2:3]@R); b.append(p*np.array([y-s.d.xpos[i][2]]))
                elif t=='rot': k=s.rot(s.d.xmat[i].reshape(3,3),y); A.append((p@W if np.ndim(p) else p*W)@R); b.append(p@k if np.ndim(p) else p*k)
            A=np.vstack(A); b=np.concatenate(b); Dn=np.zeros(s.n); Dn[6:]=w; H=A.T@A+np.diag(Dn**2+1e-8); gr=A.T@b; gr[6:]+=w**2*(nom-q[s.adr]); dv=np.linalg.solve(H,gr); k=np.abs(dv[6:]).max(); 
            if k>.5: dv*=.5/k
            q=s.muovi(q,dv)
            if np.abs(dv).max()<tol: break
        s.fk(q); return q
if __name__=='__main__':
    c=Corpo(); m=c.m; import time
    print(dict(zip(c.nomi,np.round(np.degrees(c.q0[c.adr]),1)))); print(dict(zip(c.nomi,[tuple(np.round(np.degrees(l))) for l in c.lim])))
    print('com',c.com0,'pelvi',c.pelvi0,'torso',c.d.xpos[c.B('torso')],'head',c.d.xpos[c.B('head')],'mano',c.d.xpos[c.B('thirdmc_r')],'calcn',c.piede['calcn_r'][0],c.piede['calcn_l'][0],c.piede['toes_r'][0]); print('assi testa',c.d.xmat[c.B('head')].reshape(3,3).round(2).tolist(), 'torso',c.d.xmat[c.B('torso')].reshape(3,3).round(2).tolist())
    P=c.piede; base=[('pos',b,P[b][0],100) for b in ('calcn_r','calcn_l')]+[('rot',b,P[b][1],30) for b in ('calcn_r','calcn_l')]+[('com',0,c.com0[:2],100)]
    t=time.time(); q=c.risolvi(c.q0.copy(),base+[('h','pelvis',c.pelvi0[2]-.2,50)]); print('accovacciata 20 cm',time.time()-t,dict(zip(c.nomi,np.round(np.degrees(q[c.adr]),1))),np.abs(c.d.xpos[c.B('calcn_r')]-P['calcn_r'][0]).max(),c.d.subtree_com[0]-c.com0)
