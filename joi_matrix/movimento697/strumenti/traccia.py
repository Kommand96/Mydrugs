import sys; from ik import *
c=Corpo(); m=c.m
def leggi(f):
    a=np.fromfile(f,'<f8'); n=int(a[0]); return a[1],a[2:2+n*m.nq].reshape(n,m.nq)
dt,Q=leggi(sys.argv[1]); X=np.fromfile(sys.argv[2],'<f8').reshape(-1,m.nq); da,a,p=[int(x) for x in sys.argv[3:6]]
S=[c.nomi.index(x) for x in ('hip_adduction_r','hip_adduction_l','hip_flexion_r','knee_angle_r','ankle_angle_r','subtalar_angle_r','ankle_angle_l','subtalar_angle_l','lat_bending')]
print('   t  | com err x y z (mm) | tallone dx: x y z | sx: x y z (mm) | rot pelvi err (gradi) | err adR adL hfR knR anR suR anL suL lat')
for i in range(da,min(a,len(X)),p):
    k=min(len(Q)-1,int(round((i+1)*.01/dt))); r=[]
    for q in (Q[k],X[i]): c.fk(q); r.append((c.d.subtree_com[0].copy(),c.d.xpos[c.B('calcn_r')].copy(),c.d.xpos[c.B('calcn_l')].copy(),c.d.xmat[c.B('pelvis')].reshape(3,3).copy(),q[c.adr].copy()))
    f=lambda v:' '.join('%5.0f'%(1000*x) for x in v); print('%5.2f |'%((i+1)*.01),f(r[1][0]-r[0][0]),'|',f(r[1][1]-r[0][1]),'|',f(r[1][2]-r[0][2]),'|',' '.join('%5.1f'%x for x in np.degrees(c.rot(r[0][3],r[1][3]))),'|',' '.join('%5.1f'%x for x in np.degrees(r[1][4]-r[0][4])[S]))
