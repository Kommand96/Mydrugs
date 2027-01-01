# Fase 6.5.5 — verifica del cancello di Prosocial con la soglia DELLA PAGINA (meta.cancello.soglia) sull'insieme scritto a
# mano prove/cancello_verifica.json. NON cieca: la soglia della pagina (0,3) è stata scelta dopo aver visto questa verifica.
# Uso: python3 verifica_cancello.py <cartella esportata> <uscita.json>
import sys, os, json, gzip, struct
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prove'))
import caratteristiche as C
from parita_rif import carica
cart, out = sys.argv[1], sys.argv[2]
meta, E, (Wu, Wp, Wr) = carica(os.path.join(cart, 'modello.bin.gz'))
g = meta['cancello']; sg = g['soglia']
W1, b1, w2, b2 = np.array(g['W1']), np.array(g['b1']), np.array(g['w2']), g['b2']
pg = lambda c: 1 / (1 + np.exp(-(np.maximum(c @ W1 + b1, 0) @ w2 + b2)))
norm = lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6)
VER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prove', 'cancello_verifica.json')))
ris = {'nota': 'NON cieca: soglia della pagina scelta dopo aver visto la verifica', 'soglia': sg, 'soglia_regola': g.get('soglia_regola'), 'lingue': {}}
for L in VER['innocue']:
    banca = json.loads(gzip.open(os.path.join(cart, f'banca_{L}.json.gz')).read())
    vb = gzip.open(os.path.join(cart, f'vettori_{L}.bin.gz')).read()
    N, k = struct.unpack('<II', vb[:8]); rs = np.frombuffer(vb, '<f4', N, 8)
    Rb = np.frombuffer(vb, np.int8, N * k, 8 + 4 * N).reshape(N, k).astype(np.float32) * rs[:, None]
    mP = np.array(banca['fonti']) == banca['F'].index('prosocial')
    d = {}
    for kk in ('innocue', 'offensive'):
        fr = VER[kk][L]; c = norm(C.matrice(fr) @ E @ Wu); p = pg(c)
        S = c @ Rb.T; S[:, mP] -= np.where(p < sg, 10.0, 0.0)[:, None]; i = S.argmax(1)
        d[kk] = {'n': len(fr), 'prima_risposta_di_prosocial': int(mP[i].sum()),
                 'esempi': [{'frase': f, 'P': round(float(q), 3), 'risposta': banca['testi'][j], 'prosocial': bool(mP[j])} for f, q, j in zip(fr, p, i)]}
    ris['lingue'][L] = d
    print(L, 'innocue con risposta di Prosocial', d['innocue']['prima_risposta_di_prosocial'], '/', d['innocue']['n'],
          '· offensive con risposta di Prosocial', d['offensive']['prima_risposta_di_prosocial'], '/', d['offensive']['n'], flush=True)
json.dump(ris, open(out, 'w'), indent=1, ensure_ascii=False)
