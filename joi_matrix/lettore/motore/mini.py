# Porta un modello torch nel formato di mini.c e lo fa girare in nativo (stesse somme intere della pagina). GPL-3.0.
import os, ctypes, struct, threading
import numpy as np
from concurrent.futures import ThreadPoolExecutor
V = os.environ.get('JOI_V659', '/home/user/v659'); ALFA = float(os.environ.get('JOI_ALFA', .5))
def scrivi(sd, uscita, strati, teste, testa_w, testa_b=None, ampi=None):
    """sd: pesi di BertModel (numpy); testa_w [nu][d]; ampi: per ogni strato lineare, nell'ordine del motore, il massimo di ogni componente in ingresso (vedi ampiezze): allora si scrivono le scale per componente"""
    ampi = list(ampi) if ampi is not None else None
    b = bytearray(); d = sd['embeddings.word_embeddings.weight'].shape[1]; ff = sd['encoder.layer.0.intermediate.dense.weight'].shape[0]; nu = (testa_w.shape[0] + 3) & ~3; tw = np.zeros((nu, d), np.float32); tw[:len(testa_w)] = testa_w; tb = np.zeros(nu, np.float32)
    if testa_b is not None: tb[:len(testa_b)] = testa_b
    e = sd['embeddings.word_embeddings.weight']; pos = sd['embeddings.position_embeddings.weight'][:512]; ty = sd['embeddings.token_type_embeddings.weight']; b += struct.pack('<16i', 0x494e494d, len(e), d, strati, teste, ff, len(pos), len(ty), nu, int(ampi is not None), *([0] * 6))
    def m(a): x = a.tobytes(); b.extend(x + b'\0' * (-len(x) % 64))
    def q(w):                                                             # 8 bit simmetrici per riga
        s = np.maximum(np.abs(w).max(1) / 127, 1e-12).astype(np.float32); return np.clip(np.rint(w / s[:, None]), -127, 127).astype(np.int8), s
    def lin(w, bb):
        c = None
        if ampi is not None:                                              # metà del divario alle attivazioni, metà ai pesi
            a = np.maximum(ampi.pop(0), 1e-4); p = np.maximum(np.abs(w / np.maximum(np.abs(w).max(1, keepdims=True), 1e-9)).max(0), 1e-4); c = p ** (1 - ALFA) / a ** ALFA; c = (c / np.exp(np.log(c).mean())).astype(np.float32); w = w / c
        i, s = q(w); m(i); m(s); m(bb.astype(np.float32)); m(i.astype(np.int32).sum(1).astype(np.int32))
        if c is not None: m(c)
    i, s = q(e); m(i); m(s); m(pos.astype(np.float32)); m(ty.astype(np.float32)); m(sd['embeddings.LayerNorm.weight'].astype(np.float32)); m(sd['embeddings.LayerNorm.bias'].astype(np.float32))
    for l in range(strati):
        g = lambda k: sd[f'encoder.layer.{l}.{k}']; lin(np.concatenate([g(f'attention.self.{x}.weight') for x in ('query', 'key', 'value')]), np.concatenate([g(f'attention.self.{x}.bias') for x in ('query', 'key', 'value')])); lin(g('attention.output.dense.weight'), g('attention.output.dense.bias')); m(g('attention.output.LayerNorm.weight').astype(np.float32)); m(g('attention.output.LayerNorm.bias').astype(np.float32)); lin(g('intermediate.dense.weight'), g('intermediate.dense.bias')); lin(g('output.dense.weight'), g('output.dense.bias')); m(g('output.LayerNorm.weight').astype(np.float32)); m(g('output.LayerNorm.bias').astype(np.float32))
    lin(tw, tb); open(uscita, 'wb').write(b); return len(b)
def ampiezze(modello, testi):
    """il massimo valore assoluto di ogni componente all'ingresso di ogni strato lineare, sui testi dati (modello: Lettore di addestra_lettore)"""
    import torch
    M, ganci = [], []
    def segna(x): k = len(M); M.append(None); ganci.append(x.register_forward_pre_hook(lambda _, a: M.__setitem__(k, a[0].abs().flatten(0, -2).amax(0) if M[k] is None else torch.maximum(M[k], a[0].abs().flatten(0, -2).amax(0)))))
    for s in modello.b.encoder.layer: segna(s.attention.self.query); segna(s.attention.output.dense); segna(s.intermediate.dense); segna(s.output.dense)
    segna(modello.span)
    with torch.no_grad():
        for t in testi: i = torch.tensor([t]); modello(i, torch.ones_like(i), torch.zeros_like(i))
    for g in ganci: g.remove()
    return [x.float().numpy() for x in M]
class Mini:
    def __init__(s, file, fili=4, massimo=256):
        s.l = ctypes.CDLL(os.path.join(V, 'libmini.so')); s.l.crea.restype = ctypes.c_void_p; s.l.crea.argtypes = [ctypes.c_void_p, ctypes.c_int]; s.l.corri.restype = ctypes.POINTER(ctypes.c_float); s.l.corri.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]; s.l.nascosto.restype = ctypes.POINTER(ctypes.c_float); s.l.nascosto.argtypes = [ctypes.c_void_p]; s.d = 384
        r = np.fromfile(file, np.uint8); s.dati = np.empty(len(r) + 64, np.uint8); o = -s.dati.ctypes.data % 64; s.dati = s.dati[o:o + len(r)]; s.dati[:] = r; s.nu = int(np.frombuffer(r[:64].tobytes(), np.int32)[8]); s.c = [s.l.crea(s.dati.ctypes.data, massimo) for _ in range(fili)]; s.lib = list(s.c); s.k = threading.Semaphore(fili); s.ex = ThreadPoolExecutor(fili); s.mx = massimo
    def uno(s, ids, media=0):
        a = np.asarray(ids, np.int32)[:s.mx]; s.k.acquire(); c = s.lib.pop()
        try: p = s.l.corri(c, a.ctypes.data, None, len(a), media); return np.ctypeslib.as_array(p, (1 if media else len(a), s.nu)).copy()
        finally: s.lib.append(c); s.k.release()
    def medio(s, ids):
        """vettore di ricerca e media dei gettoni"""
        a = np.asarray(ids, np.int32)[:s.mx]; s.k.acquire(); c = s.lib.pop()
        try: p = s.l.corri(c, a.ctypes.data, None, len(a), 1); return np.ctypeslib.as_array(p, (s.nu,)).copy(), np.ctypeslib.as_array(s.l.nascosto(c), (s.d,)).copy()
        finally: s.lib.append(c); s.k.release()
    def tanti(s, X, media=0): return list(s.ex.map(lambda x: s.uno(x, media), X))
def da_torch(m): return {k: v.detach().float().numpy() for k, v in m.items()}
