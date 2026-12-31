# pose asimmetriche: in ginocchio sulla sinistra, il piede destro passa avanti
exec(open('/home/user/v698/alz/sforzo.py').read().split("if __name__=='__main__':\n    import time")[0])
GA=SIM[7:]; BR=SIM[:7]; ROT=['pelvi_x','pelvi_y','pelvi_z']; SP=['flex_extension','lat_bending','axial_rotation']
NV=['z']+ROT+SP+[b+'_r' for b in BR]+[b+'_l' for b in BR]+[g+'_r' for g in GA]+[g+'_l' for g in GA]
IX={n:i for i,n in enumerate(NV)}
def faia(v):
    q=q0.copy(); a=np.zeros(4); b=np.zeros(4)
    def Q(ax,t): r=np.zeros(4); r[0]=np.cos(t/2); r[1+ax]=np.sin(t/2); return r
    mj.mju_mulQuat(a,Q(0,v[1]),q0[3:7]); mj.mju_mulQuat(b,Q(1,v[2]),a); mj.mju_mulQuat(a,Q(2,v[3]),b); q[3:7]=a; q[0]=q[1]=0; q[2]=v[0]
    for n in NV[4:]: q[A(n)]=v[IX[n]]
    for n in DITO: q[A(n)]=np.radians(20)
    dip(q); metti(q); return q
def lim_(n): 
    if n=='z': return .05,1.1
    if n in ROT: return -1.5,1.7
    r=m.jnt_range[J(n)]; return r[0]+.03,r[1]-.03
LO=np.array([lim_(n)[0] for n in NV]); HI=np.array([lim_(n)[1] for n in NV]); RIP=np.array([.88 if n=='z' else 0 if n in ROT else q0[A(n)] for n in NV])
WW=np.array([0 if n=='z' else .1 if n in ROT else .15 if n in SP else .05 if n[:-2] in BR else {'hip_adduction':.1,'hip_rotation':.1,'subtalar_angle':.2}.get(n[:-2],.04) for n in NV])
def ris(tit,ob,x0,nn=5,ref=None,seme=0):
    rng=np.random.default_rng(seme); best=None; ref=RIP if ref is None else ref
    for k in range(nn):
        x=np.clip(x0+rng.normal(0,.2,len(x0))*(k>0),LO+1e-3,HI-1e-3)
        r=least_squares(lambda v:(faia(v),np.concatenate([np.atleast_1d(t) for t in [WW*(v-ref)]+ob(v)]))[1],x,bounds=(LO,HI),max_nfev=80)
        if best is None or r.cost<best.cost: best=r
    faia(best.x); c=d.subtree_com[0]; v=best.x
    print(f'{tit}: costo {best.cost:.3f} z {v[0]:.2f} pelvi '+' '.join(f'{np.degrees(v[i]):.0f}' for i in(1,2,3))+f' com {c.round(2)} | ds '+' '.join(f'{np.degrees(v[IX[g+"_r"]]):.0f}' for g in GA)+' | sn '+' '.join(f'{np.degrees(v[IX[g+"_l"]]):.0f}' for g in GA)+' | schiena '+' '.join(f'{np.degrees(v[IX[g]]):.0f}' for g in SP)+f" | basso: tib_l {mi(geomi('tibia_l')):.3f} dita_l {mi(geomi('toes_l')):.3f} piede_d {min(mi(CALC),mi(DITA)):.3f} tib_r {mi(TIB):.3f} | gin_l {P('tibia_l').round(2)} cal_r {P('calcn_r').round(2)}")
    return v
P0=lambda **k: np.array([np.radians(k[n]) if n in k and n!='z' else k.get('z',RIP[i]) if n=='z' else RIP[i] for i,n in enumerate(NV)])
TL,DL=geomi('tibia_l'),geomi('toes_l'); com=lambda: d.subtree_com[0]; an=lambda v,n: v[IX[n]]
PIE=CALC+DITA; ALTRI=[g for g in COL if nome(mj.mjtObj.mjOBJ_BODY,m.geom_bodyid[g]) not in('tibia_l','toes_l')]
sin_=lambda v: [20*mi(TL),20*mi(DL),2*(an(v,'ankle_angle_l')-.55),2*(an(v,'mtp_angle_l')-.5)]
if __name__=='__main__':
    TR=geomi('tibia_r')
    alta=ris('ginocchia alte',lambda v: sin_(v)+[20*mi(TR),20*mi(DITA),2*(an(v,'ankle_angle_r')-.55),2*(an(v,'mtp_angle_r')-.5),5*(com()[1]-P('tibia_l')[1]-.08),5*(com()[0]-.5*(P('tibia_l')[0]+P('tibia_r')[0]))],P0(z=.45,knee_angle_r=95,knee_angle_l=95,ankle_angle_r=30,ankle_angle_l=30,mtp_angle_r=28,mtp_angle_l=28)); racconta('alte',TUTTI)
    for yy in (.12,.0,-.12):
        me=ris(f'passa {yy}',lambda v: sin_(v)+[25*neg(mi(PIE)-.02),25*neg(mi(TR)-.02),8*(P('calcn_r')[1]-P('tibia_l')[1]-yy),8*(com()[0]-P('tibia_l')[0]+.02),5*(com()[1]-P('tibia_l')[1]-.05),30*neg(mi(ALTRI)-.015)],P0(z=.47,hip_flexion_r=60,hip_adduction_r=-20,knee_angle_r=115,knee_angle_l=90,ankle_angle_r=30,ankle_angle_l=30,mtp_angle_l=28)); racconta(f'{yy}',TUTTI)
    mg=ris('mezza ginocchia',lambda v: sin_(v)+[20*mi(CALC),20*mi(DITA),4*an(v,'mtp_angle_r'),4*(P('calcn_r')[1]-P('tibia_l')[1]+.34),3*(P('calcn_r')[0]-P('tibia_l')[0]+.2),5*(com()[1]-P('tibia_l')[1]+.10),4*(com()[0]-P('tibia_l')[0]+.08)],P0(z=.5,hip_flexion_r=90,knee_angle_r=90,knee_angle_l=80,ankle_angle_l=30,mtp_angle_l=28)); racconta('mezza',TUTTI)
    np.save('/home/user/v698/alz/asim.npy',np.array([alta,me,mg]))
