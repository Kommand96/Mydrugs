exec(open('/home/user/v698/alz/mani_b.py').read().split("\nif __name__=='__main__':")[0])
if __name__=='__main__':
    L=[('chino',0,0,ym,cy,-.14,0,s) for ym in (-.26,-.20,-.14) for cy in (-.03,0.,.03,.06) for s in (0,)]
    with Pool(4) as p: R=p.map(lav,L,chunksize=1)
    import pickle; pickle.dump([(a,r[1],r[2]) for a,r in zip(L,R)],open('chino2.pkl','wb'))
    for a,(n,v,t) in zip(L,R): print(a[3:5],' '.join(t.split())[:420],flush=True)
