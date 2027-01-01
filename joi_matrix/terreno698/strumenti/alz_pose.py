import sys; sys.path.insert(0,'/home/user/v698/alz')
from corpo import *
import json
SIM=['elv_angle','shoulder_elv','shoulder_rot','elbow_flexion','pro_sup','deviation','flexion','hip_flexion','hip_adduction','hip_rotation','knee_angle','ankle_angle','subtalar_angle','mtp_angle']
Rx=lambda a: np.array([np.cos(a/2),np.sin(a/2),0,0])
DITO=[nome(mj.mjtObj.mjOBJ_JOINT,j) for j in range(m.njnt) if m.jnt_type[j]==3 and any((nome(mj.mjtObj.mjOBJ_JOINT,j) or '').startswith(p) for p in ['mcp2_f','mcp3_f','mcp4_f','mcp5_f','pm','md'])]
def fai(v):
    q=q0.copy(); a=np.zeros(4); mj.mju_mulQuat(a,Rx(v[0]),q0[3:7]); q[3:7]=a; q[2]=v[1]; q[1]=0; q[A('flex_extension')]=v[2]
    for i,n in enumerate(SIM):
        for s in '_r','_l': q[A(n+s)]=v[3+i]
    for n in DITO: q[A(n)]=np.radians(84)
    dip(q); metti(q); return q
lo=[-.5,.05,-1.34]+[m.jnt_range[J(n+'_r')][0]+.02 for n in SIM]; hi=[2.6,1.1,.7]+[m.jnt_range[J(n+'_r')][1]-.02 for n in SIM]
rip=np.array([0,.88,0]+[q0[A(n+'_r')] for n in SIM])
MANO=sum([geomi(b) for b in ['firstmc_r','secondmc_r','thirdmc_r','fourthmc_r','fifthmc_r','2proxph_r','3proxph_r','4proxph_r','5proxph_r','midph2_r','midph3_r','midph4_r','midph5_r','distph2_r','distph3_r','distph4_r','distph5_r','proximal_thumb_r','distal_thumb_r']],[])
PALMO=sum([geomi(b) for b in ['secondmc_r','thirdmc_r','fourthmc_r','fifthmc_r']],[])
CALC=geomi('calcn_r'); DITA=geomi('toes_r'); TIB=geomi('tibia_r'); FEM=geomi('femur_r'); TOR=[g for g in COL if nome(mj.mjtObj.mjOBJ_BODY,m.geom_bodyid[g]) in('torso','pelvis','neck','head')]
BRA=sum([geomi(b) for b in ['humerus_r','ulna_r','radius_r']],[])
DEST=[g for g in COL if d.geom_xpos[g][0]<.02]
mi=lambda gs: min(basso(g) for g in gs)
def risolvi(nome_,obi,parti,nn=6,seme=0):
    rng=np.random.default_rng(seme); best=None
    for k in range(nn):
        x=np.clip(parti+rng.normal(0,.25,len(parti))*(k>0),np.array(lo)+1e-3,np.array(hi)-1e-3)
        r=least_squares(lambda v:(fai(v),np.concatenate([np.atleast_1d(t) for t in obi(v)]))[1],x,bounds=(lo,hi),max_nfev=150)
        if best is None or r.cost<best.cost: best=r
    q=fai(best.x); c=d.subtree_com[0]; print(f'{nome_}: costo {best.cost:.3f} pitch {np.degrees(best.x[0]):.0f} z {best.x[1]:.2f} com y {c[1]:.2f} z {c[2]:.2f} | '+' '.join(f'{n}:{np.degrees(v):.0f}' for n,v in zip(['flex']+SIM,best.x[2:]))+f' | mano {mi(MANO):.3f} palmo {mi(PALMO):.3f} y {d.xpos[B("thirdmc_r")][1]:.2f} x {d.xpos[B("thirdmc_r")][0]:.2f} spalla y {d.xpos[B("humerus_r")][1]:.2f} braccio {mi(BRA):.3f} | tib {mi(TIB):.3f} gin y {d.xpos[B("tibia_r")][1]:.2f} | calc {mi(CALC):.3f} dita {mi(DITA):.3f} y {d.xpos[B("calcn_r")][1]:.2f} | busto {mi(TOR):.3f} fem {mi(FEM):.3f}'); return best.x,q
P=lambda b: d.xpos[B(b)]
neg=lambda x: min(x,0)
R3=lambda b: d.xmat[B(b)].reshape(3,3)
PEL=geomi('pelvis'); PET=geomi('torso'); PUGNO=sum([geomi(b) for b in ['secondmc_r','thirdmc_r','fourthmc_r','2proxph_r','3proxph_r','4proxph_r']],[])
CW=np.ones(len(SIM)); 
for n,w in [('hip_adduction',4),('hip_rotation',4),('subtalar_angle',4),('deviation',3),('flexion',2),('pro_sup',.6),('knee_angle',.5),('hip_flexion',.4),('shoulder_elv',.4),('elbow_flexion',.7)]: CW[SIM.index(n)]=w
def comune(v):
    return [ .12*CW*(v[3:]-rip[3:]), .3*(v[2]+.1), 30*neg(mi(DEST)), 30*neg(mi(DEST)) ]
def pugno(x,y,w=4):      # il pugno a terra, con la mano verticale
    R=R3('thirdmc_r'); f=-R[:,1]; return [25*mi(PUGNO), w*(P('thirdmc_r')[0]-x), w*(P('thirdmc_r')[1]-y), .8*(f[0]),.8*(f[1]), 20*neg(mi(BRA)-.05)]
def su(v,**k): x=rip.copy(); 
def base(**k):
    x=rip.copy()
    for n,v in k.items():
        if n=='pitch': x[0]=np.radians(v)
        elif n=='z': x[1]=v
        elif n=='flex': x[2]=np.radians(v)
        else: x[3+SIM.index(n)]=np.radians(v)
    return x
palmo_giu=lambda: 0
F={}
def salva(n,r): F[n]=r[1].tolist(); F['_'+n]=r[0].tolist()
if __name__=='__main__':
    ti=lambda n: v_[3+SIM.index(n)]
    ang=lambda v,n: v[3+SIM.index(n)]
    piatto=lambda v: [20*mi(CALC),20*mi(DITA),4*ang(v,'mtp_angle')]
    CW[SIM.index('elbow_flexion')]=2.5
    com=lambda: d.subtree_com[0]
    salva('prona',risolvi('prona',lambda v: comune(v)+[20*mi(PEL),20*mi(PET),10*mi(DITA),5*(v[0]-1.5),4*(P('thirdmc_r')[0]+.32),4*(P('thirdmc_r')[1]-P('humerus_r')[1]+.18),20*(mi(PUGNO)-.0),1.5*(ang(v,'ankle_angle')-.45),1.5*(ang(v,'mtp_angle')-.5)],base(pitch=88,z=.1,elbow_flexion=90,shoulder_elv=110,elv_angle=20,ankle_angle=25,mtp_angle=28)))
    salva('bambina',risolvi('bambina',lambda v: comune(v)+[20*mi(TIB),20*mi(DITA),3*(ang(v,'knee_angle')-2.0),2*(ang(v,'hip_flexion')-1.95),1*(ang(v,'ankle_angle')-.45),2*(ang(v,'mtp_angle')-.5),20*mi(PUGNO),4*(P('thirdmc_r')[0]+.25),4*(P('thirdmc_r')[1]-P('humerus_r')[1]+.42),30*neg(mi(DEST)-.005)],base(pitch=95,z=.4,elbow_flexion=20,shoulder_elv=150,elv_angle=60,hip_flexion=110,knee_angle=115,ankle_angle=25,mtp_angle=28)))
    salva('carponi',risolvi('carponi',lambda v: comune(v)+[20*mi(TIB),20*mi(DITA),4*(P('tibia_r')[1]-P('femur_r')[1]+.05),2*(ang(v,'ankle_angle')-.45),2*(ang(v,'mtp_angle')-.5)]+pugno(-.22,P('humerus_r')[1]-.22),base(pitch=75,z=.5,elbow_flexion=12,shoulder_elv=100,hip_flexion=85,knee_angle=100,ankle_angle=25,mtp_angle=28)))
    for D,cy,kn in [(.92,.24,.6),(.75,.2,.7),(.55,.14,.8),(.40,.10,.8),(.28,.07,.85)]:
        salva(f'orso{int(D*100)}',risolvi(f'orso{int(D*100)}',lambda v: comune(v)+[20*mi(DITA),(20 if D<.6 else 5)*(mi(CALC)-(.05 if D>.6 else 0)),4*ang(v,'mtp_angle') if D<.6 else 0]+pugno(-.22,P('toes_r')[1]-D)+[4*(ang(v,'knee_angle')-kn),8*neg(P('toes_r')[1]-cy-com()[1])*-1,8*neg(com()[1]-P('toes_r')[1]+cy)],base(pitch=105,z=.7,elbow_flexion=12,shoulder_elv=150,hip_flexion=110,knee_angle=45,ankle_angle=10)))
    salva('raccolta',risolvi('raccolta',lambda v: comune(v)+piatto(v)+pugno(-.22,P('toes_r')[1]-.20)+[10*(com()[1]-(P('calcn_r')[1]-.125)),1*(ang(v,'knee_angle')-1.2)],base(pitch=60,z=.5,elbow_flexion=15,shoulder_elv=90,hip_flexion=90,knee_angle=80,ankle_angle=25,flex=-40)))
    salva('china',risolvi('china',lambda v: comune(v)+piatto(v)+[8*(com()[1]-(P('calcn_r')[1]-.125)),2*(ang(v,'knee_angle')-1.0),4*(v[0]-.9),2*(ang(v,'shoulder_elv')-.6)],base(pitch=60,z=.6,elbow_flexion=15,shoulder_elv=40,hip_flexion=90,knee_angle=60,ankle_angle=20,flex=-15)))
    json.dump(F,open('/home/user/v698/alz/pose.json','w'))
    for k in F:
        if k[0]=='_': v=F[k]; print('K_'+k[1:].upper()+' = {%.1f, %.3f, %.1f, {'%(np.degrees(v[0]),v[1],np.degrees(v[2]))+', '.join('%.1f'%np.degrees(x) for x in v[3:10])+'}, {'+', '.join('%.1f'%np.degrees(x) for x in v[10:17])+'}},')
