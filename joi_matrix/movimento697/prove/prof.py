import json,sys,collections
p=json.load(open(sys.argv[1])); N={n['id']:n for n in p['nodes']}; c=collections.Counter(); dt=p['timeDeltas']
for s,t in zip(p['samples'],dt): c[N[s]['callFrame']['functionName']]+=t
par={}
for n in p['nodes']:
    for k in n.get('children',[]): par[k]=n['id']
inc=collections.Counter()
for s,t in zip(p['samples'],dt):
    seen=set(); i=s
    while i is not None:
        f=N[i]['callFrame']['functionName']
        if f not in seen: seen.add(f); inc[f]+=t
        i=par.get(i)
P=float(sys.argv[2]); tot=inc.get('joi_passo',1)
print('proprio, ms per passo'); [print(f'  {t/1e3/P:7.3f}  {f}') for f,t in c.most_common(28)]
print('con i figli'); [print(f'  {t/1e3/P:7.3f}  {f}') for f,t in inc.most_common(45)]
