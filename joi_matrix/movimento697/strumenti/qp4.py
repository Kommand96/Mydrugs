import numpy as np,sys,glob,time
from qp import leggi,costo
try: import numba; NB=True
except Exception: NB=False
import ctypes,subprocess,os
SRC=r'''
#include <math.h>
#include <string.h>
#include <stdlib.h>
// G per colonne: GT[j*K+i]
static double lim(double x,double a,double b){return x<a?a:x>b?b:x;}
int cd(int nx,int K,int k,const double*GT,const double*W,const double*lo,const double*hi,const double*R,double*x,double*e,int giri){
  int camb=0;
  for(int g=0;g<giri;g++) for(int j=0;j<nx;j++){ const double*q=GT+(size_t)j*K; double gr=2*W[j]*x[j],h=2*W[j];
    for(int i=0;i<k;i++){gr+=R[i]*q[i]*e[i];h+=R[i]*q[i]*q[i];} for(int i=k;i<K;i++) if(e[i]<0){gr+=R[i]*q[i]*e[i];h+=R[i]*q[i]*q[i];} else h+=0;
    double v=lim(x[j]-gr/h,lo[j],hi[j]),d=v-x[j]; if(d==0) continue;
    // il costo può avere curvatura maggiore se si attivano altri contatti: controllo
    double dc=0; int ok=0; for(int t=0;t<12&&!ok;t++){ dc=2*W[j]*(x[j]*d+.5*d*d); for(int i=0;i<k;i++) dc+=R[i]*q[i]*d*(e[i]+.5*q[i]*d); for(int i=k;i<K;i++){double a=e[i]<0?e[i]:0,b=e[i]+q[i]*d;b=b<0?b:0;dc+=.5*R[i]*(b*b-a*a);} if(dc<=0) ok=1; else d*=.3; }
    if(!ok) continue; x[j]+=d; camb++; for(int i=0;i<K;i++) e[i]+=q[i]*d; }
  return camb; }
'''
os.makedirs('/dev/shm/tmp/cd',exist_ok=True); open('/dev/shm/tmp/cd/cd.c','w').write(SRC); subprocess.check_call('gcc -O3 -march=native -ffast-math -shared -fPIC -o /dev/shm/tmp/cd/cd.so /dev/shm/tmp/cd/cd.c',shell=True); LB=ctypes.CDLL('/dev/shm/tmp/cd/cd.so'); P=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def cd(Q,x,e,n): GT=np.ascontiguousarray(Q['G'].T); R=np.r_[np.full(Q['k'],2*Q['w']),np.full(Q['nc'],2*Q['ws'])]; return LB.cd(Q['nx'],Q['k']+Q['nc'],Q['k'],P(GT),P(Q['W']),P(Q['lo']),P(Q['hi']),P(R),P(x),P(e),n)
def misto(Q,x,n=30,sw=2,ottimo=None,vedi=False,tol=1e-3):
    G,W,lo,hi,k=Q['G'],Q['W'],Q['lo'],Q['hi'],Q['k']; R=np.r_[np.full(k,2*Q['w']),np.full(Q['nc'],2*Q['ws'])]; t=np.r_[Q['y'],-Q['f']]; x=np.clip(x,lo,hi); st=[]
    for it in range(n):
        e=G@x-t; cd(Q,x,e,sw); att=np.ones(len(e),bool); att[k:]=e[k:]<0; g=2*W*x+G.T@(R*e*att); J=costo(Q,x); st.append(J)
        if ottimo is not None and J<ottimo*(1+tol)+1e-3: break
        F=~(((x<=lo)&(g>0))|((x>=hi)&(g<0)))
        for sub in range(3):
            B=G[att][:,F]; D=1/(2*W[F]); H=np.diag(1/R[att])+(B*D)@B.T; u=np.linalg.solve(H,B@(D*g[F])); d=np.zeros(len(x)); d[F]=-D*g[F]+D*(B.T@u)
            # passo fino al primo limite; le variabili che lo toccano si fermano e si ripete nel sottospazio che resta
            f=lambda a:costo(Q,np.clip(x+a*d,lo,hi)); J0=costo(Q,x); a=1.; J1=f(a)
            while J1>J0 and a>1e-4: a*=.5; J1=f(a)
            if a<=1e-4: break
            x=np.clip(x+a*d,lo,hi); e=G@x-t; att[k:]=e[k:]<0; g=2*W*x+G.T@(R*e*att); F=~(((x<=lo)&(g>0))|((x>=hi)&(g<0)))
            if vedi: print(it,sub,'J %.6g a %.3g liberi %d'%(J1,a,F.sum()))
            break
    return x,st
if __name__=='__main__':
    from qp3 import duale2
    for f in sorted(glob.glob('/dev/shm/tmp/qp_*.bin'))[::3]:
        Q=leggi(f); best=min(misto(Q,Q['xp'],150,2)[1]); r=[]
        for sw in (1,2,4,8): x,st=misto(Q,Q['xp'],60,sw,best); r.append((len(st),round(st[min(3,len(st)-1)]/best,2),round(st[min(8,len(st)-1)]/best,3)))
        print(f[-8:],'J* %.5g'%best,'(giri, J/J* dopo 4, dopo 9) per 1,2,4,8 passate:',r)
