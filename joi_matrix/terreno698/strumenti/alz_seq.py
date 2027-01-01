exec(open('/home/user/v698/alz/asim.py').read().split('\nif __name__')[0])
TR=geomi('tibia_r'); CL=geomi('calcn_l'); 
def W_(k): global WW; WW=np.array(k)
W0=WW.copy(); S={}
def fa(n,ob,x0,ref=None,nn=5):
    v=ris(n,ob,x0,nn=nn,ref=ref); racconta(n,TUTTI); S[n]=v; return v
def misto(prev):      # vicino alla posa di prima, ma le braccia tornano morbide
    r=.6*prev+.4*RIP; r[0]=prev[0]; return r
kl=lambda: P('tibia_l'); kr=lambda: P('tibia_r'); cr=lambda: P('calcn_r'); tr=lambda: P('toes_r'); tl=lambda: P('toes_l')
sotto=lambda v: 30*neg(mi(ALTRI)-.015)
TESTA=lambda: [1.5*R3('torso')[1,2]*0]
alte=fa('alte',lambda v: sin_(v)+[20*mi(TR),20*mi(DITA),2*(an(v,'ankle_angle_r')-.55),2*(an(v,'mtp_angle_r')-.5),8*(com()[1]-kl()[1]-.06),6*(com()[0]-.5*(kl()[0]+kr()[0])),8*(kl()[0]-kr()[0]-.20),6*(kl()[1]-kr()[1]),2*v[1],3*v[2],3*v[3]],P0(z=.45,knee_angle_r=95,knee_angle_l=95,ankle_angle_r=30,ankle_angle_l=30,mtp_angle_r=28,mtp_angle_l=28))
peso=fa('peso',lambda v: sin_(v)+[20*(mi(TR)-.0),20*neg(mi(DITA)-.0),2*(an(v,'ankle_angle_r')-.5),8*(com()[1]-kl()[1]-.07),10*(com()[0]-kl()[0]+.03),5*(kl()[1]-kr()[1]),5*(kl()[0]-kr()[0]-.20)],alte,misto(alte))
pr=peso
for i,(yy,xx,zz) in enumerate([(.30,-.24,.10),(.12,-.30,.09),(-.04,-.30,.07),(-.18,-.24,.06)]):
    b=pr.copy()
    if i==0: b[IX['hip_flexion_r']]=.7; b[IX['hip_adduction_r']]=-.3; b[IX['knee_angle_r']]=2.0; b[2]=.3
    pr=fa(f'passa{i+1}',lambda v: sin_(v)+[25*neg(mi(PIE)-.025),25*neg(mi(TR)-.03),8*(cr()[1]-kl()[1]-yy),3*(cr()[0]-kl()[0]-xx),10*(com()[0]-kl()[0]+(.02 if i<2 else .035)),6*(com()[1]-kl()[1]-(.07-.02*i)),sotto(v)],b,misto(pr))
CX=-.20; CY=-.18
mezza=fa('mezza',lambda v: sin_(v)+[20*mi(CALC),20*mi(DITA),4*an(v,'mtp_angle_r'),2*an(v,'subtalar_angle_r'),8*(cr()[1]-kl()[1]-CY),8*(cr()[0]-kl()[0]-CX),8*(com()[1]-kl()[1]+.05),8*(com()[0]-kl()[0]+.09),2*v[3]],P0(z=.5,hip_flexion_r=90,knee_angle_r=95,knee_angle_l=85,ankle_angle_l=30,mtp_angle_l=28),misto(pr))
DD=[tl()-cr()][0].copy(); print('punta sinistra dietro al tallone destro',DD.round(3))
pie=lambda v: [20*mi(CALC),20*mi(DITA),4*an(v,'mtp_angle_r'),2*an(v,'subtalar_angle_r')]
def spinta(n,prev,dcy,dcx,z,lean,gin=None):
    return fa(n,lambda v: pie(v)+[20*mi(DL),8*(tl()[1]-cr()[1]-DD[1]),8*(tl()[0]-cr()[0]-DD[0]),8*(com()[1]-cr()[1]-dcy),8*(com()[0]-cr()[0]-dcx),2*v[3],2*(v[1]-lean),2*(an(v,'mtp_angle_l')-.5)]+([10*(mi(TL)-gin)] if gin else [10*(com()[2]-z)]),prev+0,misto(prev))
sp0=spinta('spinge0',mezza,.13,.045,0,.25,.05)
sp1=spinta('spinge1',sp0,.09,.028,.68,.3)
sp2=spinta('spinge2',sp1,.02,.005,.75,.25)
st=fa('stacca',lambda v: pie(v)+[25*neg(min(mi(DL),mi(CL))-.03),6*(tl()[1]-cr()[1]-.15),8*(tl()[0]-cr()[0]-.2),8*(com()[1]-cr()[1]+.06),10*(com()[0]-cr()[0]-.02),10*(com()[2]-.80),2*v[3],2*(v[1]-.1)],sp2+0,misto(sp2))
un=fa('unita',lambda v: pie(v)+[20*mi(CL),20*mi(DL),4*an(v,'mtp_angle_l'),2*an(v,'subtalar_angle_l'),8*(P('calcn_l')[1]-cr()[1]),8*(P('calcn_l')[0]-cr()[0]-.2),8*(com()[1]-cr()[1]+.075),8*(com()[0]-cr()[0]-.1),10*(com()[2]-.86),2*v[3],2*v[1]],RIP,RIP)
np.savez('/home/user/v698/alz/seq.npz',**S)
