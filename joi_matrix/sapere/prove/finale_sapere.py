# Prova finale (una volta sola) sui concetti di prova, con le componenti calcolate dal codice della pagina. Pesi tarati sulla validazione, per ogni confronto con la stessa griglia.
# Uso: python3 finale_sapere.py <componenti con ConceptNet> <componenti senza ConceptNet>
import os, sys, json
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', 'strumenti'))
import tara_sapere as T
def recall(M, P):
    X, I, G, t, bm, ka = M; s = T.punti(X, bm, P); o = np.argsort(-s, 1)[:, :5]; g = np.take_along_axis(G, o, 1); return g[:, 0], g.any(1), s.max(1)
def ic(x, n=2000):
    r = np.random.default_rng(1); return [round(float(v), 4) for v in np.percentile([x[r.integers(0, len(x), len(x))].mean() for _ in range(n)], [2.5, 97.5])]
def main():
    con, senza = sys.argv[1:3]; tar = json.load(open(os.path.join(os.environ.get('JOI_RIS') or os.path.join(QUI, '..', 'risultati'), 'taratura.json'))); Vc, Dc = T.carica(con, 'va'), T.carica(con, 'sviluppo'); Vs, Ds = T.carica(senza, 'va'), T.carica(senza, 'sviluppo')
    rid = lambda V: {L: T.riduci(V[L]) for L in T.LINGUE}; Z = (0,); Q = (0, .15, .3, .5, .8)
    Tc, Ts, F = T.carica(con, 'te'), T.carica(senza, 'te'), T.carica(con, 'fuori_te')
    prove = {
     'BM25': (Tc, T.cerca(rid(Vc), Dc, (Z, Q, Q, (0, 6), Z, Z), 0)[2]),
     'BM25 e sinonimi di ConceptNet': (Tc, T.cerca(rid(Vc), Dc, ((.25, .5), Q, Q, (0, 6), Z, Z), 0)[2]),
     'solo codificatore, senza ConceptNet': (Ts, dict(tar['pesi'], bm=0, bt=0, tit=0, titSin=0)),
     'solo codificatore, con ConceptNet': (Tc, dict(tar['pesi'], bm=0, bt=0, tit=0, titSin=0)),
     'sistema completo senza ConceptNet': (Ts, T.cerca(rid(Vs), Ds, (Z, Q, Q, (0, 6), Q, Z))[2]),
     'sistema completo': (Tc, tar['pesi'])}
    out = {}
    for nome, (M, P) in prove.items():
        r = {}; tutti = {k: [] for k in ('tit1', 'tit5', 'sin1', 'sin5')}
        for L in T.LINGUE:
            a, b, s = recall(M[L], P); t = M[L][3]; si = t == 'sin'; r[L] = {'M1_R1': a[~si].mean(), 'M1_R5': b[~si].mean(), 'M2_R1': a[si].mean(), 'M2_R5': b[si].mean(), 'n': [int((~si).sum()), int(si.sum())]}
            for k, v in (('tit1', a[~si]), ('tit5', b[~si]), ('sin1', a[si]), ('sin5', b[si])): tutti[k].append(v)
        r['media'] = {k: float(np.mean([r[L][k] for L in T.LINGUE])) for k in ('M1_R1', 'M1_R5', 'M2_R1', 'M2_R5')}; r['ic95_insieme'] = {k: ic(np.concatenate(v).astype(float)) for k, v in tutti.items()}; r['pesi'] = P; out[nome] = r; print(nome, {k: round(v, 3) for k, v in r['media'].items()}, flush=True)
    m5 = {}
    for L in T.LINGUE:
        so = tar['soglie'][L]; X, I, G, t, bm, ka = Tc[L]; a, _, s = recall(Tc[L], tar['pesi']); X2 = X.copy(); X2[G] = [-9] + [0] * 8; s2 = recall((X2, I, G, t, bm, ka), tar['pesi'])[2]; sf = recall(F[L], tar['pesi'])[2]; s, s2, sf = np.where(ka < 0, -9, s), np.where(ka < 0, -9, s2), np.where(F[L][5] < 0, -9, sf); tf = F[L][3]
        m5[L] = {'risposte_giuste': float((a & (s >= so)).mean()), 'risposte_sbagliate': float((~a & (s >= so)).mean()), 'articolo_tolto_ma_risponde': float((s2 >= so).mean()), 'fuori_banca_ma_risponde': float((sf >= so).mean()), 'conversazione_risponde': float((sf[tf == 'chat'] >= so).mean()), 'opere_risponde': float((sf[tf == 'opera'] >= so).mean()), 'n_fuori': len(sf)}
    m5['media'] = {k: float(np.mean([m5[L][k] for L in T.LINGUE])) for k in ('risposte_giuste', 'risposte_sbagliate', 'articolo_tolto_ma_risponde', 'fuori_banca_ma_risponde', 'conversazione_risponde', 'opere_risponde')}; print('M5', m5['media'])
    json.dump({'M1_M2': out, 'M5': m5}, open(os.path.join(os.environ.get('JOI_RIS') or os.path.join(QUI, '..', 'risultati'), 'finale.json'), 'w'), indent=1, default=float)
if __name__ == '__main__': main()
