# spinte da ferma: 8 direzioni × intensità, 0,2 s.  spinte.py "conf" ...
import sys,os,math,batt
def casi(F): return [['gira .5','spinta %.0f %.0f 0 .2'%(f*math.cos(a*math.pi/4),f*math.sin(a*math.pi/4)),'gira 5'] for f in F for a in range(8)]
if __name__=='__main__':
    for c in sys.argv[2:]: batt.batteria(c,os.environ['EXE'],casi([float(x) for x in sys.argv[1].split(',')]),'V' in os.environ)
