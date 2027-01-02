# gira_stato.py <in> <out> <gradi> <dx> <dy>: lo stesso stato, girato e spostato
import sys; sys.path.insert(0,'/dev/shm/py')
import numpy as np, mujoco as mj
i,o,g,dx,dy=sys.argv[1:]; z=np.fromfile(i); a=np.radians(float(g)); c,s=np.cos(a),np.sin(a); R=np.array([[c,-s],[s,c]])
z[:2]=R@z[:2]+[float(dx),float(dy)]; q=np.zeros(4); mj.mju_mulQuat(q,np.array([np.cos(a/2),0,0,np.sin(a/2)]),z[3:7]); z[3:7]=q; z[129:131]=R@z[129:131]; z[-1]=(z[-1]+a+np.pi)%(2*np.pi)-np.pi; z.tofile(o)
