# pose con le mani a terra mentre un piede passa avanti: in ginocchio sulla sinistra, mani davanti alle ginocchia
exec(open('/home/user/v698/alz/asim.py').read().split('\nif __name__')[0])
import io,contextlib,sys
from multiprocessing import Pool
TR=geomi('tibia_r'); kl=lambda: P('tibia_l'); cr=lambda: P('calcn_r'); over=lambda x,a: max(x-a,0.)
MAN={l:[g for g in COL if nome(mj.mjtObj.mjOBJ_BODY,m.geom_bodyid[g]).endswith('_'+l) and any(k in nome(mj.mjtObj.mjOBJ_BODY,m.geom_bodyid[g]) for k in('mc_','prox','mid','dist','thumb'))] for l in 'rl'}
BRX=[g for g in COL if nome(mj.mjtObj.mjOBJ_BODY,m.geom_bodyid[g])[:5] in('humer','ulna_','radiu')]
ALT2=[g for g in COL if g not in MAN['r']+MAN['l'] and nome(mj.mjtObj.mjOBJ_BODY,m.geom_bodyid[g]) not in('tibia_l','toes_l')]
WW=WW.copy(); WW[IX['hip_rotation_r']]=.03; WW[IX['hip_adduction_r']]=.03; WW[IX['ankle_angle_r']]=.02; WW[IX['subtalar_angle_r']]=.02; WW[IX['flex_extension']]=.05
H=lambda l: P('thirdmc_'+l); hum=lambda l: P('humerus_'+l)
XR,XL=.23,.13      # mani rispetto al ginocchio che regge: la destra di XR verso il centro, la sinistra di XL in fuori
def mani_(v,y,x):
    return [20*mi(MAN['r']),20*mi(MAN['l']),8*(H('r')[1]-kl()[1]-y),8*(H('l')[1]-kl()[1]-y),8*(H('r')[0]-kl()[0]+XR),8*(H('l')[0]-kl()[0]-XL),2*over(an(v,'elbow_flexion_r'),.5),2*over(an(v,'elbow_flexion_l'),.5)]
pun=lambda v: [20*mi(TL),20*mi(DL),1*(an(v,'ankle_angle_l')-.4),1*(an(v,'mtp_angle_l')-.4)]
gamb=dict(hip_flexion_l=35,hip_adduction_l=-15,knee_angle_l=115,ankle_angle_l=15,mtp_angle_l=20)
arm=dict(elv_angle_r=85,elv_angle_l=85,shoulder_elv_r=75,shoulder_elv_l=75,elbow_flexion_r=12,elbow_flexion_l=12)
def lav(a):
    n,yy,cl,ym,cy,cx,roll,seme=a; b=io.StringIO()
    with contextlib.redirect_stdout(b):
        x0=P0(z=.45,pelvi_x=10,flex_extension=-42,**gamb,**arm,**({'hip_flexion_r':35,'hip_adduction_r':-15,'knee_angle_r':115,'ankle_angle_r':15,'mtp_angle_r':20} if n in('chino','mpeso') else {'hip_flexion_r':90 if yy<-.2 else 60 if yy<.1 else 20,'hip_adduction_r':-30,'hip_rotation_r':20*(1 if seme else -1),'knee_angle_r':110,'ankle_angle_r':25}))
        com_=lambda: [20*(com()[0]-kl()[0]-cx),16*(com()[1]-kl()[1]-cy)]
        if n in('chino','mpeso'): ob=lambda v: pun(v)+[20*mi(TR),20*mi(DITA),1*(an(v,'ankle_angle_r')-.4),1*(an(v,'mtp_angle_r')-.4),6*(P('tibia_r')[0]-kl()[0]+.35),8*(P('tibia_r')[1]-kl()[1])]+mani_(v,ym,.22)+com_()+[5*v[3],5*v[2]]
        elif n=='mpianta' : ob=lambda v: pun(v)+[20*mi(CALC),20*mi(DITA),4*an(v,'mtp_angle_r'),8*(cr()[1]-kl()[1]-yy),6*(cr()[0]-kl()[0]+.34),6*over(kl()[1]*0+an(v,'hip_flexion_r'),2.0)]+mani_(v,ym,.22)+com_()+[3*v[3],3*over(abs(v[2]),.1)]
        else: ob=lambda v: pun(v)+[25*neg(mi(PIE)-cl),25*neg(mi(TR)-cl),8*(cr()[1]-kl()[1]-yy),4*over(kl()[0]-cr()[0],.50),12*over(cr()[0]-kl()[0]+.32,0),30*neg(mi(ALT2)-.015)]+mani_(v,ym,.22)+com_()+[3*v[3],10*over(abs(v[2]),roll),5*over(abs(v[IX['lat_bending']]),.25)]
        ref=x0.copy(); W_=WW.copy(); W_[IX['knee_angle_l']]=.3; W_[IX['hip_flexion_l']]=.15; globals()['WW']=W_; v=ris(n,ob,x0,nn=6,seme=seme,ref=ref); racconta(n,TUTTI)
    return n,v,b.getvalue()
if __name__=='__main__':
    L=[('chino',0,0,-.25,-.05,-.175,0,0),('mpeso',0,0,-.25,-.08,-.045,0,0)]+[(f'mpassa{i+1}',y,.03,-.25,(-.08,-.08,-.08,-.08)[i],-.04,.28,s) for s in (0,2,3) for i,y in enumerate((.32,.14,-.01,-.13))]+[('mpianta',-.20,0,-.25,-.08,-.07,0,0),('mpianta',-.24,0,-.25,-.08,-.07,0,0)]
    with Pool(4) as p: R=p.map(lav,L,chunksize=1)
    for a,(n,v,t) in zip(L,R): print(a[1],a[-1],t[:900],flush=True)
    np.savez('/home/user/v698/alz/mani_c.npz',**{f'{a[0]}_{a[1]}_{a[-1]}':r[1] for a,r in zip(L,R)})
