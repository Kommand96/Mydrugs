# Fase 6.5.6 — teste (disagio, temi), banche, soglie ed esportazione per la pagina. Solo addestramento e validazione, mai il test.
# Uso: python3 esporta_psi.py <modello_psi.npz> <cartella uscita>
import sys, os, json, gzip, struct, collections, re, multiprocessing as mp
import numpy as np, scipy.sparse as sp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import dati_psi as D, temi as T
from dati_psi import C, A
from addestra_psi import ModelloPsi, BASE
from esporta import quantizza
HSFT = '/home/user/hannah/sft'; SEDE = os.path.join(QUI, '..')
NEG_VIA = {'umore', 'ansia', 'autostima', 'lutto', 'trauma', 'rabbia', 'sonno', 'salute', 'rottura', 'solitudine'}   # nelle chiacchiere: frasi forse di disagio, non usate come negativi

SCARTATI = set(json.load(open(os.path.join(SEDE, 'dati', 'brani_scartati.json')))['brani'])
def norma(X): return X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-6)
def auc(p, y):
    o = np.argsort(p, kind='stable'); r = np.empty(len(p)); r[o] = np.arange(len(p)); n1 = y.sum(); n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 - 1) / 2) / (n1 * n0))

def chiacchiere(L, parti, n, seme):
    """battute dell'utente della 6.5.5 (negativi), con l'originale inglese"""
    g = np.random.default_rng(seme); u = {}
    for l in open(os.path.join(HSFT, 'conversazioni.jsonl')):
        c = json.loads(l)
        if c['split'] in parti and not c['fonte'].startswith('prosocial'):
            for r, t in c['turni']:
                if r == 'u': u[t] = 1
    u = [list(u)[i] for i in sorted(g.choice(len(u), min(n, len(u)), replace=False))]
    if L == 'en': return [(t, t) for t in u]
    tr = D.traduzioni(L, HSFT); return [(tr[t], t) for t in u if t in tr]

FR = re.compile(r'(?<=[.!?…])\s+')
IO = re.compile(r"\b(I|I'm|I've|me|my|myself)\b")
PENA = re.compile(r"\b((hard|rough|tough|bad|terrible|awful|horrible|worst) (day|time|week|night|year)|difficult|struggl\w*|miss (him|her|them|my)|upset|hurt\w*|disappoint\w*|embarrass\w*|lost|terribl[ey]|awful|suffer\w*|devastat\w*|heartbr\w*|nobody|no one|pressure|regret\w*|cr(y|ied|ying)|tears|bother\w*|problems?|trouble|feel(ing)? (bad|down|low|off|horrible))\b", re.I)   # nelle chiacchiere: forse disagio, né positivi né negativi
def esempi(L, parti, n, seme):
    """(testo, disagio 1/0/-1=non usare, temi, inglese). Battute intere E frasi singole: nei dati psicologici le battute sono
    lunghe e il cancello imparava la lunghezza (sulle frasi corte scritte a mano ne perdeva 8 su 12)."""
    out = []; visti = set()
    def spezza(t, en):
        a, b = FR.split(t), FR.split(en); return zip(a, b) if len(a) == len(b) and len(a) > 1 else []
    for x in D.coppie(L, parti, extra='train' in parti):
        if x['en_u'] in visti: continue
        visti.add(x['en_u']); tm = T.temi(x['en_u'])
        d = 1 if len(x['en_u'].split()) >= 5 and (x['fonte'] != 'cactus' or x['turno'] <= 3 and tm) else -1
        out.append((x['u'], d, tm, x['en_u']))
        for t, en in spezza(x['u'], x['en_u']):
            k = T.temi(en); w = len(en.split())
            if 3 <= w <= 25: out.append((t, 1 if k and IO.search(en) and '?' not in en else -1, k, en))
    for t, en in chiacchiere(L, parti, n, seme):
        for a, b in [(t, en)] + list(spezza(t, en)):
            tm = T.temi(b); out.append((a, -1 if NEG_VIA & set(tm) or PENA.search(b) else 0, tm, b))
    if 'train' in parti:
        inn = json.load(open(os.path.join(SEDE, '..', 'sft', 'dati', 'cancello_innocue.json')))['frasi'][L]
        dom = json.load(open(os.path.join(SEDE, 'dati', 'domande_neutre.json')))[L]
        out += [(t, 0, [], None) for t in inn * 10 + dom * 20]
    return out

def prepara(L, parti, n, seme):
    e = esempi(L, parti, n, seme); return C.matrice([x[0] for x in e]), e

def lineare(X, Y, P, epoche=3, lr=0.5, lotto=1024, seme=0, l2=1e-6):
    """n regressioni logistiche sulle caratteristiche con hash (parole, coppie, pezzi di parola). Adagrad sparso. P = pesi (0 = ignorata)."""
    g = np.random.default_rng(seme); n = Y.shape[1]; W = np.zeros((X.shape[1], n), np.float32); G = np.full_like(W, 1e-4); b = np.zeros(n, np.float32); Gb = np.full(n, 1e-2, np.float32)
    for ep in range(epoche):
        o = g.permutation(X.shape[0])
        for i in range(0, len(o), lotto):
            Z = X[o[i:i + lotto]]; y, p = Y[o[i:i + lotto]], P[o[i:i + lotto]]; col = np.unique(Z.indices); Zc = sp.csr_matrix((Z.data, np.searchsorted(col, Z.indices), Z.indptr), shape=(Z.shape[0], len(col)))
            gs = (1 / (1 + np.exp(-(Zc @ W[col] + b))) - y) * p / Z.shape[0]; gw = np.asarray(Zc.T @ gs, np.float32) + l2 * W[col]
            G[col] += gw * gw; W[col] -= lr / (1 + ep) * gw / np.sqrt(G[col]); gb = gs.sum(0); Gb += gb * gb; b -= 0.1 * gb / np.sqrt(Gb)
    return W, b
def prob(X, p): return 1 / (1 + np.exp(-(X @ p[0] + p[1])))

def main():
    pm, usc = sys.argv[1:3]; os.makedirs(usc, exist_ok=True); LL = D.lingue_pronte(); rap = {'lingue': LL}
    m = ModelloPsi.carica(pm, BASE); q, sc = quantizza(m.E, None); Eq = q.astype(np.float32) * sc[:, None]; m.E = Eq
    nT = len(T.NOMI)
    def pacco(parti, n, seme):
        X, Y, P, Lx = [], [], [], []
        with mp.get_context('fork').Pool(min(4, len(LL))) as pool: dati = pool.starmap(prepara, [(L, parti, n, seme) for L in LL], chunksize=1)
        for L, (Xl, e) in zip(LL, dati):
            X.append(Xl); y = np.zeros((len(e), 1 + nT), np.float32); p = np.ones_like(y)
            for i, x in enumerate(e):
                y[i, 0] = max(x[1], 0); p[i, 0] = x[1] >= 0
                for k in x[2]: y[i, 1 + T.NOMI.index(k)] = 1
            Y.append(y); P.append(p); Lx += [L] * len(e)
        return sp.vstack(X).tocsr(), np.vstack(Y), np.vstack(P), np.array(Lx)
    X, Y, P, _ = pacco(('train',), 40000, 1); Xv, Yv, Pv, Lv = pacco(('val',), 4000, 2)
    f = Y.mean(0); P[:, 1:] *= np.where(Y[:, 1:] == 1, np.sqrt((1 - f[1:]) / np.maximum(f[1:], 1e-5)), 1)   # i temi rari pesano di più
    par = lineare(X, Y, P)
    # come nella pagina: int8 con una scala per uscita; pesi piccoli azzerati (il blocco si comprime meglio)
    W, b = par; W[np.abs(W) < 0.02 * np.abs(W).max(0)] = 0; ws = (np.percentile(np.abs(W), 99.99, axis=0) / 127).astype(np.float32); Wq = np.clip(np.rint(W / ws), -127, 127).astype(np.int8); par = (Wq * ws, b); pv = prob(Xv, par)
    # soglia del disagio: 5% di falsi (fra i «negativi» restano frasi come «il mio capo mi ha urlato contro») allarmi sulle chiacchiere di validazione; per i turni che seguono: 20%
    neg = (Yv[:, 0] == 0) & (Pv[:, 0] > 0); pos = (Yv[:, 0] == 1) & (Pv[:, 0] > 0)
    # una soglia per lingua: con una sola l'inglese scattava due volte più dell'italiano
    s1 = {L: float(np.quantile(pv[neg & (Lv == L), 0], 0.95)) for L in LL}; s2 = {L: float(np.quantile(pv[neg & (Lv == L), 0], 0.80)) for L in LL}
    rap['disagio_val'] = {L: {'AUC': auc(pv[(neg | pos) & (Lv == L), 0], Yv[(neg | pos) & (Lv == L), 0]), 'presi': float((pv[pos & (Lv == L), 0] >= s1[L]).mean()), 'falsi': float((pv[neg & (Lv == L), 0] >= s1[L]).mean())} for L in LL}
    # soglia di ogni tema: precisione >= 0,8 sulla validazione (etichette deboli), la più bassa che la garantisce
    st = []
    for k in range(nT):
        y = Yv[:, 1 + k]; p = pv[:, 1 + k]; o = np.argsort(-p); prec = np.cumsum(y[o]) / np.arange(1, len(o) + 1); ok = np.where((prec >= 0.8) & (np.arange(len(o)) >= 4))[0]
        t = float(p[o[ok[-1]]]) if len(ok) else 0.9; st.append(min(max(t, 0.1), 0.9)); a = p >= st[-1]
        rap.setdefault('temi_val', {})[T.NOMI[k]] = {'AUC': auc(p, y), 'soglia': st[-1], 'precisione': float(y[a].mean()) if a.any() else None, 'richiamo': float(a[y == 1].mean())}
    # banche
    tutte = [json.loads(l) for l in open(os.path.join(D.PSFT, 'conversazioni.jsonl'))]
    fr = T.frequenze(tutte + [json.loads(l) for l in open(os.path.join(D.PSFT, 'conversazioni_extra_en.jsonl'))])
    soglie = {}
    for L in LL:
        chrf = {}; p = os.path.join(D.PSFT, f'ritraduzioni_{L}.jsonl')
        if L != 'en':
            for l in open(p): d = json.loads(l); chrf[d['en']] = d['chrf']
        voci = {}; sca = collections.Counter()
        for x in D.coppie(L):
            en = x['en_r']
            if not T.idonea(en, fr, 0.03) or x['fonte'] != 'cactus' and not T.brano_ok(en, fr): sca['filtro'] += 1; continue
            if L != 'en' and chrf.get(en, 0) < 0.45: sca['ritraduzione_lontana'] += 1; continue
            if T.congedo(en): sca['congedo'] += 1; continue
            if T.concreto(en): sca['particolari_mai_detti'] += 1; continue
            if en in SCARTATI: sca['scartati_a_mano'] += 1; continue
            if L != 'en' and D.N.formale(L, en, x['r']): sca['forma_di_cortesia'] += 1; continue
            if D.N.col_genere(L, x['r']): sca['genere_dell_utente'] += 1; continue
            k = C.normalizza(x['r']).strip()
            if k in voci: voci[k][2] = min(voci[k][2], x['turno']); continue
            voci[k] = [x['r'], en, x['turno'] if x['fonte'] == 'cactus' else 0, x['fonte']]
        v = list(voci.values()); F = sorted({x[3] for x in v}); testi = [x[0] for x in v]
        R = norma(np.asarray(C.matrice(testi) @ Eq @ m.Wr)); rs = np.abs(R).max(1) / 127; rq = np.clip(np.rint(R / rs[:, None]), -127, 127).astype(np.int8)
        js = {'testi': testi, 'temi': [sum(1 << T.NOMI.index(k) for k in T.temi_risposta(x[1])) for x in v], 'fase': [min(x[2], 12) for x in v], 'fonti': [F.index(x[3]) for x in v], 'F': F}
        gzip.open(os.path.join(usc, f'banca_{L}.json.gz'), 'wb', 9).write(json.dumps(js, ensure_ascii=False).encode())
        gzip.open(os.path.join(usc, f'vettori_{L}.bin.gz'), 'wb', 6).write(struct.pack('<II', len(testi), rq.shape[1]) + rs.astype('<f4').tobytes() + rq.tobytes())
        # soglia di fiducia: 5° percentile del miglior coseno in validazione, con una frase sola e senza storia (il caso più povero)
        va = D.coppie(L, ('val',)); vuota = C.matrice([''] * len(va)); c = m.contesto(C.matrice([x['ub'] for x in va]), vuota, vuota); mx = np.concatenate([(c[i:i + 512] @ (rq * rs[:, None]).T).max(1) for i in range(0, len(c), 512)])
        soglie[L] = float(np.quantile(mx, 0.05))
        rap.setdefault('banche', {})[L] = {'risposte': len(testi), 'fonti': dict(collections.Counter(x[3] for x in v)), 'scarti': dict(sca)}
    pesi = [('Wu', m.Wu), ('Wp', m.Wp), ('Wh', m.Wh), ('Wr', m.Wr), ('ts', ws), ('tb', b)]
    conE = 'E' in np.load(pm)
    meta = {'versione': '6.5.6', 'D': C.D, 'dE': int(q.shape[1]) if conE else 0, 'k': int(m.Wu.shape[1]), 'temi': T.NOMI, 'implica': [sum(1 << T.NOMI.index(j) for j in T.IMPLICA.get(k, [])) for k in T.NOMI], 'forti': [T.NOMI.index(k) for k in T.FORTI], 'soglie': soglie, 'soglie_temi': st, 'soglia_disagio': s1, 'soglia_seguito': s2, 'pesi': [[n, int(w.size)] for n, w in pesi]}
    h = json.dumps(meta).encode(); testa = struct.pack('<I', len(h)) + h; testa += b'\0' * (-len(testa) % 4)
    gzip.open(os.path.join(usc, 'modello.bin.gz'), 'wb', 9).write(testa + b''.join(w.astype('<f4').tobytes() for _, w in pesi) + Wq.tobytes() + (q.tobytes() + sc.astype('<f4').tobytes() if conE else b''))
    rap.update(soglia_disagio=s1, soglia_seguito=s2, soglie=soglie); json.dump(rap, open(os.path.join(usc, 'rapporto.json'), 'w'), indent=1, ensure_ascii=False); print(json.dumps(rap, indent=1, ensure_ascii=False))

if __name__ == '__main__': main()
