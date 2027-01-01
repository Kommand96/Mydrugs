# l'affondo per ogni posto in cui può atterrare il piede: griglia di posizioni del tallone destro rispetto al ginocchio sinistro
exec(open('/home/user/v698/alz/affondo.py').read().split("def una(a):")[0])
S1=dict(np.load('/home/user/v698/alz/seq9-0.4.npz')); faia(S1['mezza']); DT=(tl()-kl()).copy(); DT[0]=.05
GX_=(-.20,-.38,-.56); GY_=(.0,-.16,-.32); ZZ=(.60,.67,.74,.80,.825)
def cella(a):
    cx,cy,sch=a; f,lean=sch; DD=DT-np.array([cx,cy,0]); b=io.StringIO(); out=[]
    with contextlib.redirect_stdout(b):
        C=lambda g: ((1-g)*.5*DD[0]+g*.02,(1-g)*.5*DD[1]+g*-.05); k=C(f[0]); x0=misto(S1['mezza'],.8); x0[IX['hip_adduction_r']]=np.radians(-12 if cx<-.3 else 0); x0[IX['hip_flexion_r']]=np.radians(85); x0[IX['knee_angle_r']]=np.radians(95)
        pr=ris('amezza',lambda v: sin_(v)+[20*mi(CALC),20*mi(DITA),4*an(v,'mtp_angle_r'),2*an(v,'subtalar_angle_r'),8*(cr()[1]-kl()[1]-cy),8*(cr()[0]-kl()[0]-cx),8*(tl()[0]-kl()[0]-DT[0]),8*(com()[1]-cr()[1]-k[1]),8*(com()[0]-cr()[0]-k[0]),2*v[3],2*(v[1]-lean)],x0,nn=4,ref=misto(S1['mezza'],.5)); aa,_=racconta('amezza',TUTTI); out.append(('amezza',pr,float(np.sum(aa**2))))
        for i,(z,g) in enumerate(zip(ZZ,f[1:])):
            k=C(g); pr=ris(f'af{i}',lambda v: pie(v)+[20*mi(DL),8*(tl()[1]-cr()[1]-DD[1]),8*(tl()[0]-cr()[0]-DD[0]),8*(com()[1]-cr()[1]-k[1]),8*(com()[0]-cr()[0]-k[0]),10*(com()[2]-z),2*v[3],2*(v[1]-lean*max(0,1-i/4)),2*(an(v,'mtp_angle_l')-.5),25*neg(mi(TL)-.02),25*neg(mi(CL)-.0)],pr+0,nn=3,ref=misto(pr)); aa,_=racconta(f'af{i}',TUTTI); out.append((f'af{i}',pr,float(np.sum(aa**2))))
    return a,out,b.getvalue()
if __name__=='__main__':
    SCH=[((.1,.15,.2,.3,.5,.8),.1),((.25,.35,.45,.55,.7,.85),.1),((.1,.15,.2,.3,.5,.8),.25)]
    L=[(cx,cy,s) for s in SCH for cx in GX_ for cy in GY_]; print('DT',DT.round(3))
    with Pool(4) as p: R=p.map(cella,L,chunksize=1)
    for a,o,t in R: print(a[0],a[1],SCH.index(a[2]),'  '.join('%s %.0f'%(n,e) for n,_,e in o),'| alt',' '.join('%.2f'%(float(l.split(' z ')[1].split()[0])) for l in t.split('\n') if ' z ' in l))
    import pickle; pickle.dump([(a[0],a[1],SCH.index(a[2]),[(n,v,e) for n,v,e in o]) for a,o,_ in R],open('/home/user/v698/alz/griglia.pkl','wb'))
    for s in range(3): print('schema',s,'totale %.0f'%sum(e for a,o,_ in R if SCH.index(a[2])==s for *_,e in o))
