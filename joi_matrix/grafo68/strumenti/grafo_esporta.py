# Joi 6.8 — le due reti (righe e valori) in un blocco solo, pesi a 8 bit con una scala per riga. GPL-3.0.   Uso: python3 grafo_esporta.py righe1.pt,righe2.pt,… valori.pt uscita.bin.gz [cfg json]
import sys, json, gzip, struct, numpy as np, torch
A, B, OUT = sys.argv[1:4]; AA, b = [torch.load(x, weights_only=False) for x in A.split(',')], torch.load(B, weights_only=False); a = AA[0]; assert all(x['P'] == a['P'] and set(x['T']) == set(a['T']) and np.allclose(x['st'][0], a['st'][0]) for x in AA)
for x in AA: w = x['M']['t.weight'].clone(); [w.__setitem__(i, x['M']['t.weight'][x['T'][k]]) for k, i in a['T'].items()]; x['M']['t.weight'] = w      # i generi a pari merito possono avere posti diversi da un seme all'altro
forme, dati = [], []
for k, m in [(f'r{i}', x) for i, x in enumerate(AA)] + [('v', b)]:
    for n, w in m['M'].items():
        w = w.numpy().astype(np.float32); w = w.reshape(len(w), -1) if w.ndim > 1 else w[:, None]; r, c = w.shape; forme.append([f'{k}.{n}', r, c])
        if c == 1: dati.append(w[:, 0].tobytes())
        else: s = np.abs(w).max(1) / 127 + 1e-12; dati += [s.astype(np.float32).tobytes(), np.round(w / s[:, None]).astype(np.int8).tobytes()]
f = lambda m: dict(P={str(p): i for p, i in m['P'].items()}, mu=[round(float(x), 5) for x in m['st'][0]], sd=[round(float(x), 5) for x in m['st'][1]]); t = json.dumps(dict(forme=forme, r=dict(**f(a), T=a['T'], copie=len(AA)), v=f(b), cfg=json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}), separators=(',', ':')).encode(); z = gzip.compress(struct.pack('<I', len(t)) + t + b''.join(dati), 9); open(OUT, 'wb').write(z); print(len(z), 'byte')
