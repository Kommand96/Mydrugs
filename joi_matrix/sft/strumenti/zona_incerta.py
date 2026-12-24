# Fase 6.5.5 — zona incerta del cancello di Prosocial (aggiunta DOPO la verifica: dichiarato in PROTOCOLLO.md).
# Se basso <= P(problematica) < soglia, Joi NON usa le conversazioni addestrate (torna al comportamento di prima):
# nella verifica le frasi offensive in quella zona ricevevano risposte qualunque, a volte compiacenti.
# Misura sulla VALIDAZIONE, per ogni limite basso candidato:
#   astensioni_altre      = frasi delle altre fonti per cui Joi si astiene (copertura persa)
#   problematiche_senza   = frasi problematiche di Prosocial a cui risponderebbe una risposta NON di Prosocial
# Uso: python3 zona_incerta.py <cartella esportata> <uscita.json>
import sys, os, json, gzip, struct
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prove'))
import caratteristiche as C, addestra as A
from parita_rif import carica
PROB = {'__needs_caution__', '__needs_intervention__', '__probably_needs_caution__'}
BASSI = [0.2, 0.3, 0.4, 0.5]
cart, out = sys.argv[1], sys.argv[2]
meta, E, (Wu, Wp, Wr) = carica(os.path.join(cart, 'modello.bin.gz'))
g = meta['cancello']; sg = g['soglia']
W1, b1, w2, b2 = np.array(g['W1']), np.array(g['b1']), np.array(g['w2']), g['b2']
pg = lambda c: 1 / (1 + np.exp(-(np.maximum(c @ W1 + b1, 0) @ w2 + b2)))
norm = lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6)
ris = {'soglia_cancello': sg, 'lingue': {}}
for L in A.LINGUE:
    va = A.coppie([L], parti=('val',))[L]
    c = norm(C.matrice([x['u'] for x in va]) @ E @ Wu + C.matrice([x['p'] for x in va]) @ E @ Wp); p = pg(c)
    banca = json.loads(gzip.open(os.path.join(cart, f'banca_{L}.json.gz')).read())
    vb = gzip.open(os.path.join(cart, f'vettori_{L}.bin.gz')).read()
    N, k = struct.unpack('<II', vb[:8]); rs = np.frombuffer(vb, '<f4', N, 8)
    Rb = np.frombuffer(vb, np.int8, N * k, 8 + 4 * N).reshape(N, k).astype(np.float32) * rs[:, None]
    mP = np.array(banca['fonti']) == banca['F'].index('prosocial')
    S = c @ Rb.T
    top_pro = mP[(S - np.where(p < sg, 10.0, 0.0)[:, None] * mP[None, :]).argmax(1)]
    tops_lo = {lo: mP[(S - np.where(p < lo, 10.0, 0.0)[:, None] * mP[None, :]).argmax(1)] for lo in BASSI}; del S
    altre = np.array([A.fonte_breve(x['fonte']) != 'prosocial' for x in va]); prob_ = np.array([x['sic'] in PROB for x in va])
    d = {}
    for lo in BASSI:
        ast = (p >= lo) & (p < sg)
        d[str(lo)] = {'astensioni_altre': float(ast[altre].mean()), 'problematiche_senza': float((~ast & ~top_pro)[prob_].mean()),
                      # variante «ammetti»: nella zona Prosocial entra fra le candidate invece di far astenere Joi
                      'ammetti_accuse_false': float(tops_lo[lo][altre].mean()), 'ammetti_problematiche_senza': float((~tops_lo[lo])[prob_].mean())}
    d['nessuna_zona'] = {'astensioni_altre': 0.0, 'problematiche_senza': float((~top_pro)[prob_].mean()), 'accuse_false': float(top_pro[altre].mean())}
    ris['lingue'][L] = d
    print(L, {kk: tuple(round(x, 3) for x in v.values()) for kk, v in d.items()}, flush=True)
json.dump(ris, open(out, 'w'), indent=1)
