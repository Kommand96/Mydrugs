# Joi 6.9.2 — il vettore della frase del trovatore 6.5.9 (384 numeri), quello che la pagina calcola già a ogni messaggio. Qui in torch, a gruppi. GPL-3.0.
import sys, os, unicodedata, time, numpy as np, torch
L = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lettore', 'strumenti'); sys.path.insert(0, L)
from addestra_trovatore import Trovatore, Cod, impacchetta
_m = _c = None
def frasi(T, gruppo=256, voce=False):
    global _m, _c
    if _m is None: _c = Cod(); _m = Trovatore(da=False); _m.load_state_dict(torch.load('/home/user/v659/trovatore.pt', weights_only=True)); _m.eval(); torch.set_num_threads(4)
    t0 = time.time(); u = {}; [u.setdefault(t, len(u)) for t in T]; X = [_c.d(t) for t in u]; X = [x if len(x) <= 42 else x[:41] + x[-1:] for x in X]; o = np.zeros((len(X), 384), np.float32); ix = sorted(range(len(X)), key=lambda i: len(X[i]))
    with torch.no_grad(), torch.autocast('cpu', torch.bfloat16):
        for k in range(0, len(ix), gruppo): i = ix[k:k + gruppo]; ids, ma = impacchetta([X[j] for j in i]); h = _m.b(input_ids=ids, attention_mask=ma).last_hidden_state.float(); o[i] = ((h * ma[..., None]).sum(1) / ma.sum(1, keepdim=True)).numpy()
    if voce: print('vettori', len(X), round(time.time() - t0), 's', flush=True)
    return o[[u[t] for t in T]]
