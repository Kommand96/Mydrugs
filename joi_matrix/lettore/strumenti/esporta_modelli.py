# Porta trovatore, teste, vocabolario e lettore nel formato della pagina. GPL-3.0.  Uso: python3 esporta_modelli.py [trovatore <pt>] [teste <npz>] [tipi <npz>] [gettoni] [lettore <pt>] [lettoreg <pt>] [confronti]
import os, sys, json, gzip, pickle
import numpy as np, torch
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', 'motore')] + [os.path.join(QUI, '..', '..', x, 'strumenti') for x in ('vere', 'sft', 'sapere')]
import mini; from esporta_fatti import testa, allinea; from testi import V
P = os.path.join(V, 'pagina'); scrivi = lambda n, b: (open(os.path.join(P, n), 'wb').write(gzip.compress(b, 9, mtime=0)), print(n, round(os.path.getsize(os.path.join(P, n)) / 1e6, 2), 'MB'))
def larghezze(pt):
    """il lettore grande ha poche componenti enormi: quanto è larga ognuna si misura su 180 brani di addestramento"""
    import random; from addestra_lettore import Lettore, Dati, tok
    m = Lettore(os.path.join(V, 'base768')); m.load_state_dict(torch.load(pt, weights_only=True)); m.eval(); D = Dati(tok()); g = random.Random(5); U = [x for x in pickle.load(open(os.path.join(V, 'fase2.pkl'), 'rb')) if x['p'] == 'train']
    return mini.ampiezze(m, [D.codifica(x['q'], p[0], p[1], [])[0] for x in g.sample(U, 60) for p in g.sample(x['pp'], min(3, len(x['pp'])))])
a = sys.argv[1:]
while a:
    c = a.pop(0)
    if c == 'trovatore':
        w = {k: v.float().numpy() for k, v in torch.load(a.pop(0), weights_only=True).items()}; f = os.path.join(V, 'trovatore.bin'); mini.scrivi({k[2:]: v for k, v in w.items() if k[:2] == 'b.'}, f, 6, 12, w['v.weight']); scrivi('trovatore.bin.gz', open(f, 'rb').read())
    elif c in ('lettore', 'lettoreg'):
        pt = a.pop(0); w = {k: v.float().numpy() for k, v in torch.load(pt, weights_only=True).items()}; f = os.path.join(V, c + '.bin'); mini.scrivi({k[2:]: v for k, v in w.items() if k[:2] == 'b.'}, f, 12, 12, np.concatenate([w['span.weight'], w['si.weight']]), np.concatenate([w['span.bias'], w['si.bias']]), larghezze(pt) if c == 'lettoreg' else None); scrivi(c + '.bin.gz', open(f, 'rb').read())
    elif c == 'teste':
        z = np.load(a.pop(0)); n = len(z['rel']); scrivi('teste.bin.gz', testa({'rel': [int(x) for x in z['rel']], 'n': n, 'd': z['w1'].shape[1], 'h': z['w1'].shape[0]}) + allinea([z[k].astype('<f4') for k in ('mu', 'sd', 'w1', 'b1', 'w2', 'b2')]))
    elif c == 'tipi':
        z = np.load(a.pop(0)); scrivi('tipi.bin.gz', testa({'rel': [int(x) for x in z['rel']], 'n': len(z['rel']), 'd': z['w1'].shape[1], 'h': z['w1'].shape[0]}) + allinea([z[k].astype('<f4') for k in ('mu', 'sd', 'w1', 'b1', 'w2', 'b2')]))
    elif c == 'gettoni':
        v = json.load(open(os.path.join(V, 'base', 'tokenizer.json')))['model']['vocab']; scrivi('gettoni.json.gz', json.dumps({'voci': '\n'.join(x[0] for x in v), 'punti': [round(float(np.float32(x[1])), 6) for x in v]}, ensure_ascii=False).encode())
