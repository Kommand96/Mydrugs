# Legge i pesi quantizzati della pagina: (meta, W, teste, E). E è None nel modo A (si usano i vettori della 6.5.5).
import os, json, gzip, struct
import numpy as np
def leggi(p):
    b = gzip.open(os.path.join(p, 'modello.bin.gz')).read(); lh = struct.unpack('<I', b[:4])[0]; meta = json.loads(b[4:4 + lh]); o = (4 + lh + 3) & ~3; W = {}
    for n, k in meta['pesi']: W[n] = np.frombuffer(b, '<f4', k, o); o += 4 * k
    for n in ('Wu', 'Wp', 'Wh', 'Wr'): W[n] = W[n].reshape(-1, meta['k'])
    D, nT = meta['D'], len(W['tb']); T = np.frombuffer(b, np.int8, D * nT, o).reshape(D, nT).astype(np.float32) * W['ts']; o += D * nT; E = None
    if meta['dE']: d = meta['dE']; q = np.frombuffer(b, np.int8, D * d, o).reshape(D, d); o += D * d; E = q.astype(np.float32) * np.frombuffer(b, '<f4', D, o)[:, None]
    return meta, W, T, E
