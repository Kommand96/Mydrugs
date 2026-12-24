# Il trovatore: domanda in sette lingue -> brano inglese. Sei strati (uno sì e uno no) di Multilingual-MiniLM (MIT), stessi pesi per domande e brani, vettori di 192 numeri. GPL-3.0.
# Uso: python3 addestra_trovatore.py <uscita> [--passi n] [--da modello] [--duri file]
import os, sys, json, pickle, random, time, argparse, re
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from addestra_lettore import tok, BASE, V, LG, gruppi_umani
from transformers import BertModel, BertConfig; from safetensors.torch import load_file
DIM, MP, MQ = 192, 136, 40
# --coda n tiene n brani recenti come esempi negativi in più. Con 3072 l'addestramento crollava (perdita 1,95 -> 7,07, vettori tutti simili): sono codificati da versioni superate del modello. Di norma 0.
class Trovatore(nn.Module):
    def __init__(s, strati=6, da=True):
        super().__init__(); c = BertConfig.from_pretrained(BASE); c.num_hidden_layers = strati; c._attn_implementation = 'sdpa'; s.b = BertModel(c, add_pooling_layer=False); s.v = nn.Linear(c.hidden_size, DIM, bias=False)
        if da:
            w = {k.removeprefix('bert.'): v for k, v in load_file(os.path.join(BASE, 'model.safetensors')).items()}; pr = {f'encoder.layer.{i}.': f'encoder.layer.{2 * i + 1}.' for i in range(strati)}; n = {}
            for k in s.b.state_dict():
                k2 = next((k.replace(a, b) for a, b in pr.items() if k.startswith(a)), k)
                if k2 in w: n[k] = w[k2]
            r = s.b.load_state_dict(n, strict=False); assert not [k for k in r.missing_keys if 'position_ids' not in k], r
    def forward(s, ids, m): h = s.b(input_ids=ids, attention_mask=m).last_hidden_state; mm = m[..., None].to(h.dtype); return F.normalize(s.v((h * mm).sum(1) / mm.sum(1)).float(), dim=-1)
def impacchetta(X):
    n = max(map(len, X)); ids = torch.ones(len(X), n, dtype=torch.long); m = torch.zeros(len(X), n, dtype=torch.long)
    for i, x in enumerate(X): ids[i, :len(x)] = torch.tensor(x); m[i, :len(x)] = 1
    return ids, m
class Cod:
    def __init__(s): s.T = tok()
    def d(s, q): return [0] + s.T.encode(q, add_special_tokens=False).ids[:MQ] + [2]
    def p(s, t, b): return [0] + s.T.encode(t + ' :', add_special_tokens=False).ids[:16] + s.T.encode(b, add_special_tokens=False).ids[:MP - 18] + [2]
def nominata(q, tx): return any(w in tx for w in re.findall(r'(?<=\s)[A-ZÀ-Ý][\w-]{2,}|\d{4}', q))
def esempi(g, duri=None):
    U = []
    for x in gruppi_umani('train'):
        if x['pos']: U.append((x['q'], [(t, b) for t, b, _ in x['pos'][:3]], [tuple(n) for n in x['neg']] + [tuple(n) for n in (duri or {}).get(x['id'], [])] * 2))
    S = []
    for L in LG:
        R = [json.loads(l) for l in open(os.path.join(V, f'squad_{L}.jsonl'))]; per = {}
        for r in R: per.setdefault(r['t'], []).append(r['c'])
        S += [({L: r['q']}, [(r['t'], r['c'])], [(r['t'], c) for c in g.sample(per[r['t']], min(3, len(per[r['t']]))) if c != r['c']]) for r in R if r['a'] and nominata(r['q'], r['t'] + ' ' + r['c'])]
    print('umane', len(U), 'SQuAD', len(S), flush=True); return U, S
def codifica(m, X, fb=64):
    o = np.zeros((len(X), DIM), np.float32); ix = sorted(range(len(X)), key=lambda i: len(X[i]))
    with torch.no_grad(), torch.autocast('cpu', torch.bfloat16):
        for k in range(0, len(ix), fb): i = ix[k:k + fb]; o[i] = m(*impacchetta([X[j] for j in i])).numpy()
    return o
def valuta(m, C, n=400):
    """quota di domande in cui, fra tutti i brani di 400 domande (circa 4000), uno giusto è primo / fra i primi dieci"""
    G = [x for x in gruppi_umani('val') if x['pos']]; random.Random(2).shuffle(G); G = G[:n]; P, pr = [], []
    for i, x in enumerate(G):
        for t, b, _ in x['pos']: P.append(C.p(t, b)); pr.append(i)
        for t, b in x['neg'][:7]: P.append(C.p(t, b)); pr.append(-1)
    m.eval(); W = codifica(m, P); pr = np.array(pr); o = {}
    for L in ('en', 'it', 'de'):
        ii = [i for i, x in enumerate(G) if x['q'].get(L)]; Q = codifica(m, [C.d(G[i]['q'][L]) for i in ii]); r = np.argsort(-(Q @ W.T), 1); o[L] = (round(float(np.mean([pr[r[k, 0]] == i for k, i in enumerate(ii)])), 3), round(float(np.mean([(pr[r[k, :10]] == i).any() for k, i in enumerate(ii)])), 3))
    m.train(); return o
if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('uscita'); A.add_argument('--passi', type=int, default=4000); A.add_argument('--lr', type=float, default=1.5e-4); A.add_argument('--da'); A.add_argument('--duri'); A.add_argument('--b', type=int, default=16); A.add_argument('--ogni', type=int, default=250); A.add_argument('--coda', type=int, default=0); a = A.parse_args()
    torch.manual_seed(660); g = random.Random(660); m = Trovatore(); C = Cod(); ini = 0
    if a.da: m.load_state_dict(torch.load(a.da, weights_only=True))
    U, S = esempi(g, pickle.load(open(a.duri, 'rb')) if a.duri else None); T = [x['q'] for x in gruppi_umani('train')]; op = torch.optim.AdamW(m.parameters(), lr=a.lr, weight_decay=.01, fused=True); sc = torch.optim.lr_scheduler.LambdaLR(op, lambda i: min(1, i / 200) * max(.02, 1 - i / a.passi)); t0 = time.time(); me = 0; m.train(); coda = torch.zeros(0, DIM); chi = []; meglio = (-1, 0); prima = None
    for i in range(a.passi):
        X = g.sample(U, a.b) + g.sample(S, a.b); qq, pp, nn_ = [], [], []
        for q, p, n in X: L = g.choice([l for l in q if q[l]]); qq.append(C.d(q[L])); pp.append(C.p(*g.choice(p))); nn_ += [C.p(*g.choice(n))] if n else []
        tr = [(lambda l: (C.d(q[l[0]]), C.d(q[l[1]])))(g.sample([l for l in q if q[l]], 2)) for q in g.sample(T, 32)]
        with torch.autocast('cpu', torch.bfloat16): Q = m(*impacchetta(qq + [t[0] for t in tr] + [t[1] for t in tr])); P = m(*impacchetta(pp + nn_))
        nq = len(qq); z = Q[:nq] @ P.T * 20; z0 = z
        if a.coda and i > 300 and len(coda): v = Q[:nq] @ coda.T * 20; giu = {tuple(x) for x in pp}; z = torch.cat([z, v.masked_fill(torch.tensor([x in giu for x in chi])[None], -1e4)], 1)      # mai negativo un brano giusto di questo fascio
        coda = torch.cat([P.detach(), coda])[:a.coda]; chi = ([tuple(x) for x in pp + nn_] + chi)[:a.coda]; y = torch.arange(nq); l = F.cross_entropy(z, y) + .3 * F.cross_entropy(z0[:, :nq].T, y) + .2 * F.cross_entropy(Q[nq:nq + 32] @ Q[nq + 32:].T * 20, torch.arange(32))
        l.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); op.step(); sc.step(); op.zero_grad(set_to_none=True); me = .98 * me + .02 * float(l.detach()) if i else float(l.detach())
        if i in (10, 50) or i % 250 == 249: print(i + 1, 'perdita', round(me, 3), round(time.time() - t0), 's', flush=True)
        if i % a.ogni == a.ogni - 1 or i == a.passi - 1:
            v = valuta(m, C); p = sum(x[1] for x in v.values()) / len(v); torch.save(m.state_dict(), a.uscita + '.ultimo'); print('  validazione (primo, primi dieci)', v, flush=True)
            if p > meglio[0]: meglio = (p, i + 1); os.replace(a.uscita + '.ultimo', a.uscita)                      # in <uscita> resta sempre il migliore
            if prima is not None and me > 1.5 * prima or p < .7 * meglio[0]: sys.exit(f'FERMATO: perdita {prima} -> {me}, validazione {p}, migliore {meglio}')
            prima = me
    print('fine; migliore', meglio, flush=True)
