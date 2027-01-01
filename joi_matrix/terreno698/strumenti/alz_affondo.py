# dalla mezza ginocchia larga all'affondo alto, con due piedi a terra fino in cima
exec(open('/home/user/v698/alz/asim.py').read().split('\nif __name__')[0])
import io,contextlib
from multiprocessing import Pool
S0=dict(np.load('/home/user/v698/alz/seq8.npz')); TR=geomi('tibia_r'); CL=geomi('calcn_l'); kl=lambda: P('tibia_l'); cr=lambda: P('calcn_r'); tl=lambda: P('toes_l')
def misto(prev,k=.6): r=k*prev+(1-k)*RIP; r[0]=prev[0]; return r
pie=lambda v: [20*mi(CALC),20*mi(DITA),4*an(v,'mtp_angle_r'),2*an(v,'subtalar_angle_r')]
faia(S0['mpianta']); DT=(tl()-kl()).copy(); CX=-.34; CY=-.20; DD=DT-np.array([CX,CY,0]); DD[2]=0
def una(a):
    f,lean=a; b=io.StringIO(); out=[]
    with contextlib.redirect_stdout(b):
        # baricentro rispetto al tallone davanti: f = quanto sta verso il piede davanti (0 in mezzo, 1 sopra il piede)
        C=lambda g: ((1-g)*.5*DD[0]+g*.02,(1-g)*.5*(DD[1]+.0)+g*-.05)
        k=C(f[0]); mz=ris('amezza',lambda v: sin_(v)+[20*mi(CALC),20*mi(DITA),4*an(v,'mtp_angle_r'),2*an(v,'subtalar_angle_r'),8*(cr()[1]-kl()[1]-CY),8*(cr()[0]-kl()[0]-CX),8*(tl()[0]-kl()[0]-DT[0]),8*(com()[1]-cr()[1]-k[1]),8*(com()[0]-cr()[0]-k[0]),2*v[3],2*(v[1]-lean)],misto(S0['mpianta'],.7),nn=3,ref=misto(S0['mpianta'],.5)); aa,_=racconta('amezza',TUTTI); out.append(('amezza',mz,float(np.sum(aa**2)))); pr=mz
        for i,(z,g) in enumerate(zip((.60,.67,.74,.80),f[1:])):
            k=C(g); pr=ris(f'af{i}',lambda v: pie(v)+[20*mi(DL),8*(tl()[1]-cr()[1]-DD[1]),8*(tl()[0]-cr()[0]-DD[0]),8*(com()[1]-cr()[1]-k[1]),8*(com()[0]-cr()[0]-k[0]),10*(com()[2]-z),2*v[3],2*(v[1]-lean*(1-i/4)),2*(an(v,'mtp_angle_l')-.5),25*neg(mi(TL)-.02),25*neg(mi(CL)-.0)],pr+0,nn=3,ref=misto(pr)); aa,_=racconta(f'af{i}',TUTTI); out.append((f'af{i}',pr,float(np.sum(aa**2))))
    return a,out,b.getvalue()
if __name__=='__main__':
    L=[(f,l) for f in ((.2,.3,.4,.5,.6),(.3,.5,.6,.7,.8),(.4,.6,.8,.9,.95),(.1,.15,.2,.3,.5)) for l in (.1,.3)]
    print('DD',DD.round(3))
    with Pool(4) as p: R=p.map(una,L,chunksize=1)
    for a,o,t in R: print(a,'  '.join('%s %.1f'%(n,e) for n,_,e in o)); 
    k=min(range(len(R)),key=lambda i: sum(e for _,_,e in R[i][1])); print(R[k][2]); np.savez('/home/user/v698/alz/affondo.npz',**{n:v for n,v,_ in R[k][1]}); print('scelta',R[k][0])
