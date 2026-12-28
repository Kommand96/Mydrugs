from misura import *; import pickle
o=pickle.load(open('bio.pkl','rb')); H={i:np.where(X[i],0,V[i]) for i in S}
def auc(f):
    n=t=0
    for i in S:
        p=f(i); v=V[i]
        for a in range(len(v)):
            for b in range(len(v)):
                if v[a]>v[b]: n+=1; t+=(p[a]>p[b])+.5*(p[a]==p[b])
    return t/n
F={'coseno (oggi)':lambda i:o[i]['cos'][:8],'fondo per frase (z, BLAST)':lambda i:o[i]['z'][:8],'CSLS (contro le frasi buone per tutto)':lambda i:o[i]['csls'][:8],'E-value empirico':lambda i:-o[i]['rango'][:8],'consenso fra 20':lambda i:o[i]['cons'][:8],'coseno+consenso':lambda i:o[i]['cos'][:8]+o[i]['cons'][:8],'csls+consenso':lambda i:o[i]['csls'][:8]+o[i]['cons'][:8]}
for n,f in F.items(): v=np.array([V[i][int(np.argmax(f(i)))] for i in S]); print(f'{n:40s} AUC nel messaggio {auc(f):.3f}   media {W@v:.2f}  dialogo {v[msc].mean():.2f}')
def A(p,y): p=np.array(p); y=np.array(y,bool); a,b=p[y],p[~y]; return ((a[:,None]>b).mean()+.5*(a[:,None]==b).mean())
y=[V[i][0]>0 for i in S]; print('\nla prima frase è buona? (tacere o no)  buone',sum(y),'su',len(y))
for n,f in {'coseno (oggi)':lambda i:o[i]['cos'][0],'z per frase':lambda i:o[i]['z'][0],'E-value empirico':lambda i:-o[i]['rango'][0],'z nella banca':lambda i:o[i]['zq'],'consenso medio':lambda i:o[i]['cons'].mean(),'stacco dalle altre':lambda i:o[i]['stacco'],'lunghezza −':lambda i:-len(R[i]['q'])}.items(): p=[f(i) for i in S]; print(f'  {n:22s} AUC {A(p,y):.3f}   solo wild {A(np.array(p)[~msc],np.array(y)[~msc]):.3f}   solo dialogo {A(np.array(p)[msc],np.array(y)[msc]):.3f}')
