import re; s=open('rl.py').read(); i=s.index("    E1={}"); s=s[:i]+"""
    for q in (.15,.3,.5,.75,1.):
        o=[]
        for seme in range(2 if q<1 else 1):
            ra,rt=[],[]
            for k in range(5):
                te=torch.tensor((F==k)&ver); tg=[x for x in ids if fold[x]!=k]; rn=np.random.default_rng(seme*10+k); keep=set(rn.permutation(tg)[:int(q*len(tg))].tolist()); trn=(F!=k)&np.array([x<0 or x in keep for x in g]); tr=torch.tensor(trn); m=G2(V[tr],ya[tr],yc[tr],torch.tensor(w0[trn]).float(),'contrasto'); a,c,p,_=m.scegli(V[te]); j=torch.arange(len(a)); x,y=ya[te][j,a],yc[te][j,c]; ra+=x.tolist(); rt+=(x*y).tolist()
            o.append((np.mean(ra),np.mean(rt)))
        print('quota di etichette',q,'messaggi',int(q*.8*len(ids)),'apertura %.3f tutte e due %.3f'%tuple(np.mean(o,0)),f'({time.time()-t:.0f} s)',flush=True)
"""; exec(compile(s,'curva','exec'))
