# Fase 6.5.5 — valutazione FINALE sul test (una volta sola, con il modello scelto sulla validazione). PROTOCOLLO.md.
# Pesi quantizzati della pagina (cartella esportata). Per lingua e per fonte: modello (battuta precedente vera, assente,
# estranea), base di Joi (copertura di parole con IDF), caso. Uso: python3 valuta_test.py <cartella esportata> <uscita.json>
import sys, os, json, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prove'))
import caratteristiche as C, addestra as A
from parita_rif import carica


def main():
    cart, out = sys.argv[1], sys.argv[2]
    meta, E, (Wu, Wp, Wr) = carica(os.path.join(cart, 'modello.bin.gz'))
    def norm(x): return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6)
    ris = {'nota': 'test tradotto a macchina per le lingue diverse dall\'inglese; 100 candidate (1 vera + 99 a caso, seme 6551)', 'lingue': {}}
    for L in A.LINGUE:
        te = A.coppie([L], parti=('test',))[L]
        tr = A.coppie([L], parti=('train',))[L]
        un, ca = A.candidati(te)
        R = norm(C.matrice(un) @ E @ Wr)
        Hu = C.matrice([x['u'] for x in te]) @ E @ Wu
        Xp = C.matrice([x['p'] for x in te])
        modi = {'vera': Xp, 'nessuna': C.matrice([''] * len(te)), 'estranea': Xp[np.random.default_rng(77).permutation(len(te))]}
        d = {'n': len(te)}
        for nome, X in modi.items():
            c = norm(Hu + X @ E @ Wp)
            d['modello_' + nome] = A.riassunto(A.rango(np.einsum('nd,nkd->nk', c, R[ca])), te)
        corpus = list({x['r'] for x in tr})
        d['base_joi'] = A.riassunto(A.valuta_base(te, un, ca, corpus), te)
        d['caso'] = {'R@1': 0.01, 'R@5': 0.05, 'MRR': float(np.mean([1 / k for k in range(1, 101)]))}
        ris['lingue'][L] = d
        print(L, 'n', len(te), 'R@1 modello', round(d['modello_vera']['tutte']['R@1'], 3), 'senza prec', round(d['modello_nessuna']['tutte']['R@1'], 3),
              'estranea', round(d['modello_estranea']['tutte']['R@1'], 3), 'base', round(d['base_joi']['tutte']['R@1'], 3), flush=True)
    json.dump(ris, open(out, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
