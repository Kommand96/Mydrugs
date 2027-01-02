import pickle,numpy as np
exec(open('/home/user/v698/alz/asim.py').read().split('\nif __name__')[0])
S={a[:3]:v for a,v,*_ in pickle.load(open('srotola3.pkl','rb'))}; C={a[3:5]:v for a,v,t in pickle.load(open('chino3.pkl','rb'))}
L=[('m15',S[(-15,.05,'piegate')]),('m30',S[(-30,.05,'piegate')]),('m45',S[(-45,.05,'piegate')]),('m60',S[(-60,.05,'piegate')]),('c2',C[(-.24,.025)]),('c1',C[(-.24,0.)]),('c0',C[(-.24,-.05)])]
for n,v in L:
    q=faia(v).copy(); a,res,lib,fz=statica(TUTTI); q[2]+=-min(basso(g) for g in COL)+0.0
    act=np.zeros(m.na); 
    for i,k in enumerate(MUS): act[m.actuator_actadr[k]]=a[i]
    np.r_[q,np.zeros(m.nv),act,0.].tofile(f'/home/user/v698/stati/fer_{n}.bin'); print(n,'sforzo %.0f manca %.0f'%(np.sum(a**2),np.abs(res).max()),round(-min(basso(g) for g in COL),4))
