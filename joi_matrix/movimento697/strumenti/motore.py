# il motore di Joi da Python (nativo), passo per passo
import ctypes as C, numpy as np
P=C.c_void_p; D=np.ctypeslib.ndpointer(np.float64,flags='C')
L=C.CDLL('/dev/shm/tmp/libjoi.so'); L.jx_crea.restype=P; L.jx_crea.argtypes=[C.c_char_p]*2; L.jx_avvia.argtypes=[P,D,C.c_double]; L.jx_passo.argtypes=[P,D,D,D,D,P]; L.jx_forze.argtypes=[P,D]; L.jx_promesse.argtypes=[D]; L.jx_leggi.argtypes=[P,D,D,D,D]; L.jx_energia.argtypes=[P,D]; L.jx_forza.argtypes=[P]+[C.c_double]*3; L.jx_esito.argtypes=[P,D]; L.jx_rif.argtypes=[P,D,D]; L.jx_par.argtypes=[P]; L.jx_par.restype=C.POINTER(C.c_double)
class Motore:
    def __init__(s,D='/dev/shm/corpo_dati/'):
        s.x=L.jx_crea((D+'joi_cmc.mjb').encode(),(D+'parametri.bin').encode()); s.q=np.zeros(129); s.qd=np.zeros(128); s.com=np.zeros(6); s.car=np.zeros(2); s.par=L.jx_par(s.x)
    def avvia(s,q,durata): L.jx_avvia(s.x,np.ascontiguousarray(q),durata); s.leggi()
    def passo(s,q,qd,qa,forza=None,wf=(0,0,0),momento=None,wm=(0,0,0),carico=None,wc=0.,pressione=None,wp=0.,peso=None):
        o=np.zeros(20)
        for a,b,v in ((0,3,forza),(3,6,momento),(6,8,carico),(8,12,pressione),(12,15,wf),(15,18,wm)):
            if v is not None: o[a:b]=v
        o[18]=wc; o[19]=wp; s.peso=None if peso is None else np.ascontiguousarray(peso,float)
        v=L.jx_passo(s.x,np.ascontiguousarray(q),np.ascontiguousarray(qd),np.ascontiguousarray(qa),o,None if peso is None else s.peso.ctypes.data); s.leggi(); return v
    def forze(s): f=np.zeros(10); L.jx_forze(s.x,f); return f
    def promesse(s): f=np.zeros(24); L.jx_promesse(f); return f[:12],f[12:]
    def leggi(s): L.jx_leggi(s.x,s.q,s.qd,s.com,s.car)
    def energia(s): u=np.zeros(32); L.jx_energia(s.x,u); return u
    def esito(s): u=np.zeros(8); L.jx_esito(s.x,u); return u
