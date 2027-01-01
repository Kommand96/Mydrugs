import sys; sys.path.insert(0,'/dev/shm/py')
import mujoco as mj, numpy as np
m=mj.MjModel.from_binary_path('/dati/joi_cmc.mjb'); d=mj.MjData(m); J=lambda n: round(57.3*d.qpos[m.jnt_qposadr[mj.mj_name2id(m,3,n)]]); B=lambda n: d.xpos[mj.mj_name2id(m,1,n)]
for f in sys.argv[1:]:
    z=np.fromfile(f); d.qpos[:]=z[:m.nq]; mj.mj_forward(m,d); u=B('torso')-B('pelvis'); u[2]=0; u/=np.linalg.norm(u); s=np.array([-u[1],u[0],0]); o=f.split('/')[-1][:-4]
    for l in 'rl':
        h=B('humerus_'+l); g=B('ulna_'+l); k=B('hand_'+l) if mj.mj_name2id(m,1,'hand_'+l)>=0 else B('radius_'+l)
        o+=' %s: flex %d add %d rot %d gom %d, gomito su %.2f fuori %.2f z %.2f, mano su %.2f fuori %.2f z %.2f |'%(l,J('arm_flex_'+l),J('arm_add_'+l),J('arm_rot_'+l),J('elbow_flexion_'+l),(g-h)@u,abs((g-B('torso'))@s),g[2],(k-h)@u,abs((k-B('torso'))@s),k[2])
    print(o)
