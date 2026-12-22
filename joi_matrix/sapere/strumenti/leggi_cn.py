# conta archi e termini per lingua, relazioni e contesti; salva gli archi fra le sette lingue
import gzip,json,collections,pickle
LG={'it','en','es','fr','de','nl','pt'}
R=collections.Counter();T={l:set() for l in LG};X=collections.Counter();S=collections.Counter();lic=collections.Counter();ds=collections.Counter()
o=gzip.open('cn7.tsv.gz','wt',compresslevel=2)
for l in gzip.open('conceptnet.csv.gz','rt'):
    _,r,a,b,j=l.rstrip('\n').split('\t'); 
    if not a.startswith('/c/'): continue
    A=a.split('/'); 
    if A[2] not in LG: continue
    B=b.split('/')
    r=r[3:]
    if b.startswith('/c/'):
        if B[2] not in LG: continue
        T[B[2]].add(B[3])
    elif r!='ExternalURL': continue
    T[A[2]].add(A[3]); R[r,A[2]==B[2] if len(B)>2 else None]+=1
    J=json.loads(j); ds[J['dataset']]+=1; lic[J['license']]+=1
    if r=='HasContext': X[b]+=1
    o.write(f"{r}\t{a[3:]}\t{b[3:] if b.startswith('/c/') else b}\t{J['weight']}\t{J['dataset'][3:]}\t{J['license'][3:]}\n")
o.close(); pickle.dump(T,open('termini.pkl','wb'))
print({k:len(v) for k,v in T.items()}); print(R.most_common(70)); print(ds.most_common()); print(lic); print(X.most_common(250))
