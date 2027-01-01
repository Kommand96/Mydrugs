import sys; sys.path.insert(0,'/dev/shm/py')
import mujoco as mj, numpy as np
m=mj.MjModel.from_binary_path('/dati/joi_cmc.mjb'); d=mj.MjData(m); J=lambda n: 57.3*d.qpos[m.jnt_qposadr[mj.mj_name2id(m,mj.mjtObj.mjOBJ_JOINT,n)]]; B=lambda n: d.xpos[mj.mj_name2id(m,1,n)]; ok=0; ok2=0; R=[]
for f in sys.argv[1:]:
    z=np.fromfile(f); d.qpos[:]=z[:m.nq]; mj.mj_forward(m,d); r=57.3*np.arcsin(np.clip((B('femur_r')[2]-B('femur_l')[2])/np.linalg.norm(B('femur_r')-B('femur_l')),-1,1)); s=57.3*np.arcsin(np.clip((B('humerus_r')[2]-B('humerus_l')[2])/np.linalg.norm(B('humerus_r')-B('humerus_l')),-1,1)); b=abs(r)<20 and max(J('knee_angle_r'),J('knee_angle_l'))<60; u=B('torso')-B('pelvis'); u[2]=0; u/=np.linalg.norm(u); w=np.array([-u[1],u[0],0]); D=lambda l:(abs((B('ulna_'+l)-B('torso'))@w),(B('ulna_'+l)-B('humerus_'+l))@u,J('elbow_flexion_'+l)); dr,dl=D('r'),D('l'); z_=min(dr[0],dl[0])>.25 and min(dr[2],dl[2])>100; ok2+=b and z_; ok+=b
    R.append('%s%s bac %.0f spa %.0f anche %.0f/%.0f gin %.0f/%.0f'%('OK ' if b else '-- ',f.split('lt_')[-1][:-4],r,s,J('hip_flexion_r'),J('hip_flexion_l'),J('knee_angle_r'),J('knee_angle_l'))+' | gomiti fuori %.2f %.2f su %.2f %.2f piega %.0f %.0f'%(dr[0],dl[0],dr[1],dl[1],dr[2],dl[2]))
print(ok,'braccia pronte',ok2,'/',len(R)); 
if len(R)<20: print('\n'.join(R))
