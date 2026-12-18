# Analisi della prova di scala del Brain (scala_brain65.js). GPL-3.0.
# Per ogni configurazione (d = neuroni del Brain, m = dimensione d'ingresso) misura, con letture lineari addestrate SOLO sui
# turni dell'insieme A e provate SOLO sull'insieme B (frasi mai viste, cieco):
#   1. memoria del contenuto: AUC media nel riconoscere, dallo stato attuale, se la parola w era nel messaggio di k turni fa
#      (k = 0..4; 300 parole di contenuto più frequenti in A). Capacita = somma su k di (AUC_k - 0,5) / 0,5.
#   2. riconoscimento: quando ritorna una frase già detta in A, lo stato più simile (coseno) fra quelli di A è quello
#      della prima volta? (quota di colpi giusti al primo posto)
#   3. efficienza: AUC_0 con poche frasi di addestramento (n = 50, 100, 300, 1000), cioè quanto serve a una lettura
#      (come quella del sé predittore) per imparare dalle conversazioni di una persona.
#   4. dimensione effettiva degli stati (rapporto di partecipazione della PCA): quanti neuroni la rete usa davvero.
# Uso: python3 analizza_scala_brain65.py cartella log1 [log2 ...]  -> cartella/analisi.json
import json, sys, re, glob
import numpy as np

cart = sys.argv[1]
PREF = 'stati'
if cart.endswith(':prima'): cart = cart[:-6]; PREF = 'statiPrima'   # stati prima del modello di sé
conf = json.load(open(cart + '/conversazione.json'))
NA, NB, conv = conf['NA'], conf['NB'], conf['conv']
T = len(conv)
STOP = set('''della delle degli dello dalla dalle dagli nella nelle negli nello sulla sulle sugli sullo alla alle agli allo
anche come dopo prima sono stato stata stati state essere aveva avere hanno questo questa questi queste quello quella quelli
quelle loro suoi sue suo sua mentre però perché quando dove tutto tutti tutte molto altri altre altro altra ancora sempre
solo cosa fino verso circa tra fra con per non una uno nel nei del dei dal dai sul sui gli che chi più era sia fra'''.split())
tok = lambda s: set(w for w in re.findall(r"[a-zàèéìòóù]+", s.lower()) if len(w) > 3 and w not in STOP)
W = [tok(u) for u, _, _ in conv]
from collections import Counter
cnt = Counter(w for t in range(NA) for w in W[t])
vocab = [w for w, _ in cnt.most_common(300)]
vi = {w: i for i, w in enumerate(vocab)}
Y0 = np.zeros((T, len(vocab)), np.float32)
for t in range(T):
    for w in W[t]:
        if w in vi: Y0[t, vi[w]] = 1

def auc_cols(score, y):
    # AUC per colonna (Mann-Whitney), solo colonne con almeno 5 positivi e 5 negativi
    out = []
    for j in range(y.shape[1]):
        p = y[:, j] > 0.5; npos = p.sum(); nneg = len(p) - npos
        if npos < 5 or nneg < 5: continue
        r = np.argsort(np.argsort(score[:, j])) + 1
        out.append((r[p].sum() - npos * (npos + 1) / 2) / (npos * nneg))
    return float(np.mean(out)) if out else float('nan')

def ridge(X, Y, lam):
    d = X.shape[1]
    return np.linalg.solve(X.T @ X + lam * np.eye(d), X.T @ Y)

def prep(S, idx_tr):
    mu = S[idx_tr].mean(0); sd = S[idx_tr].std(0) + 1e-6
    Z = (S - mu) / sd
    return np.hstack([Z, np.ones((len(S), 1), np.float32)])

def scegli_lam(X, Y, tr):
    # validazione interna ad A (ultimo quinto di A), mai su B
    cut = int(len(tr) * 0.8); a, b = tr[:cut], tr[cut:]
    best = None
    for lam in [1e-1, 1, 10, 100, 1000, 1e4]:
        B_ = ridge(X[a], Y[a], lam); s = auc_cols(X[b] @ B_, Y[b])
        if best is None or s > best[0]: best = (s, lam)
    return best[1]

righe = {}
for lg in sys.argv[2:]:
    for l in open(lg):
        if l.startswith('{'):
            r = json.loads(l); righe[(r['d'], r['m'])] = r
ris = []
for (d, m), r in sorted(righe.items(), key=lambda x: (x[0][1], x[0][0])):
    f = f'{cart}/{PREF}_d{d}_m{m}.f32'
    S = np.fromfile(f, np.float32).reshape(T, d).astype(np.float64)
    out_nan = int((~np.isfinite(S)).sum()); S = np.nan_to_num(S)
    trA = np.arange(5, NA); teB = np.arange(NA, T)
    X = prep(S, trA)
    out = dict(r); out['valori_non_finiti'] = out_nan
    aucs = []
    for k in range(5):
        Yk = np.zeros_like(Y0); Yk[k:] = Y0[:T - k]
        tr = trA[trA >= k]
        lam = scegli_lam(X, Yk, tr)
        B_ = ridge(X[tr], Yk[tr], lam)
        aucs.append(auc_cols(X[teB] @ B_, Yk[teB]))
    out['auc_k'] = [round(a, 4) for a in aucs]
    out['capacita'] = round(sum((a - 0.5) / 0.5 for a in aucs), 4)
    # efficienza con poche frasi (k = 0), lambda scelto come sopra sul massimo disponibile
    lam0 = scegli_lam(X, Y0, trA)
    eff = {}
    for n in [50, 100, 300, 1000]:
        tr = trA[:n]; B_ = ridge(X[tr], Y0[tr], lam0 * n / len(trA) + 1e-3)
        eff[n] = round(auc_cols(X[teB] @ B_, Y0[teB]), 4)
    out['auc0_con_n_frasi'] = eff
    # riconoscimento delle frasi che ritornano
    Sn = S / (np.linalg.norm(S, axis=1, keepdims=True) + 1e-12)
    colpi = []
    for t in teB:
        j = conv[t][2]
        if j < 0: continue
        sim = Sn[:NA] @ Sn[t]
        colpi.append(int(np.argmax(sim) == j))
    out['riconoscimento'] = round(float(np.mean(colpi)), 4)
    # dimensione effettiva
    Zc = S[trA] - S[trA].mean(0)
    ev = np.linalg.svd(Zc, compute_uv=False) ** 2   # autovalori della covarianza (a meno del fattore 1/n)
    out['dim_effettiva'] = round(float(ev.sum() ** 2 / (ev ** 2).sum()), 2)
    print(json.dumps(out)); ris.append(out)
json.dump(ris, open(cart + f'/analisi_{PREF}.json', 'w'), indent=1)
