# Joi 6.7: la rete di contesto già addestrata (dati/contesto670.b64) con il peso usato nella pagina, sul test della 6.5.2: controllo, non prova cieca. GPL-3.0.   Uso: python3 contesto_peso.py [peso]
import os, sys, base64, numpy as np; peso = float(sys.argv[1]) if len(sys.argv) > 1 else .85; D = os.path.dirname(os.path.abspath(__file__)); t = open(os.path.join(D, 'contesto670.py')).read(); __file__ = os.path.join(D, 'contesto670.py'); sys.argv = ['x', '']; exec(t[:t.index('M = [allena(s)')])
m = G(128); w = np.frombuffer(base64.b64decode(open(os.path.join(D, '..', 'dati', 'contesto670.b64')).read()), '<f4').copy(); S = m.state_dict(); p = 0
for n in ('a.weight', 'b.weight', 'g.weight_ih_l0', 'g.weight_hh_l0', 'g.bias_ih_l0', 'g.bias_hh_l0', 'o.weight', 'o.bias'): k = S[n].numel(); S[n] = torch.from_numpy(w[p:p + k]).reshape(S[n].shape); p += k
m.load_state_dict(S); m.eval()
with torch.no_grad():
    for s in ('dev', 'test'): X, Y = V[s]; z = m(X).log_softmax(-1); k = Y >= 0; k[:, 0] = False; r = z[k].numpy(); print(s, {q: insieme(r, rd[s], q) for q in (0, peso, 1)})
