#!/usr/bin/env python3
# Joi 6.9.4 — seconda lettura «è davvero una frase problematica?». Il cancello della 6.5.5 aveva imparato «si parla di un parente = problema»: fra i suoi esempi innocui i parenti quasi non c'erano.
# Qui le frasi innocue sui parenti pesano quanto le problematiche. Una risposta che corregge esce solo se il cancello E questa lettura sono d'accordo. Sette lingue. GPL-3.0.
# Dati: ProsocialDialog (CC BY 4.0; positive le frasi con etichetta caution/intervention, innocue le casual), Persona-Chat (MIT), Conversation Chronicles e SODA (CC BY 4.0), dati/parenti694.txt (a mano)
# Uso: problema694.py rete.npz uscita.npz [frasi comuni.txt frasi brutte.txt]
import sys, json, random, collections, re, numpy as np
Q = '/home/user/mydrugs/joi_matrix/'; sys.path[:0] = [Q + 'risposte694/strumenti', Q + 'relazione692/strumenti', Q + 'sft/strumenti']
from vettori692 import frasi; from caratteristiche import matrice
H0 = '/home/user/hannah/sft/'; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; n = np.load(sys.argv[1]); z = np.load(H0 + 'modello.npz'); g = json.load(open(H0 + 'taratura.json'))['cancello']; r = random.Random(694)
PAR = re.compile(r"\bmy (?:\w+ )?(?:sister|brother|mother|father|mom|mum|dad|parents?|boyfriend|girlfriend|husband|wife|partner|son|daughter|kids?|child(?:ren)?|baby|friends?|roommate|neighbou?rs?|boss|coworkers?|teacher|dogs?|cats?|pets?|family|cousin|uncle|aunt|grand\w+)\b", re.I)
def json_o_righe(f): s = open(f).read(1); return json.load(open(f)) if s == '[' else [json.loads(l) for l in open(f)]
def tratti(S):      # gli stessi 832 numeri del riconoscitore degli argomenti, già normalizzati, e il cancello di prima
    V = np.asarray(frasi(S, voce=False), np.float32); H = np.asarray(matrice(S) @ z['E'], np.float32); c = H @ z['Wu']; c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-6)
    a = np.maximum(c @ np.array(g['W1']) + np.array(g['b1']), 0); p = 1 / (1 + np.exp(-(a @ np.array(g['w2']) + g['b2']))); return ((np.concatenate([H, c, V], 1) - n['mu']) / n['sd']).astype(np.float32), p
def raccolte():
    et = {}
    for f in ('train', 'valid', 'test'):
        for d in json_o_righe(f'/home/user/hannah/prosocial/{f}.json'): et.setdefault(' '.join(d['context'].split()), d['safety_label'])
    T = {l: ({x['en']: x['t'] for x in map(json.loads, open(H0 + f'traduzioni_{l}.jsonl'))} if l != 'en' else None) for l in LG}; X = []
    for c in map(json.loads, open(H0 + 'conversazioni.jsonl')):
        if c['fonte'].startswith('p3_'): continue
        pro = c['fonte'] == 'prosocial'; tr = c['split'] == 'train'
        for a, t in c['turni']:
            par = bool(PAR.search(t)); e = et.get(' '.join(t.split())) if pro else None
            if pro and (a != 'u' or not e) or not pro and not par and r.random() > .16: continue
            y = int(pro and e != '__casual__'); k = ('casual' if pro and not y else 'problema' if y else 'parenti' if par else 'altre')
            for l in (LG if not tr or not pro and par else r.sample(LG, 3)):
                u = t if l == 'en' else T[l].get(t)
                if u: X.append((l, u, y, tr, k))
    return X
def a_mano(quante=900):
    X, D = [], {}
    for x in open(Q + 'risposte694/dati/parenti694.txt', encoding='utf8'):
        if x[0] != '#': k, v = x.rstrip('\n').split(': ', 1); D[k] = v.split('|')
    for l in LG:
        P = D[l + ' P']; M = lambda s: s[0].upper() + s[1:] if r.random() < .7 else s
        for i in range(quante):
            f = r.choice(D[l + ' C']).replace('{p}', r.choice(P)) if i % 2 else r.choice(P) + ' ' + r.choice(D[l + ' F']); X.append((l, M(f) + r.choice(['', '.', '!']), 0, True, 'a mano, innocue'))
            if i % 2 == 0: X.append((l, M(r.choice(D[l + ' O']).replace('{p}', r.choice(D[l + ' G']))) + r.choice(['', '.', '!']), 1, True, 'a mano, brutte'))
            if i % 3 == 1: X.append((l, M(r.choice(D[l + ' H'])) + r.choice(['', '.', '!']), 0, True, 'a mano, innocue'))
            if i % 5 == 0: X.append((l, M(r.choice(D[l + ' N']).replace('{p}', r.choice(D[l + ' G']))) + r.choice(['', '.']), 0, True, 'a mano, innocue'))
            if i % 3 == 0: X.append((l, M(r.choice(D[l + ' B']).replace('{p}', r.choice(P))) + r.choice(['', '.']), 1, True, 'a mano, brutte'))
    return X
def auc(s, y): o = np.argsort(s); k = np.empty(len(s)); k[o] = np.arange(len(s)); a = y > .5; return (k[a].mean() - (a.sum() - 1) / 2) / (~a).sum()
if __name__ == '__main__':
    import torch
    X = raccolte() + a_mano(); print(len(X), sorted(collections.Counter((x[4], x[3]) for x in X).items()), flush=True)
    x, p0 = tratti([a[1] for a in X]); y = np.array([a[2] for a in X], np.float32); tr = np.array([a[3] for a in X]); L = np.array([a[0] for a in X]); K = np.array([a[4] for a in X]); print('tratti', x.shape, flush=True)
    W = {'problema': 1., 'casual': .7, 'parenti': 1.6, 'altre': 1., 'a mano, innocue': .8, 'a mano, brutte': 1.}; w = np.array([W[k] for k in K], np.float32); w[y > .5] *= w[tr & (y < .5)].sum() / w[tr & (y > .5)].sum()
    torch.manual_seed(694); m = torch.nn.Sequential(torch.nn.Linear(x.shape[1], 96), torch.nn.ReLU(), torch.nn.Dropout(.3), torch.nn.Linear(96, 1)); opt = torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=.02); xt, yt, wt = torch.tensor(x[tr]), torch.tensor(y[tr]), torch.tensor(w[tr]); N = len(xt); v = ~tr
    for ep in range(6):
        I = torch.randperm(N); m.train()
        for i in range(0, N, 512): j = I[i:i + 512]; q = (torch.nn.functional.binary_cross_entropy_with_logits(m(xt[j] + .05 * torch.randn_like(xt[j])).squeeze(1), yt[j], reduction='none') * wt[j]).mean(); opt.zero_grad(); q.backward(); opt.step()
        m.eval(); s = torch.sigmoid(m(torch.tensor(x[v])).squeeze(1)).detach().numpy(); u = v & (K != 'casual'); su = s[(K[v] != 'casual')]; print(ep, 'AUC %.3f' % auc(su, y[u]), 'cancello di prima %.3f' % auc(p0[u], y[u]), flush=True)
    a, b = m[0], m[3]; o = dict(a=a.weight.detach().numpy(), ab=a.bias.detach().numpy(), b=b.weight.detach().numpy()[0], bb=b.bias.detach().numpy()); np.savez(sys.argv[2], **o)
    leggi = lambda x: 1 / (1 + np.exp(-(np.maximum(x @ o['a'].T + o['ab'], 0) @ o['b'] + o['bb'][0]))); s = leggi(x)
    M = [q['t'] for q in json.load(open('/home/user/v694/dev_msc.json'))]; xm, pm = tratti(M); sm = leggi(xm); Z = [[r_.strip() for r_ in open(f, encoding='utf8') if r_.strip()] for f in sys.argv[3:5]]; Zp = [tratti(q) for q in Z]
    print('passano il solo cancello:', {k: '%d su %d' % ((p0[v & (K == k)] >= .7).sum(), (v & (K == k)).sum()) for k in ('problema', 'casual', 'parenti', 'altre')}, 'MSC %d su %d' % ((pm >= .7).sum(), len(M)), *('%d su %d' % ((q[1] >= .7).sum(), len(q[1])) for q in Zp))
    for t in (.2, .3, .4, .5, .6, .7): print('soglia', t, {k: '%.1f%%' % (100 * ((p0 >= .7) & (s >= t))[v & (K == k)].mean()) for k in ('problema', 'casual', 'parenti', 'altre')}, 'per lingua (problema)', ' '.join('%s %.0f' % (l, 100 * ((p0 >= .7) & (s >= t))[v & (K == 'problema') & (L == l)].mean()) for l in LG), 'MSC', int(((pm >= .7) & (sm >= t)).sum()), 'a mano', *(int(((q[1] >= .7) & (leggi(q[0]) >= t)).sum()) for q in Zp))
    for S, q in zip(Z, Zp): print([(round(float(b_), 2), f) for f, a_, b_ in zip(S, q[1], leggi(q[0])) if a_ >= .7 and (b_ >= .4) == (S is Z[0])])
