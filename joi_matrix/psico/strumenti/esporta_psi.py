# Fase 6.5.6 — teste (disagio, temi), banche, soglie ed esportazione per la pagina. Solo addestramento e validazione, mai il test.
# Uso: python3 esporta_psi.py <modello_psi.npz> <cartella uscita>
import sys, os, json, gzip, struct, collections, re
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import dati_psi as D, temi as T
from dati_psi import C, A
from addestra_psi import ModelloPsi, BASE
from esporta import quantizza
HSFT = '/home/user/hannah/sft'; SEDE = os.path.join(QUI, '..')
NEG_VIA = {'umore', 'ansia', 'autostima', 'lutto', 'trauma', 'rabbia', 'sonno', 'salute'}   # nelle chiacchiere: frasi forse di disagio, non usate come negativi
PRIMA = {L: re.compile(r, re.I) for L, r in {'it': r"\b(lei|suo|sua|suoi|sue|la ringrazio|signor\w*|voi|vostr\w+)\b", 'es': r"\b(usted(es)?|su|sus|vosotros|vuestr\w+)\b", 'pt': r"\b(voc[eê]s|senhor\w*|v[oó]s)\b"}.items()}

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

def esempi(L, parti, n, seme):
    """(testo, disagio 1/0/-1=non usare, vettore dei temi, inglese)"""
    out = []; visti = set()
    for x in D.coppie(L, parti):
        if x['en_u'] in visti: continue
        visti.add(x['en_u']); tm = T.temi(x['en_u'])
        d = 1 if len(x['en_u'].split()) >= 5 and (x['fonte'] != 'cactus' or x['turno'] <= 3 and tm) else -1
        out.append((x['u'], d, tm, x['en_u']))
    for t, en in chiacchiere(L, parti, n, seme):
        tm = T.temi(en); out.append((t, -1 if NEG_VIA & set(tm) else 0, tm, en))
    if 'train' in parti:
        inn = json.load(open(os.path.join(SEDE, '..', 'sft', 'dati', 'cancello_innocue.json')))['frasi'][L]
        dom = json.load(open(os.path.join(SEDE, 'dati', 'domande_neutre.json')))[L]
        out += [(t, 0, [], None) for t in inn * 10 + dom * 20]
    return out

def rete(X, Y, P, h=64, epoche=6, lr=2e-3, lotto=1024, seme=0):
    """256 -> h ReLU -> n uscite sigmoidi; P = peso di ogni etichetta (0 = ignorata). Adam."""
    g = np.random.default_rng(seme); d, n = X.shape[1], Y.shape[1]
    par = [(g.standard_normal((d, h)) * np.sqrt(2 / d)).astype(np.float32), np.zeros(h, np.float32), np.zeros((h, n), np.float32), np.zeros(n, np.float32)]
    m = [np.zeros_like(q) for q in par]; v = [np.zeros_like(q) for q in par]; t = 0; tot = epoche * (len(X) // lotto + 1)
    for _ in range(epoche):
        o = g.permutation(len(X))
        for i in range(0, len(o), lotto):
            j = o[i:i + lotto]; Z = X[j]; H = np.maximum(Z @ par[0] + par[1], 0); s = H @ par[2] + par[3]
            gs = (1 / (1 + np.exp(-s)) - Y[j]) * P[j] / len(j); gH = (gs @ par[2].T) * (H > 0)
            gr = [Z.T @ gH + 1e-5 * par[0], gH.sum(0), H.T @ gs, gs.sum(0)]; t += 1; f = lr * 0.5 * (1 + np.cos(np.pi * t / tot))
            for k in range(4):
                m[k] = .9 * m[k] + .1 * gr[k]; v[k] = .999 * v[k] + .001 * gr[k] ** 2; par[k] -= f * (m[k] / (1 - .9 ** t)) / (np.sqrt(v[k] / (1 - .999 ** t)) + 1e-8)
    return par
def prob(X, p): return 1 / (1 + np.exp(-(np.maximum(X @ p[0] + p[1], 0) @ p[2] + p[3])))

def main():
    pm, usc = sys.argv[1:3]; os.makedirs(usc, exist_ok=True); LL = D.lingue_pronte(); rap = {'lingue': LL}
    m = ModelloPsi.carica(pm, BASE); q, sc = quantizza(m.E, None); Eq = q.astype(np.float32) * sc[:, None]; m.E = Eq
    dom = lambda t: norma(np.asarray(C.matrice(t) @ Eq, np.float32))
    nT = len(T.NOMI)
    def pacco(parti, n, seme):
        X, Y, P, Lx = [], [], [], []
        for L in LL:
            e = esempi(L, parti, n, seme); X.append(dom([x[0] for x in e])); y = np.zeros((len(e), 1 + nT), np.float32); p = np.ones_like(y)
            for i, x in enumerate(e):
                y[i, 0] = max(x[1], 0); p[i, 0] = x[1] >= 0
                for k in x[2]: y[i, 1 + T.NOMI.index(k)] = 1
            Y.append(y); P.append(p); Lx += [L] * len(e)
        return np.vstack(X), np.vstack(Y), np.vstack(P), np.array(Lx)
    X, Y, P, _ = pacco(('train',), 25000, 1); Xv, Yv, Pv, Lv = pacco(('val',), 4000, 2)
    par = rete(X, Y, P); pv = prob(Xv, par)
    # soglia del disagio: 2% di falsi allarmi sulle chiacchiere di validazione; per i turni che seguono: 20%
    neg = (Yv[:, 0] == 0) & (Pv[:, 0] > 0); pos = (Yv[:, 0] == 1) & (Pv[:, 0] > 0)
    s1, s2 = float(np.quantile(pv[neg, 0], 0.98)), float(np.quantile(pv[neg, 0], 0.80))
    rap['disagio_val'] = {L: {'AUC': auc(pv[(neg | pos) & (Lv == L), 0], Yv[(neg | pos) & (Lv == L), 0]), 'presi': float((pv[pos & (Lv == L), 0] >= s1).mean()), 'falsi': float((pv[neg & (Lv == L), 0] >= s1).mean())} for L in LL}
    # soglia di ogni tema: precisione >= 0,7 sulla validazione (etichette deboli), la più bassa che la garantisce
    st = []
    for k in range(nT):
        y = Yv[:, 1 + k]; p = pv[:, 1 + k]; o = np.argsort(-p); prec = np.cumsum(y[o]) / np.arange(1, len(o) + 1); ok = np.where((prec >= 0.7) & (np.arange(len(o)) >= 10))[0]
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
            if not T.idonea(en, fr): sca['filtro'] += 1; continue
            if L != 'en' and chrf.get(en, 0) < 0.45: sca['ritraduzione_lontana'] += 1; continue
            if L in PRIMA and PRIMA[L].search(x['r']): sca['forma_di_cortesia'] += 1; continue
            k = C.normalizza(x['r']).strip()
            if k in voci: voci[k][2] = min(voci[k][2], x['turno']); continue
            voci[k] = [x['r'], en, x['turno'] if x['fonte'] == 'cactus' else 0, x['fonte']]
        v = list(voci.values()); F = sorted({x[3] for x in v}); testi = [x[0] for x in v]
        R = norma(np.asarray(C.matrice(testi) @ Eq @ m.Wr)); rs = np.abs(R).max(1) / 127; rq = np.clip(np.rint(R / rs[:, None]), -127, 127).astype(np.int8)
        js = {'testi': testi, 'temi': [sum(1 << T.NOMI.index(k) for k in T.temi_risposta(x[1])) for x in v], 'fase': [min(x[2], 12) for x in v], 'fonti': [F.index(x[3]) for x in v], 'F': F}
        gzip.open(os.path.join(usc, f'banca_{L}.json.gz'), 'wb', 9).write(json.dumps(js, ensure_ascii=False).encode())
        gzip.open(os.path.join(usc, f'vettori_{L}.bin.gz'), 'wb', 6).write(struct.pack('<II', len(testi), rq.shape[1]) + rs.astype('<f4').tobytes() + rq.tobytes())
        # soglia di fiducia: 5° percentile del miglior coseno in validazione
        va = D.coppie(L, ('val',)); c = m.contesto(*[C.matrice([x[k] for x in va]) for k in 'uph']); mx = np.concatenate([(c[i:i + 512] @ (rq * rs[:, None]).T).max(1) for i in range(0, len(c), 512)])
        soglie[L] = float(np.quantile(mx, 0.05))
        rap.setdefault('banche', {})[L] = {'risposte': len(testi), 'fonti': dict(collections.Counter(x[3] for x in v)), 'scarti': dict(sca)}
    pesi = [('Wu', m.Wu), ('Wp', m.Wp), ('Wh', m.Wh), ('Wr', m.Wr), ('W1', par[0]), ('b1', par[1]), ('W2', par[2]), ('b2', par[3])]
    meta = {'versione': '6.5.6', 'k': int(m.Wu.shape[1]), 'temi': T.NOMI, 'soglie': soglie, 'soglie_temi': st, 'soglia_disagio': s1, 'soglia_seguito': s2, 'pesi': [[n, int(w.size)] for n, w in pesi]}
    h = json.dumps(meta).encode(); testa = struct.pack('<I', len(h)) + h; testa += b'\0' * (-len(testa) % 4)
    gzip.open(os.path.join(usc, 'modello.bin.gz'), 'wb', 9).write(testa + b''.join(w.astype('<f4').tobytes() for _, w in pesi))
    if m.modo == 'B' or 'E' in np.load(pm): np.savez(os.path.join(usc, 'E_quantizzata.npz'), q=q, sc=sc)
    rap.update(soglia_disagio=s1, soglia_seguito=s2, soglie=soglie); json.dump(rap, open(os.path.join(usc, 'rapporto.json'), 'w'), indent=1, ensure_ascii=False); print(json.dumps(rap, indent=1, ensure_ascii=False))

if __name__ == '__main__': main()
