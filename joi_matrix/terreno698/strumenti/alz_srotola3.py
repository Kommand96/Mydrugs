exec(open('/home/user/v698/alz/mani_b.py').read().split("\nif __name__=='__main__':")[0])
import pickle
over=lambda x,a: max(x-a,0.)
def lavs(a):
    sp,cy,br,seme,wx=a; b=io.StringIO()
    with contextlib.redirect_stdout(b):
        R_={x[3:5]:v for x,v,t in pickle.load(open('/home/user/v698/alz/chino2.pkl','rb'))}; x0=R_[(-.20,.03)].copy(); x0[IX['flex_extension']]=np.radians(sp); x0[1]*=(abs(sp)/60)
        for s_ in '_r','_l': x0[IX['hip_rotation'+s_]]=.15
        bb={'basse':dict(elv_angle=10,shoulder_elv=10,elbow_flexion=15),'dietro':dict(elv_angle=-60,shoulder_elv=30,elbow_flexion=10),'piegate':dict(elv_angle=10,shoulder_elv=20,elbow_flexion=110),'indietro':dict(elv_angle=-50,shoulder_elv=35,elbow_flexion=100)}[br]
        for n,g in bb.items():
            for s in '_r','_l': x0[IX[n+s]]=np.radians(g)
        ref=x0.copy(); W_=WW.copy(); W_[IX['flex_extension']]=1.; 
        for n in('hip_flexion','knee_angle','ankle_angle','subtalar_angle'): 
            for s in '_r','_l': W_[IX[n+s]]=.02
        W_[1]=.02; globals()['WW']=W_
        ob=lambda v: pun(v)+[20*mi(TR),20*mi(DITA),1*(an(v,'ankle_angle_r')-.4),1*(an(v,'mtp_angle_r')-.4),6*(P('tibia_r')[0]-kl()[0]+.28),8*(P('tibia_r')[1]-kl()[1]),10*(P('toes_l')[0]-kl()[0]-wx),10*(P('toes_r')[0]-P('tibia_r')[0]+wx),20*(com()[0]-kl()[0]+.14),16*(com()[1]-kl()[1]-cy),5*v[3],5*v[2],20*over(.06,mi(MAN['r'])),20*over(.06,mi(MAN['l']))]
        v=ris('s',ob,x0,nn=3,seme=seme,ref=ref); racconta('s',TUTTI); r=P('head'); 
    return a,v,b.getvalue(),com().copy(),kl().copy()
if __name__=='__main__':
    L=[(sp,cy,br,0,0) for br in ('piegate','indietro') for sp in (-60,-45,-30,-15) for cy in (.025,.05)]
    with Pool(4) as p: R=p.map(lavs,L,chunksize=1)
    pickle.dump(R,open('srotola3.pkl','wb'))
    for a,v,t,c,k in R:
        l=t.split('\n'); print(a[:3],l[0][3:36],'com',(c[1]-k[1]).round(3),c[2].round(3),l[0].split('|')[1][:30],'|',' '.join(l[1].split())[:60],l[1].split('|')[-1][:60])
