# Joi 6.7 — a chi si riferisce una domanda di seguito? Regola semplice contro modello piccolo, con e senza la memoria del Brain. GPL-3.0.
# Uso: python3 filo_modello.py cartella lingue [semi]      addestra su ConvMix train, misura su dev (il test resta chiuso)
import sys, json, glob, os, numpy as np, torch, torch.nn as nn, collections
torch.set_num_threads(int(os.environ.get('FILI', 2)))
CART, LINGUE = sys.argv[1], sys.argv[2].split(','); SEMI = int(sys.argv[3]) if len(sys.argv) > 3 else 3
def leggi(l, s):
    R = []
    for f in sorted(glob.glob(f'{CART}/{l}_{s}.[0-3].jsonl')):
        for a, b in zip(open(f), open(f.replace('.jsonl', '.ind'))): r = json.loads(a); r['C'] = json.loads(b)['C']; r['L'] = l; R.append(r)
    return R
def luoghi(l, s):
    """dialoghi su nazioni, città, persone di ogni mestiere, aziende (filo_luoghi.js): ciò che ConvMix non ha"""
    R = [json.loads(a) for f in sorted(glob.glob(f'{CART}/luoghi_{l}_{s}.[0-9].jsonl')) for a in open(f)]
    for r in R: r['C'] = [{} for _ in r['T']]; r['L'] = l
    return R
def altre(l, s, quali=('umane', 'canard', 'salti')):
    """6.8: domande di seguito ricavate da domande umane nelle sette lingue (grafo68/strumenti/ellissi.js) e conversazioni di CANARD, in inglese (grafo68/strumenti/canard.js)"""
    if not os.environ.get('ALTRE'): return []
    R = [json.loads(a) for k in quali for f in sorted(glob.glob(f'{CART}/{k}_{l}_{s}.[0-9].jsonl')) for a in open(f)]
    for r in R: r['C'] = [{} for _ in r['T']]; r['L'] = l
    return R
def catene(l, s):
    """domande intere una dopo l'altra (filo_catene.py): nessuna parla di quella di prima"""
    R = [json.loads(a) for f in sorted(glob.glob(f'{CART}/catene_{l}_{s}.[0-9].jsonl')) for a in open(f)]
    for r in R:
        r['C'] = [{} for _ in r['T']]; r['L'] = l
        for q in r['T']: q['intera'] = True
    return R
def migliore(t): return max((x for x in t['dom'] if x['propri']), key=lambda x: x['s'], default=None) or (t['dom'][0] if t['dom'] else None)
def candidati(r, i):
    """le cose nominate prima della domanda i: { entità: indizi }"""
    C = {}
    for k in range(i):
        t = r['T'][k]
        for ruolo, X in ((0, t['dom']), (1, t['rsp'])):
            m = max([x['s'] for x in X], default=0)
            for z, x in enumerate(X):
                c = C.setdefault(x['e'], dict(q=x['q'], n=x['n'], prop=x['propri'], lab=x['lab'], v=[], s=-9, mg=-9)); c['v'].append((k, ruolo, z)); c['s'] = max(c['s'], x['s']); c['mg'] = max(c['mg'], x['s'] - m)
    return C
def oro(r, i, C):
    t = r['T'][i]; o = set(t['oro'])
    if t.get('intera'): return None
    if any(x['q'] in o for x in t['dom']): return None      # si regge da sola
    g = [e for e, c in C.items() if c['q'] in o]; b = [e for e in g if r['C'][i].get(str(e), {}).get('v')]
    return b or g
TIPI = None; NX = 22; CADE = float(os.environ.get('CADE', 0)); MIN_TIPO = float(os.environ.get('MIN_TIPO', 0)); NOME = os.environ.get('NOME', '')      # MIN_TIPO: un genere di cosa conta solo se nei dati è stato la risposta giusta almeno tante volte; CADE: quota dei candidati a cui in addestramento si nasconde il genere
def vocab(R):
    c = collections.Counter(t for r in R for x in r['E'].values() for t in set(x['t'])); return {t: i for i, (t, n) in enumerate(c.most_common(120))}
def esempio(r, i, prima):
    """prima: a chi si è deciso che si riferivano le domande precedenti (entità o None)"""
    t = r['T'][i]; C = candidati(r, i); A = dict((a, np.exp(b)) for a, b in t['A']); H = dict((a, np.exp(b)) for a, b in t['H']); es, X, Ty, B = [], [], [], []
    ult = prima[-1] if prima else None; gen = {x['q'][1:] for x in t['dom']}      # gen: il genere di cosa nominato nella domanda («il film», «la canzone»)
    for e, c in C.items():
        v = c['v']; d = i - max(k for k, _, _ in v); E = r['E'].get(str(e), {'p': {}, 't': []}); pr = {int(a) for a in E['p']}
        f = [any(k == i - 1 and u == 0 for k, u, _ in v), any(k == i - 1 and u == 1 for k, u, _ in v), any(k < i - 1 and u == 0 for k, u, _ in v), any(k < i - 1 and u == 1 for k, u, _ in v), any(k == 0 and u == 0 for k, u, _ in v), d == 1, d == 2, d >= 3,
             min(len(v), 5) / 5, min(z for _, _, z in v) / 8, any(z == 0 for _, _, z in v), c['s'] / 8, c['mg'] / 4, c['n'] / 8, bool(c['prop']), len(c['lab'].split()) / 5, e == ult, e in prima, sum(p for a, p in A.items() if REL[a] in pr), sum(p for a, p in H.items() if REL[a] in pr), min(len(pr), 40) / 40, any(y.split(':')[-1] in gen for y in E['t'])]
        b = r['C'][i].get(str(e), {}).get('b', [0] * 14); X.append([float(x) for x in f]); B.append([max(b[1:3]), max(b[3:5]), max(b[5:7]), sum(b[1:14]), max(b[1:14]), b[1], b[2]]); Ty.append([TIPI[x] for x in E['t'] if x in TIPI][:6]); es.append(e)
    d = t['dom']; q = [max([x['s'] for x in d], default=0) / 8, max([x['s'] for x in d if x['propri']], default=0) / 8, len(d) / 8, t['sa'], len(t['t'].split()) / 10, i == 1]
    return dict(es=es, X=X, B=B, T=Ty, q=[float(x) for x in q], v=t['v'], y=None)
class Rete(nn.Module):
    def __init__(s, nx, nq, brain, h=int(os.environ.get("H", 48))):
        super().__init__(); s.brain = brain; s.t = nn.Embedding(121, 24, padding_idx=120); s.v = nn.Linear(192, 24); s.dv = nn.Dropout(.2); k = nx + (7 if brain else 0) + 24 + 24 + nq; s.c = nn.Sequential(nn.Linear(k + 24, h), nn.GELU(), nn.Dropout(.15), nn.Linear(h, 1)); s.n = nn.Sequential(nn.Linear(nq + 24 + 2, 24), nn.GELU(), nn.Linear(24, 1))
    def forward(s, X, B, T, q, v, m):
        t = s.t(T).sum(2); w = torch.tanh(s.v(s.dv(v)) * 3); W = w[:, None].expand(-1, X.shape[1], -1); Q = q[:, None].expand(-1, X.shape[1], -1); z = [X] + ([B] if s.brain else []) + [t, W, t * W, Q]; c = s.c(torch.cat(z, -1)).squeeze(-1).masked_fill(~m, -1e9)
        r = torch.stack([(X[..., 18] * m).max(1)[0], (X[..., 21] * m).max(1)[0]], 1); return torch.cat([s.n(torch.cat([q, w, r], -1)), c], 1)     # posto 0: si regge da sola
def fascio(L):
    n = max(len(x['es']) for x in L) or 1; b = len(L); X = torch.zeros(b, n, NX); B = torch.zeros(b, n, 7); T = torch.full((b, n, 6), 120); m = torch.zeros(b, n, dtype=torch.bool); Y = torch.zeros(b, n + 1)
    for i, x in enumerate(L):
        k = len(x['es']);
        if k: X[i, :k] = torch.tensor(x['X']); B[i, :k] = torch.tensor(x['B']); m[i, :k] = True
        for j, t in enumerate(x['T']): T[i, j, :len(t)] = torch.tensor(t, dtype=torch.long)
        for y in x['y'] or []: Y[i, y] = 1
    return [X, B, T, torch.tensor([x['q'] for x in L]), torch.tensor([x['v'] for x in L]), m, Y]
def sole(l, s):
    f = f'{CART}/sole_{l}_{s}.jsonl'; return [json.loads(x)['T'][0] for x in open(f)] if os.path.exists(f) else []
def attacca(R, S, n, prima, g):
    """n domande che si reggono da sole dopo una storia presa a caso"""
    O = []
    for z in S * 9:
        if len(O) >= n: break
        k = int(g.integers(len(R))); r = R[k]; i = int(g.integers(1, len(r['T']))); q = dict(r); q['T'] = r['T'][:i] + [z]; q['C'] = r['C'][:i + 1];      # la memoria del Brain è quella vera dopo la stessa storia: lasciarla a zero la farebbe riconoscere
        x = esempio(q, i, prima[k][:i]); x['y'] = [0]; x['k'] = (k, -i); O.append(x)
    return O
def cuci(A, i, B):
    """si cambia argomento: i turni della conversazione A fino a i, poi tutta la B; da = dove comincia la B"""
    return dict(T=A['T'][:i] + B['T'], C=A['C'][:i] + B['C'], E={**A['E'], **B['E']}, da=i, L=B['L'])
def cucite(R, seme, S=()):
    """prima di ogni conversazione di R (e di ogni catena di S) un pezzo di un'altra, presa da R o da S"""
    g = np.random.default_rng(seme); O = []
    for B in list(R) + list(S): Z = S if len(S) and g.random() < .5 else R; A = Z[int(g.integers(len(Z)))]; O.append((A, int(g.integers(1, len(A['T']) + 1)), B))
    return O
def crea(R, scelte=None, caso=None, S=(), CAT=()):
    """tutti gli esempi; scelte[(conv, i)] = riferimento deciso dal modello di prima (se no, quello vero)"""
    O = []; g = np.random.default_rng(5); PR = []
    for n, r in enumerate(R):
        prima = []
        for i in range(len(r['T'])):
            if i: 
                x = esempio(r, i, prima); o = oro(r, i, candidati(r, i)); x['y'] = [0] if o is None else [1 + x['es'].index(e) for e in o]; x['k'] = (n, i); O.append(x)
            else: o = None
            t = r['T'][i]; suo = next((x['e'] for x in t['dom'] if x['q'] in t['oro']), None); s = suo if o is None else (o[0] if o else None)
            if scelte and (n, i) in scelte: s = scelte[(n, i)]
            prima.append(s)
        PR.append(prima)
        if caso:      # si cambia argomento: la prima domanda di un'altra conversazione dopo questa storia
            z = R[int(g.integers(len(R)))]; i = int(g.integers(1, len(r['T']))); q = dict(r); q['T'] = r['T'][:i] + [z['T'][0]]; q['C'] = r['C'][:i] + [r['C'][i]]; x = esempio(q, i, prima[:i]); x['y'] = [0]; x['k'] = (n, -i); O.append(x)
    for c, r in enumerate(CAT):
        pr = [(m['e'] if m else None) for m in map(migliore, r['T'])]; PR.append(pr)
        for i in range(1, len(r['T'])): x = esempio(r, i, pr[:i]); x['y'] = [0]; x['k'] = (c, i); O.append(x)
    pos = {id(r): n for n, r in enumerate(list(R) + list(CAT))}
    for A, i, B in cucite(R, 11, CAT):      # le stesse domande di B dopo che si era parlato d'altro (A): la prima si regge da sola, le altre parlano di cose di B
        r = cuci(A, i, B); pr = PR[pos[id(A)]][:i] + PR[pos[id(B)]]; n = pos[id(B)]
        for j in range(len(B['T'])):
            x = esempio(r, i + j, pr[:i + j]); o = oro(r, i + j, candidati(r, i + j)) if j else None; x['y'] = [0] if o is None else [1 + x['es'].index(e) for e in o]; x['k'] = (n, i + j); O.append(x)
    return O + attacca(R, list(S), 2 * len(R), PR, g)
def addestra(O, brain, seme, giri=6):
    """O: esempi già in tensori (fascio di tutti), così i giri costano poco"""
    torch.manual_seed(seme); M = Rete(NX, 6, brain); X = O; buoni = torch.nonzero(X[6].sum(1) > 0).squeeze(1); lun = X[5].sum(1); n = len(buoni); lotto = 128; op = torch.optim.AdamW(M.parameters(), 3e-3, weight_decay=.02); sch = torch.optim.lr_scheduler.OneCycleLR(op, 5e-3, total_steps=giri * (n // lotto + 1)); g = torch.Generator().manual_seed(seme)
    for _ in range(giri):
        pm = buoni[torch.randperm(n, generator=g)]; pm = torch.cat([z[lun[z].argsort()] for z in pm.split(lotto * 40)]); LO = list(pm.split(lotto))      # lotti di storie lunghe uguali: meno posti vuoti, metà del tempo
        for ix in (LO[i] for i in torch.randperm(len(LO), generator=g).tolist()):
            k = max(1, int(lun[ix].max())); M.train(); T = X[2][ix, :k].long(); T = T.masked_fill((torch.rand(T.shape[:2], generator=g) < CADE)[..., None], 120); z = torch.log_softmax(M(X[0][ix, :k].float(), X[1][ix, :k].float(), T, X[3][ix].float(), X[4][ix].float(), X[5][ix, :k]), 1); l = -torch.logsumexp(z.masked_fill(X[6][ix, :k + 1] == 0, -1e9), 1).mean(); op.zero_grad(); l.backward(); op.step(); sch.step()
    return M.eval()
def decidi(Ms, R):
    """in sequenza, con le proprie decisioni come storia; torna { (conv, i): (scelta o None, probabilità, che si regge) }"""
    P = {}; prima = [[] for _ in R]
    for i in range(max(len(r['T']) for r in R)):
        L, K = [], []
        for n, r in enumerate(R):
            if i >= len(r['T']): continue
            t = r['T'][i]; suo = max((x for x in t['dom'] if x['propri']), key=lambda x: x['s'], default=None) or (t['dom'][0] if t['dom'] else None)
            if i == 0: prima[n].append(suo['e'] if suo else None); continue
            x = esempio(r, i, prima[n]); x['y'] = []; L.append(x); K.append((n, suo['e'] if suo else None))
        if L:
            with torch.no_grad(): X = fascio(L); z = sum(torch.softmax(M(*X[:6]), 1) for M in Ms) / len(Ms)
            for x, (n, suo), p in zip(L, K, z.numpy()): j = int(p.argmax()); e = x['es'][j - 1] if j else None; P[(n, i)] = (e, float(p[j]), float(p[0]), x['es'][int(p[1:].argmax())] if len(x['es']) else None); prima[n].append(e if e is not None else suo)
    return P
def voto(R, P):
    c = collections.Counter()
    for n, r in enumerate(R):
        for i in range(r.get('da', 0) + 1, len(r['T'])):
            C = candidati(r, i); o = oro(r, i, C); e = P[(n, i)][0]; t = r['T'][i]
            if o is None: c['sola'] += 1; c['sola_ok'] += e is None; continue
            c['seguito'] += 1; q = C[e]['q'] if e is not None else None; c['ok'] += q in t['oro']; c['raggiungibili'] += bool(o); c['buona'] += e in o
    return dict(seguito=c['seguito'], giusto=round(c['ok'] / c['seguito'], 4), giusto_legato=round(c['buona'] / c['seguito'], 4), tetto=round(c['raggiungibili'] / c['seguito'], 4), sola=c['sola'], sola_ok=round(c['sola_ok'] / max(1, c['sola']), 4))
def regola(R, soglia=7, primo=False):
    """B1: l'argomento è il nome proprio meglio riconosciuto dell'ultima domanda che ne aveva uno (o della prima); niente di imparato"""
    P = {}
    for n, r in enumerate(R):
        arg = None
        for i, t in enumerate(r['T']):
            suo = max((x for x in t['dom'] if x['propri']), key=lambda x: x['s'], default=None)
            if i: s = suo if suo and suo['s'] > soglia else None; P[(n, i)] = (None if s or arg is None else arg, 1, 0)
            if suo and (i == 0 or not primo and suo['s'] > soglia): arg = suo['e']
    return P
import gzip, struct
b = gzip.open(os.environ.get('TESTE', '/home/user/v659/pagina/teste.bin.gz')).read(); n = struct.unpack('<I', b[:4])[0]; REL = json.loads(b[4:4 + n])['rel']
def unisci(V):
    k = max(v[0].shape[1] for v in V); O = []      # un indizio alla volta, lasciando andare i pezzi già copiati
    for h, val in ((0, 0), (1, 0), (2, 120), (3, None), (4, None), (5, False), (6, 0)):
        n = k + (h == 6) if val is not None and not (h == 1 and V[0][1].shape[1] == 1) else None; F = (sum(len(v[h]) for v in V),) + ((n,) + tuple(V[0][h].shape[2:]) if n else tuple(V[0][h].shape[1:])); Z = torch.full(F, val or 0, dtype=V[0][h].dtype); p = 0
        for v in V: x = v[h]; Z[(slice(p, p + len(x)), slice(0, x.shape[1]))] = x; p += len(x); v[h] = None
        O.append(Z)
    return O
def lavoro(a):
    global TIPI
    l, sc, tipi = a; TIPI = tipi; torch.set_num_threads(1); R = leggi(l, 'train') + luoghi(l, 'train') + altre(l, 'train'); O = crea(R, sc, 1, sole(l, 'train'), catene(l, 'train')); k = [x['k'][0] % 2 for x in O]; X = fascio(O); del O, R; X[0] = X[0].half(); X[3] = X[3].half(); X[4] = X[4].half(); X[6] = X[6].half(); X[2] = X[2].to(torch.uint8); X[1] = X[1] if os.environ.get('BRAIN', '1') == '1' else X[1][:, :1]; return [x.numpy() for x in X], k      # i dati di tutte le lingue stanno in memoria insieme: numeri piccoli in un byte, indizi del Brain solo se servono
def decidi_l(a):
    global TIPI
    l, S, tipi, brain, s = a; TIPI = tipi; torch.set_num_threads(1); R = leggi(l, s) + (luoghi(l, s) + altre(l, s) if s == 'train' else []); Ms = []
    for x in S: M = Rete(NX, 6, brain); M.load_state_dict(x); Ms.append(M.eval())
    if s == 'train':
        sc = {}
        for k in (0, 1): sub = [n for n in range(len(R)) if n % 2 != k]; P = decidi([Ms[k]], [R[n] for n in sub]); sc.update({(sub[n], i): v[0] for (n, i), v in P.items() if v[0] is not None})
        return l, sc
    Q = [cuci(*x) for x in cucite(R, 12)]; PQ = decidi(Ms, Q); vq = voto(Q, PQ); P = decidi(Ms, R); v = voto(R, P); v['cambia'] = {k: vq[k] for k in ('giusto_legato', 'sola_ok')} | {'prima_ok': round(float(np.mean([PQ[(n, r['da'])][2] >= .3 for n, r in enumerate(Q)])), 4)};      # dopo un cambio d'argomento
    g = np.random.default_rng(3); PR = [[P[(n, i)][0] if i and P[(n, i)][0] is not None else None for i in range(len(r['T']))] for n, r in enumerate(R)]; Z = attacca(R, sole(l, s), 900, PR, g); v['sole'] = {}
    if Z:
        with torch.no_grad(): X = fascio(Z); z = (sum(torch.softmax(M(*X[:6]), 1) for M in Ms) / len(Ms)).numpy()
        for so in (.5, .3, .2, .1): v['sole'][so] = round(float(np.mean(z[:, 0] < so)), 4)      # riscritte per sbaglio, se si riscrive quando P(si regge da sola) < so
    LU = luoghi(l, s); v['luoghi'] = voto(LU, decidi(Ms, LU))['giusto_legato'] if LU else None; [v.update({k: voto(X, decidi(Ms, X))}) for k in ('umane', 'canard', 'salti') for X in [altre(l, s, (k,))] if X]; KA = catene(l, s); PK = decidi(Ms, KA) if KA else {}; v['catene'] = {so: round(float(np.mean([x[2] < so for x in PK.values()])), 4) for so in (.5, .3, .2, .1, .05)} if KA else {}      # domande intere in fila riscritte per sbaglio
    c = {so: [0, 0, 0] for so in (.5, .3, .2, .1, .05)}
    for n, r in enumerate(R):
        for i in range(1, len(r['T'])):
            C = candidati(r, i); o = oro(r, i, C); _, p, p0, e = P[(n, i)]
            if o is None: continue
            for so in c: c[so][0] += 1; u = p0 < so; c[so][1] += u; c[so][2] += u and e in o
    json.dump({f'{n}_{i}': (int(P[(n, i)][0] in (oro(r, i, candidati(r, i)) or [])) if oro(r, i, candidati(r, i)) is not None else -1, round(P[(n, i)][1], 4), P[(n, i)][0] is not None) for n, r in enumerate(R) for i in range(1, len(r['T']))}, open(f'{CART}/esiti_{int(brain)}{NOME}_{l}_{s}.json', 'w'))
    v['riscritte'] = {so: (round(b / a, 3), round(d / max(1, b), 3)) for so, (a, b, d) in c.items()}; return l, v      # quota riscritta, quota giusta fra le riscritte
if __name__ == '__main__':
    from multiprocessing import get_context; GIRI = int(os.environ.get('GIRI', 6)); PO = get_context('spawn').Pool(int(os.environ.get('PROC', 3)), maxtasksperchild=1); TR = sum([leggi(l, 'train') + luoghi(l, 'train') + altre(l, 'train') for l in LINGUE], []); TIPI = vocab(TR); json.dump(TIPI, open(f'{CART}/tipi{NOME}_tutti.json', 'w')); nt = len(TR); del TR
    def dati(sc=None):
        V, lato = [], []
        for v, k in PO.imap(lavoro, [(l, sc and sc[l], TIPI) for l in LINGUE], 1): V.append([torch.from_numpy(x) for x in v]); lato += k
        return unisci(V), torch.tensor(lato)
    XF = f'{CART}/X_{"".join(LINGUE)}.pt'      # i tensori del secondo giro si tengono, per riprovare senza rifarli
    if os.environ.get('RIUSA') and os.path.exists(XF): X = torch.load(XF); torch.set_num_threads(int(os.environ.get('FILI', 4)))
    else:
        X, lato = dati(); print(nt, 'conversazioni', len(lato), 'esempi', flush=True); torch.set_num_threads(4)
        # le decisioni «di prima» come le prenderebbe il modello stesso: due metà, ognuna decisa dal modello dell'altra
        M = [addestra([x[lato == k] for x in X], False, 90 + k, 2).state_dict() for k in (0, 1)]; sc = dict(PO.map(decidi_l, [(l, M, TIPI, False, 'train') for l in LINGUE], 1)); del X; X, _ = dati(sc); os.environ.get('SALVA') and torch.save(X, XF); print('secondo giro', flush=True)
    if MIN_TIPO:      # ConvMix parla solo di libri, film, musica, TV e calcio: senza questo la rete impara che pittori, città e nazioni non sono mai la risposta
        c = torch.zeros(121)
        for i in range(0, len(X[2]), 4096): c += torch.bincount(X[2][i:i + 4096].long()[X[6][i:i + 4096, 1:] > 0].reshape(-1), minlength=121).float()
        via = c < MIN_TIPO; via[120] = False
        for i in range(0, len(X[2]), 4096): z = X[2][i:i + 4096]; z[via[z.long()]] = 120
        TIPI = {k: v for k, v in TIPI.items() if not via[v]}; json.dump(TIPI, open(f'{CART}/tipi{NOME}.json', 'w')); print('generi tenuti', len(TIPI), flush=True)
    for brain in ((False, True) if os.environ.get('BRAIN', '1') == '1' else (False,)):
        Ms = torch.load(f'{CART}/modello_{int(brain)}{NOME}.pt') if os.environ.get('SOLO_MISURA') else [addestra(X, brain, s, GIRI).state_dict() for s in range(SEMI)]; torch.save(Ms, f'{CART}/modello_{int(brain)}{NOME}.pt'); torch.set_num_threads(1); T = PO.map(decidi_l, [(l, Ms, TIPI, brain, 'dev') for l in LINGUE], 1); torch.set_num_threads(4)
        for l, v in T: print('con Brain' if brain else 'senza    ', l, v, flush=True)
        print('con Brain' if brain else 'senza    ', 'media', round(float(np.mean([v['giusto_legato'] for _, v in T])), 4), 'dopo un cambio d’argomento', round(float(np.mean([v['cambia']['giusto_legato'] for _, v in T])), 4), flush=True)
