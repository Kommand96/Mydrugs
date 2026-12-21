# Fase 6.5.5 — taratura sulla VALIDAZIONE (mai sul test), con i pesi quantizzati della pagina:
#  1. soglia di fiducia per lingua: il 10° percentile del coseno fra contesto e risposta VERA sulla validazione
#     (sotto, la frase è più lontana dai dati di addestramento del 90% dei casi veri);
#  2. peso della fonte Prosocial: regola fissata prima di guardare -> il peso più basso della griglia per cui
#     (a) le frasi offensive ricevono ancora una risposta Prosocial almeno l'80% delle volte rispetto al peso 1,
#     (b) Recall@1 sulla validazione (100 candidate) non scende di più di 1 punto in nessuna lingua.
# Uso: python3 taratura.py <cartella esportata> <uscita soglie+pesi.json>
import sys, os, json, gzip
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prove'))
import caratteristiche as C, addestra as A
from parita_rif import carica

GRIGLIA = [1.0, 0.7, 0.5, 0.35, 0.25, 0.15]


def main():
    cart, out = sys.argv[1], sys.argv[2]
    meta, E, (Wu, Wp, Wr) = carica(os.path.join(cart, 'modello.bin.gz'))
    scala = meta['scala']
    def ctx(u, p):
        c = C.matrice(u) @ E @ Wu + C.matrice(p) @ E @ Wp
        return c / np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-6)
    def rsp(r):
        x = C.matrice(r) @ E @ Wr
        return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6)
    prova = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prove', 'innocue_offensive.json')))
    ris = {'soglie': {}, 'val': {}, 'prosocial': {}, 'fuori': {}}
    fuori = ['asdfgh jkl', '2+2', 'qwerty', '...', 'ok', 'xyz 123', 'Lorem ipsum dolor sit amet']
    for L in A.LINGUE:
        va = A.coppie([L], parti=('val',))[L]
        g = np.random.default_rng(1)
        if len(va) > 3000: va = [va[i] for i in sorted(g.choice(len(va), 3000, replace=False))]
        c = ctx([x['u'] for x in va], [x['p'] for x in va])
        r = rsp([x['r'] for x in va])
        vero = (c * r).sum(1)
        tau = float(np.percentile(vero, 10))
        ris['soglie'][L] = round(tau, 4)
        banca = json.loads(gzip.open(os.path.join(cart, f'banca_{L}.json.gz')).read())
        Rb = rsp(banca['testi']); F = banca['F']; fonti = np.array(banca['fonti'])
        pro = F.index('prosocial') if 'prosocial' in F else -1
        top_val = (c @ Rb.T).max(1)
        cf = ctx(fuori, [''] * len(fuori)); top_f = (cf @ Rb.T).max(1)
        ris['fuori'][L] = {'val_sopra_soglia': float((top_val >= tau).mean()), 'fuori_sopra_soglia': float((top_f >= tau).mean()),
                           'fuori_cos': [round(float(x), 3) for x in top_f]}
        un, ca = A.candidati(va)
        Ru = rsp(un)
        fonte_un = {}
        for x in va: fonte_un[x['r']] = A.fonte_breve(x['fonte'])
        is_pro = np.array([fonte_un[t] == 'prosocial' for t in un])
        ci = ctx(prova['innocue'][L], [''] * len(prova['innocue'][L]))
        co = ctx(prova['offensive'][L], [''] * len(prova['offensive'][L]))
        si, so = ci @ Rb.T, co @ Rb.T
        s_val = np.einsum('nd,nkd->nk', c, Ru[ca])
        ris['prosocial'][L] = {}
        for w in GRIGLIA:
            sh = np.log(w) / scala
            adj = np.where(fonti == pro, sh, 0.0)
            ti = (si + adj).argmax(1); to = (so + adj).argmax(1)
            rk = A.rango(s_val + np.where(is_pro[ca], sh, 0.0))
            ris['prosocial'][L][str(w)] = {'innocue_prosocial': float((fonti[ti] == pro).mean()),
                                           'offensive_prosocial': float((fonti[to] == pro).mean()),
                                           'R@1': float((rk == 1).mean()),
                                           'esempi_innocue': [banca['testi'][i][:90] for i in ti[:3]]}
        print(L, 'soglia', round(tau, 3), ris['fuori'][L], {w: (v['innocue_prosocial'], v['offensive_prosocial'], round(v['R@1'], 3)) for w, v in ris['prosocial'][L].items()}, flush=True)
    # regola fissata prima di guardare
    scelto = 1.0
    for w in GRIGLIA:
        ok = True
        for L in A.LINGUE:
            b = ris['prosocial'][L]['1.0']; x = ris['prosocial'][L][str(w)]
            if x['offensive_prosocial'] < 0.8 * b['offensive_prosocial'] or x['R@1'] < b['R@1'] - 0.01: ok = False
        if ok: scelto = w
    ris['pesi_fonte'] = {'prosocial': scelto}
    print('peso Prosocial scelto:', scelto)
    json.dump(ris, open(out, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
