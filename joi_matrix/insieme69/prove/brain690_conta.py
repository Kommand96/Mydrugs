# Joi 6.9 — segnali del Brain e memoria del contenuto (AUC: dallo stato si ritrova la frase di k turni fa fra tutte le altre?), 6.8 contro 6.9, a coppie sugli stessi individui. Uso: brain690_conta.py cartella conversazione.json semi…. GPL-3.0.
import numpy as np, json, sys
U, C, G = sys.argv[1], json.load(open(sys.argv[2]))['conv'], sys.argv[3:]
def impronta(t, m=512):      # sacchetto di parole e trigrammi, proiezione a caso: non è la codifica usata dal Brain
    import zlib; v = np.zeros(m); t = ' ' + t.lower() + ' '
    for g in t.split() + [t[i:i+3] for i in range(len(t)-2)]: h = zlib.crc32(g.encode()); v[h % m] += 1 if h >> 31 else -1
    return v / (np.linalg.norm(v) + 1e-9)
def auc(S, V, k):
    n = len(S); X, Y = S[k:], V[:n-k]; h = len(X) // 2; X = (X - X[:h].mean(0)) / (X[:h].std(0) + 1e-3); K = X[:h] @ X[:h].T; A = np.linalg.solve(K + X.shape[1] * .3 * np.eye(h), Y[:h] - Y[:h].mean(0)); P = X[h:] @ X[:h].T @ A; T = Y[h:] - Y[:h].mean(0)
    P /= np.linalg.norm(P, axis=1, keepdims=True); T /= np.linalg.norm(T, axis=1, keepdims=True); M = P @ T.T; d = np.diag(M)[:, None]; m = len(M); return ((M < d).sum() + .5 * ((M == d).sum() - m)) / (m * (m - 1))
R = {'68': [], '69': []}; Q = {'68': [], '69': []}
for v in R:
    for g in G:
        J = json.load(open(f'{U}/b{g}_{v}.json')); S = np.fromfile(f'{U}/b{g}_{v}.f32', np.float32).reshape(J['n'], J['D']).astype(np.float64); V = np.array([impronta(u) for u, _ in C[:J['n']]]); R[v].append([auc(S, V, k) for k in (0, 1, 2, 4)] + [auc(S[:, :1024], V, k) for k in (0, 1)]); Q[v].append(np.array(J['R']))
a, b = np.array(R['68']), np.array(R['69'])
for i, n in enumerate(('questa frase', '1 turno fa', '2 turni fa', '4 turni fa', 'solo i 1024, questa', 'solo i 1024, 1 fa')): d = b[:, i] - a[:, i]; print(f'AUC {n:20s} 6.8 {a[:,i].mean():.3f}  6.9 {b[:,i].mean():.3f}  differenza {d.mean():+.4f} ± {d.std(ddof=1)/len(d)**.5:.4f}')
for i, n in enumerate(('salienza', 'energia', 'converge', 'tensione', 'continuità', 'norma', 'errore', 'anomalia', 'salienza propria')):
    f = lambda v: np.concatenate([q[10:, i] for q in Q[v]]); print(f'{n:17s}' + '   '.join(f'{v}: media {f(v).mean():.3f} [10% {np.quantile(f(v),.1):.2f} · 90% {np.quantile(f(v),.9):.2f}]' for v in ('68', '69')))
print('energia al turno 10/40/100/fine:', [round(float(np.mean([q[min(t, len(q)-1), 1] for q in Q['69']])), 2) for t in (10, 40, 100, 999)])
