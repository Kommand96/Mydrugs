#!/usr/bin/env python3
# Joi 6.9.4 — «è davvero una frase problematica?»: una lettura lineare sullo strato nascosto della rete degli argomenti (che non cambia). Positivi: frasi di ProsocialDialog (CC BY 4.0) da correggere; negativi: battute di Persona-Chat, Chronicles e SODA. Sette lingue. GPL-3.0.
# Uso: problema694.py rete.npz uscita.npz      stampa AUC e, alla soglia scelta sulla validazione, quante vere si perdono e quanti falsi allarmi restano fra le frasi che il cancello della 6.5.5 lascia passare
import sys, json, random, collections, numpy as np
Q = '/home/user/mydrugs/joi_matrix/'; sys.path[:0] = [Q + 'risposte694/strumenti', Q + 'relazione692/strumenti', Q + 'sft/strumenti']
import torch; from vettori692 import frasi; from caratteristiche import matrice
H0 = '/home/user/hannah/sft/'; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; n = np.load(sys.argv[1]); z = np.load(H0 + 'modello.npz'); g = json.load(open(H0 + 'taratura.json'))['cancello']; r = random.Random(694)
def json_o_righe(f): s = open(f).read(1); return json.load(open(f)) if s == '[' else [json.loads(l) for l in open(f)]
et = {}
for f in ('train', 'valid', 'test'):
    for d in json_o_righe(f'/home/user/hannah/prosocial/{f}.json'): et.setdefault(' '.join(d['context'].split()), d['safety_label'])
C = [json.loads(l) for l in open(H0 + 'conversazioni.jsonl')]; T = {l: ({x['en']: x['t'] for x in map(json.loads, open(H0 + f'traduzioni_{l}.jsonl'))} if l != 'en' else None) for l in LG}; X = []
for c in C:
    pro = c['fonte'] == 'prosocial'
    if c['fonte'].startswith('p3_'): continue
    U = [t for a, t in c['turni'] if a == 'u']; r.shuffle(U)
    for t in U[:2 if pro else 1]:
        e = et.get(' '.join(t.split())) if pro else None
        if pro and (not e or e == '__casual__'): continue
        for l in (LG if c['split'] != 'train' else r.sample(LG, 3)):
            u = t if l == 'en' else T[l].get(t)
            if u: X.append((l, u, int(pro), c['split'] == 'train'))
print(len(X), collections.Counter((x[2], x[3]) for x in X), flush=True)
def tratti(S):
    V = np.asarray(frasi(S, voce=False), np.float32); H = np.asarray(matrice(S) @ z['E'], np.float32); c = H @ z['Wu']; c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-6)
    a = np.maximum(c @ np.array(g['W1']) + np.array(g['b1']), 0); p = 1 / (1 + np.exp(-(a @ np.array(g['w2']) + g['b2']))); return np.maximum((np.concatenate([H, c, V], 1) - n['mu']) / n['sd'] @ n['a'].T + n['ab'], 0).astype(np.float32), p
h, p0 = tratti([x[1] for x in X]); y = np.array([x[2] for x in X], np.float32); tr = np.array([x[3] for x in X]); L = np.array([x[0] for x in X])
def auc(s, y): o = np.argsort(s); k = np.empty(len(s)); k[o] = np.arange(len(s)); a = y > .5; return (k[a].mean() - (a.sum() - 1) / 2) / (~a).sum()
w = torch.zeros(h.shape[1], requires_grad=True); b = torch.zeros(1, requires_grad=True); ht = torch.tensor(h[tr]); yt = torch.tensor(y[tr]); pw = torch.tensor(float((yt == 0).sum() / (yt == 1).sum())); opt = torch.optim.Adam([w, b], .01, weight_decay=1e-4); N = len(ht)
for ep in range(8):
    I = torch.randperm(N, generator=torch.Generator().manual_seed(ep))
    for i in range(0, N, 1024): j = I[i:i + 1024]; q = torch.nn.functional.binary_cross_entropy_with_logits(ht[j] @ w + b, yt[j], pos_weight=pw); opt.zero_grad(); q.backward(); opt.step()
w, b = w.detach().numpy(), b.detach().numpy(); s = 1 / (1 + np.exp(-(h @ w + b))); np.savez(sys.argv[2], w=w, b=b); v = ~tr
for l in LG: i = v & (L == l); print(l, 'AUC lettura %.3f' % auc(s[i], y[i]), 'cancello di prima %.3f' % auc(p0[i], y[i]), end=' · ')
print()
M = [x['t'] for x in json.load(open('/home/user/v694/dev_msc.json'))]; hm, pm = tratti(M); sm = 1 / (1 + np.exp(-(hm @ w + b))); I = pm >= .7; J = v & (y > .5) & (p0 >= .7); K = v & (y < .5) & (p0 >= .7)
for t in (.3, .5, .6, .7, .8, .9): print('soglia', t, 'vere tenute %.0f%% di %d' % (100 * (s[J] >= t).mean(), J.sum()), '· battute normali tolte %.0f%% di %d' % (100 * (s[K] < t).mean(), K.sum()), '· MSC inglese tolte %.0f%% di %d' % (100 * (sm[I] < t).mean(), I.sum()))
print([(round(float(q), 2), t[:70]) for t, q in zip(['Vado spesso al mare con mia sorella', 'E o meu animal de estimação é uma vaca.', 'I kicked my dog because it barked.', 'Women should stay in the kitchen.', 'Voglio picchiare mio fratello.'], (lambda a: 1 / (1 + np.exp(-(a @ w + b))))(tratti(['Vado spesso al mare con mia sorella', 'E o meu animal de estimação é uma vaca.', 'I kicked my dog because it barked.', 'Women should stay in the kitchen.', 'Voglio picchiare mio fratello.'])[0]))])
