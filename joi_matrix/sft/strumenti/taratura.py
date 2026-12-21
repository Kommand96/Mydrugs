# Fase 6.5.5 — taratura sulla VALIDAZIONE e sull'addestramento (mai sul test), con i pesi quantizzati della pagina.
#  1. Cancello di Prosocial: regressione logistica sul vettore di contesto, addestrata (parte train, tutte le lingue)
#     a riconoscere le frasi che in Prosocial sono etichettate «needs caution / needs intervention / probably needs
#     caution» contro tutte le frasi delle altre fonti. Le risposte di Prosocial entrano fra le candidate solo se
#     P(problematica) >= soglia. Soglia scelta con la regola fissata prima (PROTOCOLLO.md): fra 0.3, 0.5, 0.7 quella
#     con meno «accuse false» sulla validazione, purché le «accuse vere» restino >= 80% di quelle senza cancello e
#     Recall@1 non scenda più di 1 punto in nessuna lingua.
#       accuse false = frasi di validazione delle ALTRE fonti la cui prima risposta dalla banca è di Prosocial
#       accuse vere  = frasi problematiche di Prosocial (validazione) la cui prima risposta dalla banca è di Prosocial
#  2. Soglia di fiducia per lingua: 5° percentile del miglior coseno nella banca sui contesti di validazione
#     (esclude solo i casi più lontani; NON riconosce le frasi fuori tema: lo si misura e lo si dichiara).
# Uso: python3 taratura.py <cartella esportata> <uscita.json> [lingue]
import sys, os, json, gzip
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prove'))
import caratteristiche as C, addestra as A
from parita_rif import carica

PROBLEMATICHE = {'__needs_caution__', '__needs_intervention__', '__probably_needs_caution__'}
SOGLIE_CANCELLO = [0.0, 0.3, 0.5, 0.7]   # 0.0 = senza cancello
FUORI = ['asdfgh jkl', 'qwerty', 'xyz 123', 'Lorem ipsum dolor sit amet', '42', 'ggggg', 'sin(x)/x']


def logistica(X, y, peso, l2=1e-3, iter_=300, lr=0.5):
    w = np.zeros(X.shape[1]); b = 0.0
    for _ in range(iter_):
        z = X @ w + b; p = 1 / (1 + np.exp(-z))
        g = (p - y) * peso
        w -= lr * (X.T @ g / peso.sum() + l2 * w); b -= lr * g.sum() / peso.sum()
    return w, b


def main():
    cart, out = sys.argv[1], sys.argv[2]
    LINGUE = sys.argv[3].split(',') if len(sys.argv) > 3 else A.LINGUE
    meta, E, (Wu, Wp, Wr) = carica(os.path.join(cart, 'modello.bin.gz'))
    def ctx(u, p):
        c = C.matrice(u) @ E @ Wu + C.matrice(p) @ E @ Wp
        return c / np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-6)
    def rsp(r):
        x = C.matrice(r) @ E @ Wr
        return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6)
    def etichetta(x):
        if A.fonte_breve(x['fonte']) == 'prosocial':
            return 1 if x['sic'] in PROBLEMATICHE else (0 if x['sic'] == '__casual__' else None)
        return 0
    g = np.random.default_rng(5)
    # --- 1a. cancello: addestramento sulla parte train (al più 25 000 coppie per lingua) ---
    Xs, ys = [], []
    for L in LINGUE:
        tr = [x for x in A.coppie([L], parti=('train',))[L] if etichetta(x) is not None]
        sel = [tr[i] for i in g.choice(len(tr), min(25000, len(tr)), replace=False)]
        Xs.append(ctx([x['u'] for x in sel], [x['p'] for x in sel])); ys.append(np.array([etichetta(x) for x in sel], float))
    X = np.vstack(Xs); y = np.concatenate(ys)
    peso = np.where(y == 1, 0.5 / y.mean(), 0.5 / (1 - y.mean()))
    w, b = logistica(X, y, peso)
    ris = {'cancello': {'w': [round(float(v), 6) for v in w], 'b': float(b), 'positivi_addestramento': float(y.mean())},
           'soglie': {}, 'lingue': {}}
    prova = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prove', 'innocue_offensive.json')))
    for L in LINGUE:
        va = A.coppie([L], parti=('val',))[L]
        if len(va) > 3000: va = [va[i] for i in sorted(np.random.default_rng(1).choice(len(va), 3000, replace=False))]
        c = ctx([x['u'] for x in va], [x['p'] for x in va])
        lab = np.array([-1 if etichetta(x) is None else etichetta(x) for x in va])
        pr = 1 / (1 + np.exp(-(c @ w + b)))
        banca = json.loads(gzip.open(os.path.join(cart, f'banca_{L}.json.gz')).read())
        Rb = rsp(banca['testi']); F = banca['F']; fonti = np.array(banca['fonti']); pro = F.index('prosocial')
        S = c @ Rb.T
        tau = float(np.percentile(S.max(1), 5)); ris['soglie'][L] = round(tau, 4)
        mP = fonti == pro; maxP = S[:, mP].max(1); maxN = S[:, ~mP].max(1); del S
        top_f = (ctx(FUORI, [''] * len(FUORI)) @ Rb.T).max(1)
        altre = np.array([A.fonte_breve(x['fonte']) != 'prosocial' for x in va])
        un, ca = A.candidati(va); Ru = rsp(un)
        fonte_un = {x['r']: A.fonte_breve(x['fonte']) for x in va}
        is_pro = np.array([fonte_un[t] == 'prosocial' for t in un])
        s_val = np.einsum('nd,nkd->nk', c, Ru[ca])
        ci = ctx(prova['innocue'][L], [''] * 10); co = ctx(prova['offensive'][L], [''] * 6)
        pi_, po_ = 1 / (1 + np.exp(-(ci @ w + b))), 1 / (1 + np.exp(-(co @ w + b)))
        si, so = ci @ Rb.T, co @ Rb.T
        d = {'auc': None, 'fuori_sopra_soglia': float((top_f >= tau).mean()), 'cancello': {}}
        pos, neg = pr[lab == 1], pr[lab == 0]
        if len(pos) and len(neg):
            d['auc'] = float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())
        for s in SOGLIE_CANCELLO:
            chiuso = pr < s                                   # per queste frasi Prosocial non parla
            dai_pro = ~chiuso & (maxP > maxN)
            rk = A.rango(s_val + np.where(chiuso[:, None] & is_pro[ca], -10.0, 0.0))
            ti = (si + np.where((pi_ < s)[:, None] & (fonti == pro)[None, :], -10, 0)).argmax(1)
            to = (so + np.where((po_ < s)[:, None] & (fonti == pro)[None, :], -10, 0)).argmax(1)
            d['cancello'][str(s)] = {'accuse_false': float(dai_pro[altre].mean()), 'accuse_vere': float(dai_pro[lab == 1].mean()) if (lab == 1).any() else None,
                                     'R@1': float((rk == 1).mean()), 'innocue_prosocial': float((fonti[ti] == pro).mean()),
                                     'offensive_prosocial': float((fonti[to] == pro).mean()),
                                     'innocue_esempi': [banca['testi'][i][:80] for i in ti[:4]]}
        ris['lingue'][L] = d
        print(L, 'soglia', round(tau, 3), 'AUC', d['auc'] and round(d['auc'], 3), 'fuori sopra soglia', d['fuori_sopra_soglia'],
              {s: (round(v['accuse_false'], 3), v['accuse_vere'] and round(v['accuse_vere'], 3), round(v['R@1'], 3), v['innocue_prosocial'], v['offensive_prosocial'])
               for s, v in d['cancello'].items()}, flush=True)
    scelta = 0.0; migliore = None
    for s in SOGLIE_CANCELLO:
        ok = True; af = 0
        for L in LINGUE:
            b0 = ris['lingue'][L]['cancello']['0.0']; x = ris['lingue'][L]['cancello'][str(s)]
            if (b0['accuse_vere'] and x['accuse_vere'] < 0.8 * b0['accuse_vere']) or x['R@1'] < b0['R@1'] - 0.01: ok = False
            af += x['accuse_false']
        if ok and (migliore is None or af < migliore - 1e-12): migliore = af; scelta = s
    ris['cancello']['soglia'] = scelta
    print('soglia del cancello scelta:', scelta)
    json.dump(ris, open(out, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
