# come passetti4, ma il baricentro deve stare a MARG metri dentro il triangolo ginocchio d'appoggio - due mani (la punta del piede dietro non conta)
exec(open('/home/user/v698/alz/passetti4.py').read().split("if __name__=='__main__':")[0].replace("D,xr,xl,wl=.35,.23,.14,wl_;","D,xr,xl,wl=DD_,XR_,XL_,wl_;"))
MARG=.045
def cx_di(xr,ym,cy,marg): return -max(0.,(xr*abs(cy)-marg*np.hypot(xr,ym))/abs(ym))
def tre(a):
    xr,ym,cy,marg,D=a; globals().update(XR_=xr,XL_=.15,DD_=D); cx=cx_di(xr,ym,cy,marg); out=[]
    for n,y,sm in (('mpeso',0,0),('mpassa1',.25,1),('mpassa2',.11,1),('mpassa3',-.04,1),('mpianta',-.19,1)):
        k=.5 if n=='mpeso' else .6; r=una2((n,y,cx,cy,sm,k,ym)); out.append(r)
    return a,cx,out
if __name__=='__main__':
    L=[(xr,ym,cy,.045,D) for D in (.35,.26) for xr in (.23,.31) for ym in (-.40,-.46) for cy in (-.10,-.14)]
    with Pool(4) as po: R=po.map(tre,L,chunksize=1)
    for a,cx,o in R: print(a,'cx %.3f'%cx,' '.join('%s %.0f'%(n[1:],e) for n,_,_,e in o),'| totale %.0f massimo %.0f'%(sum(e for *_,e in o),max(e for *_,e in o)),flush=True)
    import pickle; pickle.dump([(a,cx,[(n,v,e,t) for n,v,t,e in o]) for a,cx,o in R],open('/home/user/v698/alz/passetti5.pkl','wb'))
