import sys; arg=sys.argv[1]; sys.argv=[sys.argv[0]]
from sim import *
def catena(d,B,a,g=1.0,seme=1,gate=.59):
    # catena di popolazioni (Ganguli, Huh, Sompolinsky 2008): la frase entra nella prima e passa alla successiva a ogni passo
    rng=np.random.default_rng(seme); n=d//B; Win=rng.standard_normal((n,M)); HU=XU@Win.T*a*gate; HR=XR@Win.T*a*gate; s=np.zeros((B,n)); S=np.zeros((T,B*n),np.float32)
    P=[rng.permutation(n) for _ in range(B)]
    def passo(s,h):
        z=np.empty_like(s); z[0]=np.tanh(h)
        for i in range(1,B): z[i]=np.tanh(g*s[i-1][P[i]])
        return z
    for t in range(T): s=passo(s,HU[t]); S[t]=s.ravel(); s=passo(s,HR[t])
    return S
def misto(d,q,rho,a,seme=1,gate=.59):
    # quota q dei neuroni: ricorrenza lunga (rho); il resto: come oggi, legge solo la frase di adesso
    n=int(d*q); A=corri(n,rho,a,seme); B=corri(d-n,.03,1/3**.5,seme+7,ric='pagina') if d>n else np.zeros((T,0)); return np.hstack([A,B])
J={'a':[('ciclo',4096,.85,.2),('ciclo',4096,.95,.2)],'b':[('ciclo',4096,.9,.2),('misto',2048,.75,.95,.2),('misto',2048,.75,.9,.2),('misto',1024,.5,.9,.2),('ciclo',1024,.85,.2),('ciclo',1024,.9,.2)],
 'c':[('catena',2048,8,.6),('catena',2048,16,.6),('catena',4096,8,.6),('catena',4096,16,.6),('strati',2048,.97,.2),('strati',4096,.97,.2)],'d':[('ciclo',8192,.9,.2)]}[arg]
for j in J:
    t=time.time()
    S=corri(j[1],j[2],j[3],ric=j[0]) if j[0] in('ciclo','strati') else catena(*j[1:]) if j[0]=='catena' else misto(*j[1:])
    print(j,*analizza(S,range(8)),'%.0fs'%(time.time()-t),flush=True)
