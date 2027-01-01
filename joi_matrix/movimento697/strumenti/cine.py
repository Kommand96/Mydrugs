# ricerca dei parametri del piano (senza fisica): un cammino liscio e che rispetta piedi e baricentro
import subprocess,re,sys,numpy as np,concurrent.futures as F
from batt import NOMI
G=['8 .1 0','8 .2 0','8 .3 0','8 .35 0','7 0 .3','8 .25 .12','8 .25 -.12']
def prova(par,gait=G,vedi=False):
    inp=''.join('azzera\n'+''.join('par %d %g\n'%(NOMI.index(k),v) for k,v in par.items())+'cammina %s\ncinematica 11\n'%g for g in gait)
    r=subprocess.run(['/dev/shm/tmp/prova_diag'],input=inp,capture_output=True,text=True).stdout.strip().split('\n'); c=0; V=[]
    for l in r:
        v=re.search(r'eff ([\d.]+) max (\d+) .*max ([\d.]+) piedi ([\d.]+) mm com ([\d.]+) mm fine corsa (\d+)% appoggio ([\d.]+) max (\d+) mm.*dcm ([\d.]+)',l)
        if not v: return 1e9,r
        a,mx,vm,pi,co,fc,zr,zm,dc=map(float,v.groups()); V.append((a,mx,vm,pi,co,fc,zr,zm,dc)); c+=zr/5+zm/30+a/20+mx/400+max(0,vm-6)+max(0,pi-3)/2+max(0,co-5)/5+fc/50+max(0,dc-10)/10
    return c/len(gait),V
if __name__=='__main__':
    base=dict(KPASSO=0,SEGUE=0,GIU=.04,ALZA=.04,WN=1,WTOR=8,WPEL=5,TAL=1,WDITA=5,LISCIO=5,MARGINE=.02,WZ=100,TD=.2,TP=.6,TD0=.8,WL=30); rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 0)
    LIM=dict(GIU=(.03,.09),ALZA=(.035,.06),WN=(.1,5),WTOR=(1,40),WPEL=(1,40),TAL=(.05,10),WDITA=(.3,30),LISCIO=(1,40),MARGINE=(.01,.06),WZ=(10,100),WL=(1,300)); m=(prova(base)[0],base); print('base %.2f'%m[0],flush=True); import time; t0=time.time(); sg=.5
    with F.ThreadPoolExecutor(4) as ex:
        while time.time()-t0<float(sys.argv[2]):
            C=[]
            for _ in range(8):
                p=dict(m[1])
                for k in LIM:
                    if rng.random()<.5: a,b=LIM[k]; p[k]=float(np.exp(np.clip(np.log(p[k])+rng.normal()*sg*np.log(b/a)*.5,np.log(a),np.log(b))))
                C.append(p)
            for p,(c,_) in zip(C,ex.map(prova,C)):
                if c<m[0]: m=(c,p); print('%.2f'%c,' '.join('%s=%.3g'%z for z in p.items()),flush=True)
            sg=max(.12,sg*.97)
    print(); [print(g,v) for g,v in zip(G,prova(m[1])[1])]
