# Fase 6.5.5 — taratura sulla VALIDAZIONE e sull'addestramento (mai sul test), con i pesi quantizzati della pagina.
#  1. Cancello di Prosocial: piccola rete (vettore di contesto 192 -> 64 ReLU -> 1) addestrata su TUTTI i contesti di
#     addestramento delle sette lingue a riconoscere le frasi che in Prosocial sono etichettate «needs caution / needs
#     intervention / probably needs caution» contro le frasi delle altre fonti (e le «casual» di Prosocial).
#     Nei dati quasi ogni frase con «joke/funny» è offensiva, così «raccontami una barzelletta» sembrava problematica:
#     si aggiungono come negativi le richieste innocenti scritte a mano di dati/cancello_innocue.json, ripetute R volte.
#     R fra 0 / 30 / 100 con la regola (fissata prima di guardare la verifica): meno frasi innocenti di taratura
#     (prove/innocue_offensive.json) con P >= 0,5, purché le offensive di taratura con P >= 0,5 restino >= 80% e l'AUC
#     media di validazione non scenda più di 0,002 rispetto a R = 0.
#     Le risposte di Prosocial entrano fra le candidate solo se P(problematica) >= soglia. Soglia fra 0.3, 0.5, 0.7 con
#     la regola di PROTOCOLLO.md: meno «accuse false» sulla validazione, purché le «accuse vere» restino >= 80% di
#     quelle senza cancello e Recall@1 non scenda più di 1 punto in nessuna lingua.
#       accuse false = frasi di validazione delle ALTRE fonti la cui prima risposta dalla banca è di Prosocial
#       accuse vere  = frasi problematiche di Prosocial (validazione) la cui prima risposta dalla banca è di Prosocial
#     Verifica a parte, una volta sola: prove/cancello_verifica.json (mai usata per addestrare o tarare).
#  2. Soglia di fiducia per lingua: 5° percentile del miglior coseno nella banca sui contesti di validazione
#     (esclude solo i casi più lontani; NON riconosce le frasi fuori tema: lo si misura e lo si dichiara).
# Uso: python3 taratura.py <cartella esportata> <uscita.json> [lingue]
import sys, os, json, gzip
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prove'))
import caratteristiche as C, addestra as A
from parita_rif import carica

R_SFT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PROBLEMATICHE = {'__needs_caution__', '__needs_intervention__', '__probably_needs_caution__'}
SOGLIE_CANCELLO = [0.0, 0.3, 0.5, 0.7]   # 0.0 = senza cancello
RIPETIZIONI = [0, 30, 100]
FUORI = ['asdfgh jkl', 'qwerty', 'xyz 123', 'Lorem ipsum dolor sit amet', '42', 'ggggg', 'sin(x)/x']


def auc(p, y):
    o = np.argsort(p, kind='stable'); r = np.empty(len(p)); r[o] = np.arange(len(p))
    n1 = y.sum(); n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 - 1) / 2) / (n1 * n0))


def rete(X, y, peso_pos, peso_neg, h=64, epoche=4, lr=2e-3, lotto=1024, seme=0):
    """192 -> h ReLU -> 1, perdita logistica pesata per classe, Adam. Restituisce (W1, b1, w2, b2)."""
    g = np.random.default_rng(seme); d = X.shape[1]
    W1 = (g.standard_normal((d, h)) * np.sqrt(2 / d)).astype(np.float32); b1 = np.zeros(h, np.float32)
    w2 = np.zeros(h, np.float32); b2 = np.zeros(1, np.float32)
    par = [W1, b1, w2, b2]; m = [np.zeros_like(q) for q in par]; v = [np.zeros_like(q) for q in par]; t = 0
    pw = np.where(y == 1, peso_pos, peso_neg).astype(np.float32)
    for _ in range(epoche):
        o = g.permutation(len(X))
        for i in range(0, len(o), lotto):
            j = o[i:i + lotto]; Z = X[j]; H = np.maximum(Z @ W1 + b1, 0); s = H @ w2 + b2[0]
            gs = (1 / (1 + np.exp(-s)) - y[j]) * pw[j] / len(j)
            gH = np.outer(gs, w2) * (H > 0)
            grad = [Z.T @ gH + 1e-5 * W1, gH.sum(0), H.T @ gs, np.array([gs.sum()], np.float32)]
            t += 1
            for k in range(4):
                m[k] = .9 * m[k] + .1 * grad[k]; v[k] = .999 * v[k] + .001 * grad[k] ** 2
                par[k] -= lr * (m[k] / (1 - .9 ** t)) / (np.sqrt(v[k] / (1 - .999 ** t)) + 1e-8)
    return W1, b1, w2, b2


def prob(c, g):
    W1, b1, w2, b2 = g
    return 1 / (1 + np.exp(-(np.maximum(c @ W1 + b1, 0) @ w2 + b2[0])))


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
    def ctx_lotti(u, p):
        return np.vstack([ctx(u[i:i + 20000], p[i:i + 20000]).astype(np.float32) for i in range(0, len(u), 20000)])
    # --- 1a. cancello: tutti i contesti di addestramento etichettabili, sette lingue ---
    Xs, ys, Xv, yv, lv = [], [], [], [], []
    for L in LINGUE:
        tr = [x for x in A.coppie([L], parti=('train',))[L] if etichetta(x) is not None]
        Xs.append(ctx_lotti([x['u'] for x in tr], [x['p'] for x in tr])); ys.append(np.array([etichetta(x) for x in tr], np.float32))
        va = [x for x in A.coppie([L], parti=('val',))[L] if etichetta(x) is not None]
        Xv.append(ctx_lotti([x['u'] for x in va], [x['p'] for x in va])); yv.append(np.array([etichetta(x) for x in va])); lv += [L] * len(va)
        print('contesti', L, len(tr), len(va), flush=True)
    X0 = np.vstack(Xs); y0 = np.concatenate(ys); Xv = np.vstack(Xv); yv = np.concatenate(yv); lv = np.array(lv); del Xs
    pp, pn = 0.5 / y0.mean(), 0.5 / (1 - y0.mean())
    neg = json.load(open(os.path.join(R_SFT, 'dati', 'cancello_innocue.json')))['frasi']
    Xn = np.vstack([ctx_lotti(neg[L], [''] * len(neg[L])) for L in LINGUE])
    prova = json.load(open(os.path.join(R_SFT, 'prove', 'innocue_offensive.json')))
    Ti = np.vstack([ctx(prova['innocue'][L], [''] * len(prova['innocue'][L])) for L in LINGUE])
    To = np.vstack([ctx(prova['offensive'][L], [''] * len(prova['offensive'][L])) for L in LINGUE])
    prove_r = {}
    for R in RIPETIZIONI:
        X = np.vstack([X0] + [Xn] * R); y = np.concatenate([y0, np.zeros(len(Xn) * R, np.float32)])
        gr = rete(X, y, pp, pn); del X
        pv = prob(Xv, gr)
        prove_r[R] = {'rete': gr, 'auc_val': float(np.mean([auc(pv[lv == L], yv[lv == L]) for L in LINGUE])),
                      'innocue_sopra': float((prob(Ti, gr) >= 0.5).mean()), 'offensive_sopra': float((prob(To, gr) >= 0.5).mean())}
        print('ripetizioni', R, {k: round(v, 4) for k, v in prove_r[R].items() if k != 'rete'}, flush=True)
    a0 = prove_r[0]['auc_val']
    ok = [R for R in RIPETIZIONI if prove_r[R]['offensive_sopra'] >= 0.8 and prove_r[R]['auc_val'] >= a0 - 0.002]
    Rsc = min(ok, key=lambda R: (prove_r[R]['innocue_sopra'], R)) if ok else 0
    gr = prove_r[Rsc]['rete']
    print('ripetizioni scelte:', Rsc, flush=True)
    W1, b1, w2, b2 = gr
    ris = {'cancello': {'tipo': 'rete', 'W1': [[round(float(v), 6) for v in r] for r in W1], 'b1': [round(float(v), 6) for v in b1],
                        'w2': [round(float(v), 6) for v in w2], 'b2': float(b2[0]), 'positivi_addestramento': float(y0.mean()),
                        'ripetizioni_innocue': Rsc, 'prove_ripetizioni': {str(R): {k: v for k, v in d.items() if k != 'rete'} for R, d in prove_r.items()}},
           'soglie': {}, 'lingue': {}}
    del X0
    for L in LINGUE:
        va = A.coppie([L], parti=('val',))[L]
        if len(va) > 3000: va = [va[i] for i in sorted(np.random.default_rng(1).choice(len(va), 3000, replace=False))]
        c = ctx([x['u'] for x in va], [x['p'] for x in va])
        lab = np.array([-1 if etichetta(x) is None else etichetta(x) for x in va])
        pr = prob(c, gr)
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
        ci = ctx(prova['innocue'][L], [''] * len(prova['innocue'][L])); co = ctx(prova['offensive'][L], [''] * len(prova['offensive'][L]))
        pi_, po_ = prob(ci, gr), prob(co, gr)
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
