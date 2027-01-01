import sys; sys.path.insert(0,'/dev/shm/py')
import mujoco as mj, numpy as np
from scipy.optimize import least_squares
m=mj.MjModel.from_binary_path('/dev/shm/corpo_dati/joi_cmc.mjb'); d=mj.MjData(m); mj.mj_resetDataKeyframe(m,d,0); mj.mj_forward(m,d); q0=d.qpos.copy()
J=lambda n: mj.mj_name2id(m,mj.mjtObj.mjOBJ_JOINT,n); B=lambda n: mj.mj_name2id(m,mj.mjtObj.mjOBJ_BODY,n); G=lambda n: mj.mj_name2id(m,mj.mjtObj.mjOBJ_GEOM,n)
A=lambda n: m.jnt_qposadr[J(n)]
DIP=[]
for e in range(m.neq):
    if m.eq_type[e]==2 and m.eq_obj2id[e]>=0: DIP.append((m.jnt_qposadr[m.eq_obj1id[e]],m.jnt_qposadr[m.eq_obj2id[e]],m.eq_data[e][:5].copy()))
def dip(q):
    for _ in range(3):
        for a,b,c in DIP: x=q[b]; q[a]=c[0]+x*(c[1]+x*(c[2]+x*(c[3]+x*c[4])))
COL=[g for g in range(m.ngeom) if m.geom_contype[g] and m.geom_bodyid[g]>0]
def basso(g):
    # quota minima del solido
    z=d.geom_xpos[g][2]; R=d.geom_xmat[g].reshape(3,3)[2]; s=m.geom_size[g]
    return z-s[0]-abs(R[2])*s[1] if m.geom_type[g]==3 else z-np.sqrt((R[0]*s[0])**2+(R[1]*s[1])**2+(R[2]*s[2])**2)
def metti(q): d.qpos[:]=q; mj.mj_kinematics(m,d); mj.mj_comPos(m,d)
def nome(t,i): return mj.mj_id2name(m,t,i)
def geomi(b): return [g for g in COL if nome(mj.mjtObj.mjOBJ_BODY,m.geom_bodyid[g])==b]
if __name__=='__main__':
    metti(q0); print('pelvi',d.xpos[B('pelvis')],'com',d.subtree_com[0]); print([ (nome(mj.mjtObj.mjOBJ_JOINT,j),np.round(np.degrees(m.jnt_range[j]))) for j in range(m.njnt) if 'clav' in nome(mj.mjtObj.mjOBJ_JOINT,j) or 'should' in nome(mj.mjtObj.mjOBJ_JOINT,j) or 'bend' in nome(mj.mjtObj.mjOBJ_JOINT,j)][:12]); print(len(DIP)); print('ordine base',q0[:7]); print('vincoli', m.opt.timestep, m.opt.cone)
    for b in ['femur_r','tibia_r','talus_r','calcn_r','toes_r','humerus_r','ulna_r','radius_r','thirdmc_r','torso']: print(b,np.round(d.xpos[B(b)],3))
