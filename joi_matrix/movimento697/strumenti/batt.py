# batteria di taratura del PMC: batt.py "nome=valore ..." ["..."]: quante prove restano in piedi, scarto, giri del risolutore, tempi
import sys,subprocess,json,concurrent.futures as F,os
NOMI='TD TP TD0 ALZA GIU KD MX MA MI KZ WF WC WP TR LARGA WN WTOR WPEL TAL WDITA DENT KPASSO BRACCIA WMANI RUL PRESA SEGUE PARIA PTERRA LISCIO MARGINE WZ WL ROTOLA PBUSTO PBASE PRECISO CERV SALVA TSALVA LSALVA'.split()
z=' 0'*14
def posa(T,**k): N='LATO AVANTI GIU BAV BLA BGI DP DA DR DG SP SA SR SG'.split(); return 'posa %g '%T+' '.join(str(k.get(n,0)) for n in N)
SC=[['cammina 8 .25 0','gira 0'],['cammina 8 .2 0','gira 0'],['cammina 8 .15 .15','gira 0'],['cammina 7 0 .3','gira 0'],['cammina 8 .3 0','gira 0'],['cammina 8 .2 -.2','gira 0'],['cammina 8 .1 0','gira 0'],['cammina 8 .25 .1','gira 0'],
 [posa(1.5,GIU=.2),'gira 2.2',posa(1.5),'gira 2.5'],[posa(1.2,DP=1.45,DA=1.3,SP=1.45,SA=1.3),'gira 2.2',posa(1.2),'gira 2'],[posa(1.,BGI=.6,BLA=.2),'gira 2',posa(1.5,BAV=.5,BGI=-.4),'gira 2',posa(1.),'gira 1.5'],[posa(1.,LATO=.06),'gira 2',posa(1.,LATO=-.06),'gira 2',posa(1.),'gira 1.5']]
def una(a):
    par,sc,exe=a; r=subprocess.run([exe],input='\n'.join(par+sc)+'\n',capture_output=True,text=True,timeout=300).stdout.strip().split('\n'); return json.loads(r[-1])
def batteria(conf,exe='/dev/shm/tmp/prova_pmc',sc=SC,mostra=False):
    par=['par %d %s'%(NOMI.index(k),v) for k,v in (c.split('=') for c in conf.split())]
    with F.ThreadPoolExecutor(4) as e: R=list(e.map(una,[(par,s,exe) for s in sc]))
    v=[r for r in R if r['piedi']]; m=lambda k:sum(r[k] for r in R)/len(R); mv=lambda k:sum(r[k] for r in v)/max(1,len(v))
    print('%-34s in piedi %d/%d %s | dcm %.0f mm errore %.2f° W %.0f | giri %.1f mediana %.1f p99 %.1f ms'%(conf,len(v),len(R),''.join('█' if r['piedi'] else '·' for r in R),mv('dcm'),mv('errore'),mv('W'),m('iter'),m('mediana'),m('p99')),flush=True)
    if mostra: [print('   ',s[0][:40],r) for s,r in zip(sc,R)]
    return R
if __name__=='__main__': exe=os.environ.get('EXE','/dev/shm/tmp/prova_pmc'); [batteria(c,exe,mostra='V' in os.environ) for c in sys.argv[1:]]
