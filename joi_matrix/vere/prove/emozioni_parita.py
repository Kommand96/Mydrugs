# parità Python/JS del classificatore delle emozioni. Uso: python3 emozioni_parita.py scrivi && node emozioni_parita.js && python3 emozioni_parita.py confronta
import os, sys, json
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(QUI, '..', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import emozioni as M; F = '/home/user/vere/parita_emo.json'
if sys.argv[1] == 'scrivi':
    z = np.load(os.path.join(M.CART, 'emozioni.npz')); m = M.Modello(np.load(sys.argv[2] if len(sys.argv) > 2 else '/home/user/vere/modello_umane.npz')['E'], h=z['A'].shape[1]); m.p = {k: z[k] for k in m.p}; T = []
    for L in M.LG: T += [json.loads(l)['t'] for l in open(os.path.join(M.CART, L + '.jsonl'))][:60]
    json.dump({'t': T, 'p': m.prob(M.csr(T)).tolist()}, open(F, 'w'))
else:
    d = json.load(open(F)); a, b = np.array(d['p']), np.array(d['js']); z = np.load(os.path.join(M.CART, 'emozioni.npz')); print('scarto massimo', abs(a - b).max(), 'medio', abs(a - b).mean(), 'decisioni uguali', ((a >= z['alta']) == (b >= z['alta'])).all(1).mean())
