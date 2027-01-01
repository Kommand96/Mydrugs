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

def una(n,p,yy=0,nn=2,seme=0,dire=False):
    D,xr,xl,ym,cx,cy,wl=p; globals()['XR']=xr; globals()['XL']=xl; b=io.StringIO()
    with contextlib.redirect_stdout(b):
        x0=P0(z=.45,pelvi_x=10,flex_extension=-38,**gamb,**arm,**({'hip_flexion_r':35,'hip_adduction_r':-15,'knee_angle_r':115,'ankle_angle_r':15,'mtp_angle_r':20} if n=='peso' else {'hip_flexion_r':90 if yy<-.2 else 60 if yy<.1 else 20,'hip_adduction_r':-30,'knee_angle_r':110,'ankle_angle_r':20}))
        com_=lambda: [20*(com()[0]-kl()[0]-cx),16*(com()[1]-kl()[1]-cy)]; sp=lambda v:[wl*v[IX['lat_bending']],wl*v[IX['axial_rotation']]]
        if n=='peso': ob=lambda v: pun(v)+[20*mi(TR),20*mi(DITA),1*(an(v,'ankle_angle_r')-.4),1*(an(v,'mtp_angle_r')-.4),8*(P('tibia_r')[0]-kl()[0]+D),8*(P('tibia_r')[1]-kl()[1])]+mani_(v,ym,.22)+com_()+[.7*v[3],.7*v[2]]+sp(v)
        else: ob=lambda v: pun(v)+[25*neg(mi(CALC)-.0),20*mi(DITA),25*neg(mi(TR)-.015),8*(cr()[1]-kl()[1]-yy),4*over(kl()[0]-cr()[0],.50),12*over(cr()[0]-kl()[0]+xr+.09,0),30*neg(mi(ALT2)-.015)]+mani_(v,ym,.22)+com_()+[3*v[3],6*over(abs(v[2]),.25)]+sp(v)
        ref=x0.copy(); W_=WW0.copy(); W_[IX['knee_angle_l']]=.3; W_[IX['hip_flexion_l']]=.15; globals()['WW']=W_; v=ris(n,ob,x0,nn=nn,seme=seme,ref=ref); faia(v); a,res,lib,fz=statica(TUTTI)
        if dire: racconta(n,TUTTI)
    nm=lambda i: nome(mj.mjtObj.mjOBJ_JOINT,m.dof_jntid[lib[i]]) or ''
    k=sum(abs(r) for i,r in enumerate(res) if not nm(i).startswith('Abs') and abs(r)>4); cin_=sum(t*t for t in np.concatenate([np.atleast_1d(t) for t in ob(v)]))
    return float(np.sum(a**2)+k*.7+300*max(cin_-.03,0)), float(np.sum(a**2)), k, cin_, v, b.getvalue()
WW0=WW.copy()

GX=.02
def una2(a):
    n,yy,cx,cy,seme,wl_,ym=a; D,xr,xl,wl=.35,.23,.14,wl_; globals()['XR']=xr; globals()['XL']=xl; b=io.StringIO()
    with contextlib.redirect_stdout(b):
        giu=n in('chino','mpeso'); x0=P0(z=.45,pelvi_x=10,flex_extension=-38,**gamb,**arm,**({'hip_flexion_r':35,'hip_adduction_r':-15,'knee_angle_r':115,'ankle_angle_r':15,'mtp_angle_r':20} if giu else {'hip_flexion_r':90 if yy<-.1 else 65 if yy<.1 else 40 if yy<.2 else 25,'hip_adduction_r':-30,'hip_rotation_r':(0,-15,15)[seme%3],'knee_angle_r':112,'ankle_angle_r':15,'mtp_angle_r':20}))
        com_=lambda: [20*(com()[0]-kl()[0]-cx),16*(com()[1]-kl()[1]-cy)]; sp=lambda v:[wl*v[IX['lat_bending']],wl*v[IX['axial_rotation']]]
        if giu: ob=lambda v: pun(v)+[20*mi(TR),20*mi(DITA),1*(an(v,'ankle_angle_r')-.4),1*(an(v,'mtp_angle_r')-.4),8*(P('tibia_r')[0]-kl()[0]+D),8*(P('tibia_r')[1]-kl()[1])]+mani_(v,ym,.22)+com_()+[2*v[3],2*v[2]]+sp(v)
        elif n=='mpianta': ob=lambda v: pun(v)+[20*mi(CALC),20*mi(DITA),4*an(v,'mtp_angle_r'),8*(cr()[1]-kl()[1]-yy),6*(cr()[0]-kl()[0]+.36),5*(P('tibia_r')[0]-cr()[0]-GX),6*over(an(v,'hip_flexion_r'),2.0)]+mani_(v,ym,.22)+com_()+[3*v[3],3*over(abs(v[2]),.1)]+sp(v)
        else: ob=lambda v: pun(v)+[25*neg(mi(CALC)-.0),20*mi(DITA),25*neg(mi(TR)-.03),8*(cr()[1]-kl()[1]-yy),6*(cr()[0]-kl()[0]+.36),5*(P('tibia_r')[0]-cr()[0]-GX),30*neg(mi(ALT2)-.0)]+mani_(v,ym,.22)+com_()+[3*v[3],6*over(abs(v[2]),.20)]+sp(v)
        ref=x0.copy(); W_=WW0.copy(); W_[IX['knee_angle_l']]=.3; W_[IX['hip_flexion_l']]=.15; globals()['WW']=W_; v=ris(n,ob,x0,nn=5,seme=seme,ref=ref); faia(v); aa,res=racconta(n,TUTTI)
    return n,v,b.getvalue(),float(np.sum(aa**2))
if __name__=='__main__':
    L=[('mpeso',0,cx,cy,0,.5,ym) for ym in (-.40,-.46) for cx,cy in ((-.07,-.10),(-.05,-.08))]+[(f'mpassa{i+1}',y,cx,cy,1,.6,ym) for i,y in enumerate((.25,.11,-.04)) for ym in (-.40,-.46) for cx,cy in ((-.07,-.10),(-.05,-.08))]
    with Pool(4) as po: R=po.map(una2,L,chunksize=1)
    for a,(n,v,t,e) in zip(L,R): print(a,round(e,1),t[t.index('sforzo')-10:][:420].replace(chr(10),' '),flush=True)
    np.savez('/home/user/v698/alz/passetti4.npz',**{f'{a[0]}_{a[6]}_{a[2]}':r[1] for a,r in zip(L,R)})
