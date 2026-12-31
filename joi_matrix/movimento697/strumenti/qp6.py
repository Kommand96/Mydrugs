from qp5 import *; import pickle
F=sorted(glob.glob('/dev/shm/tmp/qb/qp_*.bin')); O=pickle.load(open('/dev/shm/tmp/qb/ott.pk','rb'))
def caldo(i,Q):
    z=np.zeros(Q['k']+Q['nc']); 
    if i: zp=O[i-1][1]; z[:Q['k']]=zp[:Q['k']]; z[Q['k']:]=zp[Q['k']:] if len(zp)==len(z) else 0
    return z
def una(a):
    met,i=a; Q=leggi(F[i]); J=O[i][0]; z=caldo(i,Q)
    if met=='attuale': return dualeN(Q,z,120,ottimo=J)[1]
    if met=='da zero': return dualeN(Q,0*z,120,ottimo=J)[1]
    if met.startswith('cont'):
        n=0
        for s in map(float,met.split()[1:]): z,k,_,_=dualeN(Q,z,40,1e-2,s) if s<1 else dualeN(Q,z,120,1e-4,1.,J); n+=k
        return n
with ProcessPoolExecutor(4) as e:
    for m in ('attuale','da zero','cont .1 1','cont .01 .1 1','cont .03 1'):
        r=np.array(list(e.map(una,[(m,i) for i in range(1,len(F))],chunksize=4))); print('%-16s media %.1f mediana %d p90 %d max %d'%(m,r.mean(),np.median(r),np.percentile(r,90),r.max()),r[5:45].tolist(),flush=True)
