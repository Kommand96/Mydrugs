# Parità Python/JavaScript del modulo psicologico. Uso: python3 parita_psi.py <esportato 6.5.5> <esportato psi>  (poi lancia node)
import sys, os, json, gzip, struct, random, subprocess
import numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(Q, '..', 'strumenti'), os.path.join(Q, '..', '..', 'sft', 'prove')]
import dati_psi as D; from dati_psi import C; from parita_rif import carica
c655, cp = sys.argv[1:3]; _, E, _ = carica(os.path.join(c655, 'modello.bin.gz'))
b = gzip.open(os.path.join(cp, 'modello.bin.gz')).read(); lh = struct.unpack('<I', b[:4])[0]; meta = json.loads(b[4:4 + lh]); o = (4 + lh + 3) & ~3; W = {}
for n, k in meta['pesi']: W[n] = np.frombuffer(b, '<f4', k, o); o += 4 * k
d = E.shape[1]; k = meta['k']
for n in ('Wu', 'Wp', 'Wh', 'Wr'): W[n] = W[n].reshape(d, k)
W['W1'] = W['W1'].reshape(d, -1); W['W2'] = W['W2'].reshape(W['W1'].shape[1], -1)
casi = []; rnd = random.Random(9)
for L in D.LINGUE:
    va = D.coppie(L, ('val',)); B = json.loads(gzip.open(os.path.join(cp, f'banca_{L}.json.gz')).read()); v = gzip.open(os.path.join(cp, f'vettori_{L}.bin.gz')).read()
    N = len(B['testi']); rs = np.frombuffer(v, '<f4', N, 8); R = np.frombuffer(v, np.int8, N * k, 8 + 4 * N).reshape(N, k) * rs[:, None]; te = np.array(B['temi']); fa = np.array(B['fase'])
    for x in rnd.sample(va, 60):
        H = [np.asarray(C.matrice([x[q]]) @ E)[0] for q in 'uph']; c = H[0] @ W['Wu'] + H[1] @ W['Wp'] + H[2] @ W['Wh']; c /= max(np.linalg.norm(c), 1e-6)
        z = H[0] / max(np.linalg.norm(H[0]), 1e-6); P = 1 / (1 + np.exp(-(np.maximum(z @ W['W1'] + W['b1'], 0) @ W['W2'] + W['b2'])))
        t = sum(1 << i for i in range(len(meta['temi'])) if P[i + 1] >= meta['soglie_temi'][i]); f = min(x['turno'] + 1, 12); s = R @ c; s[((te & ~t) != 0) | (fa > f)] = -9; j = int(np.argmax(s))
        casi.append({'L': L, 'u': x['u'], 'p': x['p'], 'h': x['h'], 'temi': t, 'fase': f, 'P': [float(q) for q in P], 'testo': B['testi'][j], 'cos': float(s[j])})
json.dump(casi, open('/tmp/parita_psi.json', 'w'))
sys.exit(subprocess.call(['node', os.path.join(Q, 'parita_psi.js'), c655, cp, '/tmp/parita_psi.json']))
