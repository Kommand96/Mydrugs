# La memoria di Joi insegna ad accordare l'articolo con la parola? Conteggi sulle frasi di addestramento, prova sulle frasi di un'altra parte (val/test), mai lette. GPL-3.0.
import sys,re,collections; sys.path.insert(0,'/home/user/mydrugs/joi_matrix/sft/strumenti'); import addestra as AD
ART={'it':"il lo la i gli le l'",'es':'el la los las','fr':"le la les l'",'de':'der die das den dem','nl':'de het','pt':'o a os as'}
SEP=re.compile(r"[^\W\d_]+['’]?|\S")
for L,a in ART.items():
    a=set(a.split()); c=AD.coppie([L])[L]; tr=[t for x in c if x['split']=='train' for t in (x['u'],x['r'])]; te=list(dict.fromkeys(t for x in c if x['split']!='train' for t in (x['u'],x['r']))); st=set(tr); te=[t for t in te if t not in st]
    def coppie(T):
        for t in T:
            w=[x.replace('’',"'") for x in SEP.findall(t.lower())]
            for x,y in zip(w,w[1:]):
                if x in a and len(y)>2 and y[0].isalpha(): yield x,y
    N=collections.defaultdict(collections.Counter); F=collections.defaultdict(collections.Counter); M=collections.Counter()
    for x,y in coppie(tr): N[y][x]+=1; F[y[0],y[-2:]][x]+=1; M[x]+=1
    n=ok=nota=okn=okf=0; base=0; top=M.most_common(1)[0][0]
    for x,y in coppie(te):
        n+=1; base+=x==top; k=sum(N[y].values())>=3
        p=(N[y] if k else F.get((y[0],y[-2:])) or M).most_common(1)[0][0]; ok+=p==x; nota+=k; okn+=k and p==x; okf+=(not k) and p==x
    print(f'{L}: frasi di memoria {len(tr)}, prove {n}  articolo giusto {100*ok/n:.1f}%  (parola già vista {100*nota/n:.0f}%: {100*okn/max(1,nota):.1f}%; parola nuova, dalla forma: {100*okf/max(1,n-nota):.1f}%)  sempre «{top}»: {100*base/n:.1f}%',flush=True)
