exec(open('/home/user/v698/alz/asim.py').read().split('\nif __name__')[0])
import io,contextlib
from multiprocessing import Pool
S=dict(np.load('/home/user/v698/alz/seq.npz')); TR=geomi('tibia_r')
kl=lambda: P('tibia_l'); cr=lambda: P('calcn_r')
WW=WW.copy(); WW[IX['hip_rotation_r']]=.02; WW[IX['hip_adduction_r']]=.02; WW[IX['ankle_angle_r']]=.02; WW[IX['subtalar_angle_r']]=.02
sotto=lambda v: 30*neg(mi(ALTRI)-.015)
over=lambda x,a: max(x-a,0.)
def lav(a):
    i,yy,cl,rl,seme=a; b=io.StringIO()
    with contextlib.redirect_stdout(b):
        nm=f'passa{i+1}'; pr=S[nm].copy(); pr[IX['hip_rotation_r']]=.5 if seme else -.5; pr[IX['hip_adduction_r']]=-.4; pr[1:4]=[0,.1,0]; pr[IX['hip_flexion_l']]=.2; pr[IX['hip_adduction_l']]=0; ref=RIP.copy(); ref[0]=S[nm][0]
        v=ris(nm,lambda v: sin_(v)+[25*neg(mi(PIE)-cl),25*neg(mi(TR)-cl),8*(cr()[1]-kl()[1]-yy),4*over(kl()[0]-cr()[0],.45),15*over(cr()[0]-kl()[0]+.16,0),10*(com()[0]-kl()[0]+(.02 if i<2 else .035)),8*(com()[1]-kl()[1]-(.09,.085,.075,.06)[i]),sotto(v),10*over(abs(v[2]),rl),10*over(v[1],.30),10*over(-v[1],.12),5*v[3],10*over(-v[IX['hip_flexion_l']],.0),6*over(-v[IX['hip_adduction_l']],.30),6*over(abs(v[IX['lat_bending']]),.25)],pr,nn=8,ref=ref,seme=seme); racconta(nm,TUTTI)
    return nm,cl,rl,v,b.getvalue()
if __name__=='__main__':
    L=[(i,y,.035,.28,s) for s in (0,1) for i,y in enumerate((.30,.12,-.04,-.16))]
    with Pool(4) as p: R=p.map(lav,L,chunksize=1)
    for nm,cl,rl,v,t in R: print(rl,t[:620])
    np.savez('/home/user/v698/alz/passa_b.npz',**{f'{R[j][0]}_{L[j][4]}':R[j][3] for j in range(len(R))})
