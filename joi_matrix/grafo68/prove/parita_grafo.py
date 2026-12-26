# Joi 6.8 — la rete del grafo in Python e nella pagina danno gli stessi numeri? 1) python3 parita_grafo.py cartella_righe righe1.pt,righe2.pt lingua uscita.json   2) node parita_grafo.js grafo.bin.gz cartella_righe lingua uscita.json. GPL-3.0.
import sys, json, os; U, MM, L, OUT = sys.argv[1:5]; os.environ['LL'] = L; sys.argv = ['x', U, 'x']; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'strumenti')); import righe_modello as K, torch
o = {}
for d in ('cm', 'sg'):
    X = K.leggi(d, 'dev'); n = min(400, len(X[0])); PP = NN = None
    for f in MM.split(','):
        S = torch.load(f, weights_only=False); M = K.Rete(len(S['P']) + 1, len(S['T']) + 1); M.load_state_dict(S['M']); M.eval(); D = K.prepara(X, S['P'], S['T'], S['st'])
        with torch.no_grad(): ix = torch.arange(n); y, n0, g, r = M(D, ix); tot = torch.logaddexp(K.lse(y, g, n), n0); p = torch.exp(y - tot[g]); q = torch.exp(n0 - tot); PP = p if PP is None else PP + p; NN = q if NN is None else NN + q
    k = len(MM.split(',')); PP /= k; NN /= k
    for i in range(n): m = g == i; j = int(PP[m].argmax()); rr = X[1][r[m][j]]; o[d + X[2][i]['id']] = [int(X[2][i]['E'][rr['s']][0]), int(rr['p']), round(float(PP[m].max()), 5), round(float(NN[i]), 5)]
json.dump(o, open(OUT, 'w')); print(len(o))
