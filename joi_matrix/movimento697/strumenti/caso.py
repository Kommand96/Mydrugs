# prove su camminate a caso (seme fisso): caso.py <seme> <quante> "conf" ...   → quante in piedi, con intervallo, e misure medie
import sys,os,random; import batt; import concurrent.futures as F
def casi(seme,n):
    r=random.Random(seme); o=[]
    for i in range(n):
        g=r.choice([0,0,r.uniform(-.3,.3)]); L=r.uniform(.05,.33)*(1-.8*abs(g)/.3) ; o.append(['cammina %d %.3f %.3f'%(r.randint(4,8),L,g),'gira 0'])
    return o
if __name__=='__main__':
    sc=casi(int(sys.argv[1]),int(sys.argv[2]))
    for c in sys.argv[3:]: batt.batteria(c,os.environ['EXE'],sc,'V' in os.environ)
