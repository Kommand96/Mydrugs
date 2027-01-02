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
def mani_(v,y,x):
    return [20*mi(MAN['r']),20*mi(MAN['l']),8*(H('r')[1]-kl()[1]-y),8*(H('l')[1]-kl()[1]-y),6*(H('r')[0]-com()[0]+x),6*(H('l')[0]-com()[0]-x),2*over(an(v,'elbow_flexion_r'),.5),2*over(an(v,'elbow_flexion_l'),.5)]
pun=lambda v: [20*mi(TL),20*mi(DL),1*(an(v,'ankle_angle_l')-.4),1*(an(v,'mtp_angle_l')-.4)]
gamb=dict(hip_flexion_l=35,hip_adduction_l=-15,knee_angle_l=115,ankle_angle_l=15,mtp_angle_l=20)
arm=dict(elv_angle_r=85,elv_angle_l=85,shoulder_elv_r=75,shoulder_elv_l=75,elbow_flexion_r=12,elbow_flexion_l=12)
def lav(a):
    n,yy,cl,ym,cy,cx,roll,seme=a; b=io.StringIO()
    with contextlib.redirect_stdout(b):
        x0=P0(z=.45,pelvi_x=10,flex_extension=-42,**gamb,**arm,**({'hip_flexion_r':35,'hip_adduction_r':-15,'knee_angle_r':115,'ankle_angle_r':15,'mtp_angle_r':20} if n in('chino','mpeso') else {'hip_flexion_r':90 if yy<-.2 else 60 if yy<.1 else 20,'hip_adduction_r':-30,'hip_rotation_r':20*(1 if seme else -1),'knee_angle_r':110,'ankle_angle_r':25}))
        com_=lambda: [20*(com()[0]-kl()[0]-cx),16*(com()[1]-kl()[1]-cy)]
        if n in('chino','mpeso'): ob=lambda v: pun(v)+[10*(P('toes_l')[0]-kl()[0]),10*(P('toes_r')[0]-P('tibia_r')[0]),20*mi(TR),20*mi(DITA),1*(an(v,'ankle_angle_r')-.4),1*(an(v,'mtp_angle_r')-.4),6*(P('tibia_r')[0]-kl()[0]+.28),8*(P('tibia_r')[1]-kl()[1])]+mani_(v,ym,.22)+com_()+[5*v[3],5*v[2]]
        elif n=='mpianta' : ob=lambda v: pun(v)+[20*mi(CALC),20*mi(DITA),4*an(v,'mtp_angle_r'),8*(cr()[1]-kl()[1]-yy),6*(cr()[0]-kl()[0]+.20),6*over(kl()[1]*0+an(v,'hip_flexion_r'),2.0)]+mani_(v,ym,.22)+com_()+[3*v[3],3*over(abs(v[2]),.1)]
        else: ob=lambda v: pun(v)+[25*neg(mi(PIE)-cl),25*neg(mi(TR)-cl),8*(cr()[1]-kl()[1]-yy),4*over(kl()[0]-cr()[0],.50),12*over(cr()[0]-kl()[0]+.20,0),30*neg(mi(ALT2)-.015)]+mani_(v,ym,.22)+com_()+[3*v[3],10*over(abs(v[2]),roll),5*over(abs(v[IX['lat_bending']]),.25)]
        
        for s_ in '_r','_l': x0[IX['hip_rotation'+s_]]=.15
        ref=x0.copy(); W_=WW.copy(); W_[IX['knee_angle_l']]=.3; W_[IX['hip_flexion_l']]=.15; globals()['WW']=W_; v=ris(n,ob,x0,nn=6,seme=seme,ref=ref); racconta(n,TUTTI)
    return n,v,b.getvalue()
if __name__=='__main__':
    import pickle
    L=[('chino',0,0,ym,cy,-.14,0,0) for ym in (-.24,-.18,-.12) for cy in (-.05,-.025,0.,.025)]
    with Pool(4) as p: R=p.map(lav,L,chunksize=1)
    pickle.dump([(a,r[1],r[2]) for a,r in zip(L,R)],open('chino3.pkl','wb'))
    for a,(n,v,t) in zip(L,R): l=' '.join(t.split()); print(a[3:5],l[7:60],l.split('|')[1][:30],l.split('|')[3][:22],'|',l[l.index('sforzo'):][:60])
