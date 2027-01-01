import sys; sys.path.insert(0,'/dev/shm/py')
import mujoco as mj, numpy as np
m=mj.MjModel.from_binary_path('/dati/joi_cmc.mjb'); d=mj.MjData(m); N=lambda b: mj.mj_id2name(m,1,b)
for f in sys.argv[1:]:
    z=np.fromfile(f); d.qpos[:]=z[:m.nq]; d.qvel[:]=0; d.act[:]=z[m.nq+m.nv:m.nq+m.nv+m.na]; mj.mj_forward(m,d); R=[]
    for i in range(d.ncon):
        c=d.contact[i]; a,b=m.geom_bodyid[c.geom1],m.geom_bodyid[c.geom2]; w=np.zeros(6); mj.mj_contactForce(m,d,i,w); R.append((w[0],N(a),N(b)))
    R.sort(reverse=True); print(f.split('/')[-1],' '.join('%s-%s:%.0f'%(a,b,x) for x,a,b in R if x>5 and a!='world')[:200],'|| terra',' '.join('%s:%.0f'%(b,x) for x,a,b in R if x>5 and a=='world')[:160])
    B=lambda n: d.xpos[mj.mj_name2id(m,1,n)]; h=z[-1]; u=lambda p: (round(float((p-B('pelvis'))[:2]@[np.cos(h),np.sin(h)]),2),round(float((p-B('pelvis'))[:2]@[np.sin(h),-np.cos(h)]),2),round(float(p[2]),2))
    print('   femD',u(B('femur_r')),'ginD',u(B('tibia_r')),'talD',u(B('calcn_r')),'| femS',u(B('femur_l')),'ginS',u(B('tibia_l')),'talS',u(B('calcn_l')))
