exec(open('/home/user/v698/alz/affondo.py').read().split("if __name__=='__main__':")[0])
A_=dict(np.load('affondo.npz')); pr=A_['af3']; C=lambda g: ((1-g)*.5*DD[0]+g*.02,(1-g)*.5*DD[1]+g*-.05)
for n,g,z in (('af4',.8,.825),('af5',1.,.835)):
    k=C(g); pr=ris(n,lambda v: pie(v)+[(20 if n=='af4' else 20)*mi(DL),8*(tl()[1]-cr()[1]-DD[1]),8*(tl()[0]-cr()[0]-DD[0]),8*(com()[1]-cr()[1]-k[1]),8*(com()[0]-cr()[0]-k[0]),10*(com()[2]-z),2*v[3],2*v[1],2*(an(v,'mtp_angle_l')-.5),25*neg(mi(CL)-.0)],pr+0,nn=3,ref=misto(pr)); racconta(n,TUTTI); A_[n]=pr
st=ris('stacca',lambda v: pie(v)+[25*neg(min(mi(DL),mi(CL))-.03),6*(tl()[1]-cr()[1]-.15),8*(tl()[0]-cr()[0]-.2),8*(com()[1]-cr()[1]+.055),10*(com()[0]-cr()[0]-.03),10*(com()[2]-.84),2*v[3],2*v[1]],pr+0,nn=3,ref=misto(pr)); racconta('stacca',TUTTI)
o=dict(np.load('seq9-0.4.npz')); o.update(A_); o['stacca']=st; np.savez('seq10.npz',**o); print(list(o))
