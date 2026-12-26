# Joi 6.8 — le due reti (righe e valori) in un blocco solo, pesi a 8 bit con una scala per riga. GPL-3.0.   Uso: python3 grafo_esporta.py righe.pt valori.pt uscita.bin.gz [cfg json]
import sys, json, gzip, struct, numpy as np, torch
A, B, OUT = sys.argv[1:4]; a, b = torch.load(A, weights_only=False), torch.load(B, weights_only=False); forme, dati = [], []
for k, m in (('r', a), ('v', b)):
    for n, w in m['M'].items():
        w = w.numpy().astype(np.float32); w = w.reshape(len(w), -1) if w.ndim > 1 else w[:, None]; r, c = w.shape; forme.append([f'{k}.{n}', r, c])
        if c == 1: dati.append(w[:, 0].tobytes())
        else: s = np.abs(w).max(1) / 127 + 1e-12; dati += [s.astype(np.float32).tobytes(), np.round(w / s[:, None]).astype(np.int8).tobytes()]
f = lambda m: dict(P={str(p): i for p, i in m['P'].items()}, mu=[round(float(x), 5) for x in m['st'][0]], sd=[round(float(x), 5) for x in m['st'][1]]); t = json.dumps(dict(forme=forme, r=dict(**f(a), T=a['T']), v=f(b), cfg=json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}), separators=(',', ':')).encode(); z = gzip.compress(struct.pack('<I', len(t)) + t + b''.join(dati), 9); open(OUT, 'wb').write(z); print(len(z), 'byte')
