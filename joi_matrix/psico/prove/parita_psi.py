# Parità Python/JavaScript del modulo psicologico. Uso: python3 parita_psi.py <esportato 6.5.5> <esportato psi>  (poi lancia node)
import sys, os, json, gzip, struct, random, subprocess, tempfile
import numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(Q, '..', 'strumenti'), os.path.join(Q, '..', '..', 'sft', 'prove')]
import dati_psi as D; from dati_psi import C; from parita_rif import carica; from leggi_psi import leggi
c655, cp = sys.argv[1:3]; _, E, _ = carica(os.path.join(c655, 'modello.bin.gz'))
meta, W, T8, Ep = leggi(cp); k = meta['k']; E = E if Ep is None else Ep
TMP = os.path.join(tempfile.mkdtemp(), 'parita_psi.json'); casi = []; rnd = random.Random(9)
for L in D.lingue_pronte():
    va = D.coppie(L, ('val',)); B = json.loads(gzip.open(os.path.join(cp, f'banca_{L}.json.gz')).read()); v = gzip.open(os.path.join(cp, f'vettori_{L}.bin.gz')).read()
    N = len(B['testi']); rs = np.frombuffer(v, '<f4', N, 8); R = np.frombuffer(v, np.int8, N * k, 8 + 4 * N).reshape(N, k) * rs[:, None]; te = np.array(B['temi']); fa = np.array(B['fase'])
    for x in rnd.sample(va, 60):
        H = [np.asarray(C.matrice([x[q]]) @ E)[0] for q in 'uph']; c = H[0] @ W['Wu'] + H[1] @ W['Wp'] + H[2] @ W['Wh']; c /= max(np.linalg.norm(c), 1e-6)
        P = 1 / (1 + np.exp(-(np.asarray(C.matrice([x['u']]) @ T8)[0] + W['tb'])))
        t = sum(1 << i for i in range(len(meta['temi'])) if P[i + 1] >= meta['soglie_temi'][i]); f = min(x['turno'] + 1, 12); s = R @ c; s[((te & ~t) != 0) | (fa > f)] = -9; j = int(np.argmax(s))
        casi.append({'L': L, 'u': x['u'], 'p': x['p'], 'h': x['h'], 'temi': t, 'fase': f, 'P': [float(q) for q in P], 'testo': B['testi'][j], 'cos': float(s[j])})
json.dump(casi, open(TMP, 'w'))
sys.exit(subprocess.call(['node', os.path.join(Q, 'parita_psi.js'), c655, cp, TMP]))
