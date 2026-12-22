# Fase 6.5.6 — valutazione FINALE sul test, una volta sola, con i pesi quantizzati della pagina (PROTOCOLLO.md, misure 1–3).
# Uso: python3 valuta_test_psi.py <esportato 6.5.5> <esportato psi> <uscita.json>   (JOI_PARTE=val per provarlo senza toccare il test)
import sys, os, json, gzip, struct, collections, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'prove')]
import dati_psi as D, esporta_psi as X
from dati_psi import C, A
from parita_rif import carica
PARTE = os.environ.get('JOI_PARTE', 'test')
# argomenti assegnati dal sito counselchat.com -> temi di Joi (corrispondenza fissata prima di guardare i risultati)
ARG = {'parenting': ['figli', 'famiglia'], 'children-adolescents': ['figli', 'famiglia'], 'family-conflict': ['famiglia', 'genitori', 'madre', 'padre', 'fratelli'], 'relationships': ['coppia'], 'marriage': ['coppia'], 'intimacy': ['coppia'],
       'relationship-dissolution': ['coppia'], 'anxiety': ['ansia'], 'depression': ['umore'], 'trauma': ['trauma'], 'domestic-violence': ['trauma'], 'anger-management': ['rabbia'], 'self-esteem': ['autostima'], 'substance-abuse': ['dipendenze'],
       'addiction': ['dipendenze'], 'grief-and-loss': ['lutto'], 'workplace-relationships': ['lavoro', 'capo'], 'eating-disorders': ['corpo'], 'lgbtq': ['identita'], 'human-sexuality': ['identita'], 'social-relationships': ['amici', 'solitudine'], 'sleep-improvement': ['sonno'], 'stress': ['ansia']}
def norm(x): return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6)
def pesi(p, d):
    b = gzip.open(os.path.join(p, 'modello.bin.gz')).read(); lh = struct.unpack('<I', b[:4])[0]; meta = json.loads(b[4:4 + lh]); o = (4 + lh + 3) & ~3; W = {}
    for n, k in meta['pesi']: W[n] = np.frombuffer(b, '<f4', k, o); o += 4 * k
    for n in ('Wu', 'Wp', 'Wh', 'Wr'): W[n] = W[n].reshape(d, meta['k'])
    return meta, W, np.frombuffer(b, np.int8, C.D * len(W['tb']), o).reshape(C.D, -1).astype(np.float32) * W['ts']

def una(L):
    meta, W, T8 = G['psi']; E, (Vu, Vp, Vr) = G['v655']; te = D.coppie(L, (PARTE,)); un, ca = A.candidati(te); d = {'n': len(te)}
    H = lambda t: np.asarray(C.matrice(t) @ E, np.float32)
    Hu, Hp, Hh, Hb = [H([x[k] for x in te]) for k in ('u', 'p', 'h', 'ub')]; Ru = H(un)
    def r(c, R): return A.riassunto(A.rango(np.einsum('nd,nkd->nk', norm(c), norm(R)[ca])), te)
    d['joi_656'] = r(Hu @ W['Wu'] + Hp @ W['Wp'] + Hh @ W['Wh'], Ru @ W['Wr']); d['joi_656_frase_sola'] = r(Hb @ W['Wu'], Ru @ W['Wr'])
    d['joi_655'] = r(Hu @ Vu + Hp @ Vp, Ru @ Vr); d['joi_655_frase_sola'] = r(Hb @ Vu, Ru @ Vr)
    d['idf'] = A.riassunto(A.valuta_base(te, un, ca, list({x['r'] for x in D.coppie(L, ('train',))})), te)
    P = lambda t: 1 / (1 + np.exp(-(np.asarray(C.matrice(t) @ T8) + W['tb'])))
    # cancello: battute psicologiche del test contro chiacchiere del test (6.5.5), stesse definizioni di esporta_psi.py
    es = X.esempi(L, (PARTE,), 6000, 9); y = np.array([e[1] for e in es]); p = P([e[0] for e in es])[:, 0]; s = meta['soglia_disagio'][L]; k = y >= 0
    d['disagio'] = {'AUC': X.auc(p[k], y[k]), 'presi': float((p[y == 1] >= s).mean()), 'falsi_allarmi': float((p[y == 0] >= s).mean()), 'n_pos': int((y == 1).sum()), 'n_neg': int((y == 0).sum())}
    # temi: argomento dato dal sito, una riga per domanda
    q = {}
    for x in te:
        if x['fonte'] == 'counsel' and x.get('arg') in ARG: q[x['en_u']] = (x['u'], x['arg'])
    v = list(q.values()); Q = P([x[0] for x in v])[:, 1:] >= np.array(meta['soglie_temi']); nomi = meta['temi']; per = collections.defaultdict(list); fuori = []
    gruppi = {a: [nomi.index(t) for t in ARG[a]] for _, a in v}
    for (u, a), z in zip(v, Q):
        per[a].append(bool(z[gruppi[a]].any())); fuori += [bool(z[g].any()) for b, g in gruppi.items() if not set(g) & set(gruppi[a])]
    d['temi'] = {'domande': len(v), 'giusto': float(np.mean([z for l in per.values() for z in l])), 'altro_argomento': float(np.mean(fuori)), 'per_argomento': {a: [sum(l), len(l)] for a, l in sorted(per.items())}}
    return L, d

G = {}
def main():
    c655, cp, usc = sys.argv[1:4]; m, E, V = carica(os.path.join(c655, 'modello.bin.gz')); G['v655'] = (E, V); G['psi'] = pesi(cp, E.shape[1]); LL = D.lingue_pronte()
    with mp.get_context('fork').Pool(min(4, len(LL))) as pool: R = dict(pool.imap_unordered(una, LL, chunksize=1))
    json.dump({'parte': PARTE, 'nota': 'lingue diverse dall\'inglese: test tradotto a macchina; 100 candidate (1 vera + 99 a caso)', 'lingue': {L: R[L] for L in LL}}, open(usc, 'w'), indent=1, ensure_ascii=False)
    for L in LL:
        d = R[L]; print(L, d['n'], 'R@1', *(f"{k}:{d[k]['tutte']['R@1']:.3f}" for k in ('joi_656', 'joi_655', 'idf', 'joi_656_frase_sola', 'joi_655_frase_sola')), '| fonti', {k: round(v['R@1'], 3) for k, v in d['joi_656'].items() if k != 'tutte'}, '| disagio', {k: round(v, 3) for k, v in d['disagio'].items()}, '| temi', d['temi']['domande'], round(d['temi']['giusto'], 2), 'altro', round(d['temi']['altro_argomento'], 2))
if __name__ == '__main__': main()
