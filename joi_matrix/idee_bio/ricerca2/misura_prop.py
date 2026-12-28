import os, json, numpy as np, sys
os.chdir('/home/user/v700/rr'); sys.path.insert(0,'.'); from misura import S,R,X,V,O,VV,W,msc; os.chdir('/home/user/v700/bio')
P={i:{} for i in S}
for l in open('voti_prop.txt'): p=l.split(); P[int(p[0])]={t[:3]:int(t[3]) for t in p[1:]}
C={x['i']:{k[:3] for k,v in x['r'].items() if isinstance(v,dict) and v.get('t')} for x in json.load(open('proposte.json'))}
CHIEDE={71,112,62,152,54,22,143,5,6,41,45,12,30,91,49,28,157,125,82,52,119,73,58,90,89,117,114,149,53,67,16,85,15,105,124}   # chiede di fare o spiegare qualcosa: qui «non so farlo, posso…» vale 1
def d(n,x): x=np.array(x,float); print(f'{n:66s} {W@x:.2f} | dialogo {x[msc].mean():.2f}  wild {x[~msc].mean():.2f} | fuori luogo {100*(W@(x==0)):.0f}%'); return x
mo=[max(P[i].values(),default=0) for i in S]; H=[np.where(X[i],0,V[i]).max() for i in S]; on=[float(i in CHIEDE) for i in S]; g=[VV[i]['v700'] for i in S]
print('messaggi',len(S),'· richieste di fare o spiegare qualcosa:',len(CHIEDE&set(S)),'di cui wild',sum(1 for i in S if i in CHIEDE and R[i]['f']!='msc'),'su',int((~msc).sum()))
for k in ('dia','asc','emo','mon','sap','con'): n=[i for i in S if k in C[i]]; print(f'  modulo {k}: propone {len(n)} volte, adatta o passabile {sum(P[i].get(k,0)>0 for i in n)}, adatta {sum(P[i].get(k,0)==2 for i in n)}')
d('6.9.2 com’è (prova cieca)',[VV[i]['v692'] for i in S]); d('arbitro PERFETTO fra i moduli, senza banca',mo); d('arbitro PERFETTO fra moduli e banca onesta (8 candidati)',np.maximum(mo,H)); d('  … più «non so farlo» detto al momento giusto',np.maximum(np.maximum(mo,H),on))
d('frasi scritte a mano della 7.0 (com’è, non perfetto)',g); d('arbitro PERFETTO fra tutto questo',np.maximum.reduce([mo,H,on,g])); d('arbitro PERFETTO senza banca (moduli, onestà, frasi 7.0)',np.maximum.reduce([mo,on,g]))
if os.path.exists('p_richiesta.npy'):
    p=np.load('p_richiesta.npy'); a=np.array([VV[i]['v692'] for i in S],float); r=p>0; b=np.where(r,np.maximum(on,0),a); d('6.9.2 + ammette il limite quando riconosce una richiesta (ammetterlo vale 1)',b)
    c=np.where(r,np.where(np.array(mo)==2,a,b),a); D=b-a; g_=np.random.default_rng(3); B=[(W[k]*D[k]).sum()/W[k].sum() for k in (g_.integers(0,len(S),len(S)) for _ in range(4000))]; print('   guadagno %.2f [%.2f; %.2f], peggiorate %d, migliorate %d'%(W@D,*np.quantile(B,[.025,.975]),(D<0).sum(),(D>0).sum()))
    d('7.0 + lo stesso',np.where(r,np.maximum(on,np.where(on,g,0)),g))
