import json, re, numpy as np
D=json.load(open('estratti.json')); R={r['i']:r for r in D['R']}; O=json.load(open('ordine.json')); S=json.load(open('scelti.json')); VV={v['i']:v for v in json.load(open('/home/user/mydrugs/joi_matrix/sinergia70/prove/cieca2_voti.json'))}
V={i:np.zeros(len(O[str(i)])) for i in S}; X={i:np.zeros(len(O[str(i)]),bool) for i in S}
for l in open('voti.txt'):
    p=l.split(); i=int(p[0]); assert i in V,i
    for t in p[1:]: m=re.match(r'([a-h])([12])(\*?)$',t); j=O[str(i)][ord(m[1])-97]; V[i][j]=int(m[2]); X[i][j]=bool(m[3])
W=np.array([1. if R[i]['f']=='msc' else 3. for i in S]); W/=W.sum(); msc=np.array([R[i]['f']=='msc' for i in S])
def dire(n,v): v=np.array(v,float); print(f'{n:58s} media {W@v:.2f}  fuori luogo {100*(W@(v==0)):.0f}%  adatte {100*(W@(v==2)):.0f}%   | dialogo {v[msc].mean():.2f}  wild {v[~msc].mean():.2f}'); return v
def G(i):   # probabilità di apertura e chiusura
    r=R[i]; return np.array(r['pa']),np.array(r['pc']),np.exp(np.array(r['s'])).reshape(len(r['pa']),-1)
if __name__=='__main__':
    H={i:np.where(X[i],0,V[i]) for i in S}
    print('messaggi',len(S)); base=dire('banca, la prima (ordine attuale)',[V[i][0] for i in S]); dire('banca, a caso fra 8',[V[i].mean() for i in S]); orac=dire('TETTO: la migliore fra 8',[V[i].max() for i in S])
    dire('banca, la prima, vita inventata = 0',[H[i][0] for i in S]); dire('TETTO senza vita inventata',[H[i].max() for i in S])
    g=dire('grafo 7.0 (voto della prova cieca)',[VV[i]['v700'] for i in S]); dire('6.9.2 (voto della prova cieca)',[VV[i]['v692'] for i in S])
    dire('TETTO insieme: la migliore fra banca (onesta) e grafo',[max(H[i].max(),VV[i]['v700']) for i in S])
