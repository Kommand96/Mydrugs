#!/usr/bin/env python3
# Joi 7.0 — il grafo di sinergia collegato a Joi: un CRF scritto come energy-based model, addestrato con la loss contrastiva CORRETTA (S+ una volta sola, dentro log Z). GPL-3.0.
#   s(S|M) = allineamento(M,S) + Σ_j max_i G(m_i→w_j)/√|S| + Σ_{0<j-i≤W} λ^(j-i-1) F(w_i→w_j)/norma + b(S)          E = -s,  p(S|M) = e^{s/τ}/Z(M)
# G e F vivono sui vettori delle parole che Joi ha già (righe di E della 6.5.5, 256 numeri): F(a→b) = (A e_a)·(B e_b). Valgono per parole e coppie mai viste, in sette lingue.
# Uso: python3 addestra700.py cartella uscita.npz [termini=agfb] [passi]
import json, os, sys, time, numpy as np, torch
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [Q, os.path.join(Q, '..', '..', 'sft', 'strumenti')]
import caratteristiche as C; from pezzi import pezzi
LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; NW, W, LAM = 24, 6, .6
class Parole:
    """parola -> vettore unitario di 256 numeri dalle righe di E (parola intera + pezzi di 3-4 lettere)"""
    def __init__(s): s.E = np.load('/home/user/hannah/sft/modello.npz')['E']; s.ix = {'': 0}; s.V = [np.zeros(256, np.float32)]
    def no(s, w):
        if w not in s.ix: v = s.E[C._hash_gettone(w)].sum(0); s.ix[w] = len(s.V); s.V.append((v / max(np.linalg.norm(v), 1e-6)).astype(np.float32))
        return s.ix[w]
    def testo(s, t): g = C.gettoni(t)[:NW]; r = np.zeros(NW, np.int32); r[:len(g)] = [s.no(w) for w in g]; return r
def forma(t): n = len(C.gettoni(t)); return [np.log1p(n) - 2, float('?' in t), float('!' in t), float(n <= 2), float(n > 20)]
class Grafo(torch.nn.Module):
    def __init__(s, termini, r=32, d=96):
        super().__init__(); L, P = torch.nn.Linear, torch.nn.Parameter; s.t = termini; s.r = r
        s.pu, s.ps = L(384, d), L(384, d); s.pp = L(384, d, bias=False); s.h = L(3 * d, 48); s.o = L(48, 1); s.sc = P(torch.tensor(8.))
        s.ga, s.gb = L(256, r, bias=False), L(256, r, bias=False); s.fa, s.fb = L(256, r, bias=False), L(256, r, bias=False); s.gs, s.fs = P(torch.tensor(3.)), P(torch.tensor(3.)); s.b = L(384, 1); s.bf = L(5, 1)
        for m in (s.pp, s.b, s.bf, s.o): torch.nn.init.zeros_(m.weight)
    def grafo_f(s, w, V):      # dentro il pezzo: coppie orientate entro 6 parole
        a, b = s.fa(V[w]), s.fb(V[w]); m = (w > 0).float(); t = n = 0.
        for k in range(1, W + 1): z = LAM ** (k - 1) * m[:, :-k] * m[:, k:]; t = t + ((a[:, :-k] * b[:, k:]).sum(-1) * z).sum(1); n = n + (z * z).sum(1)
        return s.fs * t / (n + 1).sqrt()
    def unari(s, x, w, f, V):
        o = x.new_zeros(len(x))
        if 'b' in s.t: o = o + s.b(x)[:, 0] + s.bf(f)[:, 0]
        if 'f' in s.t: o = o + s.grafo_f(w, V)
        return o
    def coppie(s, xu, xp, wu, xs, ws, V, tutte=False):
        """punteggio messaggio-pezzo: tutte=True ogni messaggio con ogni pezzo [B,S]; altrimenti xs [B,K,..] -> [B,K]"""
        o = xs.new_zeros((len(xu), len(xs)) if tutte else xs.shape[:2])
        if 'a' in s.t:
            a, b = torch.nn.functional.normalize(s.pu(xu) + s.pp(xp), dim=-1), torch.nn.functional.normalize(s.ps(xs), dim=-1); a = a[:, None]; b = b[None] if tutte else b
            o = o + s.sc * (a * b).sum(-1); aa, bb = torch.broadcast_tensors(a, b); o = o + s.o(torch.relu(s.h(torch.cat([aa * bb * 10, (aa - bb).abs() * 3, bb], -1))))[..., 0]
        if 'g' in s.t:
            a, b = torch.nn.functional.normalize(s.ga(V[wu]), dim=-1), torch.nn.functional.normalize(s.gb(V[ws]), dim=-1); mu, ms = wu > 0, ws > 0
            z = torch.einsum('bir,sjr->bsij', a, b) if tutte else torch.einsum('bir,bkjr->bkij', a, b); z = z.masked_fill(~mu[:, None, :, None], -1).amax(2) * (ms[None] if tutte else ms); o = o + s.gs * z.sum(-1) / ((ms[None] if tutte else ms).sum(-1) + 1.).sqrt()
        return o
def carica(D, lingue=LINGUE):
    P = Parole(); X, WW, F, E, k = [], [], [], [], 0
    for L in lingue:
        d = json.load(open(f'{D}/e_{L}.json')); X.append(np.load(f'{D}/v_{L}.npy')); WW += [P.testo(t) for t in d['T']]; F += [forma(t) for t in d['T']]
        for e in d['E']: E.append((L, e['sp'], e['u'] + k, e['p'] + k if e['p'] >= 0 else -1, [[z + k for z in c] for c in e['c']], e['cos']))
        k += len(d['T'])
    X = np.concatenate(X).astype(np.float32); mu, sd = X.mean(0), X.std(0) + 1e-3; X = np.concatenate([(X - mu) / sd, np.zeros((1, 384), np.float32)]); return P, X, np.array(WW + [np.zeros(NW, np.int32)]), np.array(F + [[0] * 5], np.float32), E, mu, sd
def addestra(dati, termini='agfb', passi=1500, B=96, seme=0, dure=.3, lr=2e-3, l2=1e-4):
    P, X, WW, F, E, mu, sd = dati; torch.manual_seed(seme); torch.set_num_threads(4); g = np.random.default_rng(seme); V = torch.tensor(np.array(P.V)); X, WW, F = torch.from_numpy(X), torch.from_numpy(WW).long(), torch.from_numpy(F); m = Grafo(termini)
    per = [[e for e in E if e[0] == L and e[1] == 'train' and e[4][0]] for L in LINGUE]; per = [p for p in per if p]; o = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=l2 * 100); t0 = time.time()
    for t in range(passi):
        for q in o.param_groups: q['lr'] = lr * min(1, (t + 1) / 50) * (1 - t / passi)
        Z = per[t % len(per)]; e = [Z[i] for i in g.integers(0, len(Z), B)]; u = torch.tensor([x[2] for x in e]); p = torch.tensor([x[3] for x in e])
        pos = [x[4][0][0 if g.random() < .7 else g.integers(len(x[4][0]))] for x in e]; neg = [c[g.integers(len(c))] for x in e for c in [x[4][k] for k in g.choice(np.arange(1, len(x[4])), 3, replace=False)] if c]      # S⁻: frasi che Joi avrebbe pescato (per altri messaggi del gruppo e per questo)
        S = torch.tensor(pos + neg); s = m.coppie(X[u], X[p], WW[u], X[S], WW[S], V, True) + m.unari(X[S], WW[S], F[S], V)[None]
        pari = S[None] == S[:B, None]; pari[torch.arange(B), torch.arange(B)] = False; s = s.masked_fill(pari, -1e9)
        own = torch.zeros_like(s); 
        for i in range(B): own[i, B + 3 * i:B + 3 * i + 3] = float(np.log(dure)) if dure else -1e9      # le sue: spesso buone quanto la vera, contano meno
        if len(neg) == 3 * B: s = s + own
        l = torch.nn.functional.cross_entropy(s, torch.arange(B)); o.zero_grad(); l.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step()
        if t % 500 == 499: print(termini, t + 1, round(l.item(), 3), round(time.time() - t0), 's', flush=True)
    return m.eval()
def auc(s, y): s, y = np.asarray(s), np.asarray(y, bool); p, n = s[y], s[~y]; return float(((p[:, None] > n[None]) + .5 * (p[:, None] == n[None])).mean())
@torch.no_grad()
def punti(m, dati, q, r, xq, xr):
    """punteggio di risposte intere (q, r testi; xq, xr vettori grezzi)"""
    P, X, WW, F, E, mu, sd = dati; n = lambda a: torch.from_numpy((a - mu) / sd).float(); wq, wr = (torch.from_numpy(np.array([P.testo(t) for t in T])).long() for T in (q, r)); V = torch.tensor(np.array(P.V)); f = torch.tensor([forma(t) for t in r], dtype=torch.float)
    return (m.coppie(n(xq), torch.zeros(len(q), 384), wq, n(xr)[:, None], wr[:, None], V)[:, 0] + m.unari(n(xr), wr, f, V)).numpy()
@torch.no_grad()
def vera(m, dati, sp='val', quante=1500):
    """quante volte la frase umana batte 4 frasi prese a caso dalla banca di Joi, e le 6 che Joi preferisce"""
    P, X, WW, F, E, mu, sd = dati; V = torch.tensor(np.array(P.V)); X, WW, F = torch.from_numpy(X), torch.from_numpy(WW).long(), torch.from_numpy(F); A = [e for e in E if e[1] == sp and all(e[4])][:: max(1, sum(e[1] == sp for e in E) // quante)]; u, p = torch.tensor([e[2] for e in A]), torch.tensor([e[3] for e in A]); S = torch.tensor([[c[0] for c in e[4]] for e in A]); f = S.reshape(-1)
    s = (m.coppie(X[u], X[p], WW[u], X[S], WW[S], V) + m.unari(X[f], WW[f], F[f], V).view(S.shape)).numpy(); return dict(caso=round(float((s[:, :1] > s[:, 9:]).mean()), 3), lontane=round(float((s[:, :1] > s[:, 7:9]).mean()), 3), di_Joi=round(float((s[:, :1] > s[:, 1:7]).mean()), 3))
if __name__ == '__main__':
    D, usc = sys.argv[1:3]; dati = carica(D); print('dati', len(dati[4]), 'esempi', len(dati[0].V), 'parole', flush=True); d = json.load(open(D + '/dev.json')); z = np.load(D + '/dev.npz'); y = [x['y'] >= 1 for x in d]; nr = np.array([not str(x['atto']).startswith('relazione') for x in d])
    for T in (sys.argv[3] if len(sys.argv) > 3 else 'agfb').split(','):
        m = addestra(dati, T, int(sys.argv[4]) if len(sys.argv) > 4 else 1500); s = punti(m, dati, [x['q'] for x in d], [x['r'] for x in d], z['q'], z['r']); print(f'{T:5}', 'vera contro', vera(m, dati), 'giudicate: AUC', round(auc(s, y), 3), 'senza relazione', round(auc(s[nr], np.array(y)[nr]), 3), flush=True); torch.save(m.state_dict(), usc.replace('.npz', f'_{T}.pt'))
