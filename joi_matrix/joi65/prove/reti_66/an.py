import sys; A=sys.argv[1:]; sys.argv=[sys.argv[0]]
from sim import *
for f in A:
    d=int(f.split('_d')[1].split('_')[0].split('.')[0]); S=np.fromfile(f+'.f32',np.float32).reshape(T,d); print(f,*analizza(S,range(7)),flush=True)
