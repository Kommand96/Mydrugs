# Il lettore: Multilingual-MiniLM-L12-H384 (MIT) addestrato a trovare la risposta in brani inglesi, con la domanda in sette lingue. GPL-3.0.
# Gruppi di brani per domanda con normalizzazione comune: i punteggi di brani diversi si possono confrontare. Una testa in più dice se il brano risponde.
# Uso: python3 addestra_lettore.py <uscita> [--passi n] [--lr x] [--da modello] [--veloce]
import os, sys, json, pickle, random, time, math, argparse
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from tokenizers import Tokenizer; from transformers import BertModel, BertConfig
V = os.environ.get('JOI_V659', '/home/user/v659'); LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; BASE = os.path.join(V, 'base'); MAXT, MAXQ = 240, 40
def tok(): t = Tokenizer.from_file(os.path.join(BASE, 'tokenizer.json')); t.no_padding(); t.no_truncation(); return t
class Lettore(nn.Module):
    def __init__(s, base=BASE):
        super().__init__(); c = BertConfig.from_pretrained(base); c._attn_implementation = 'sdpa'; s.b = BertModel(c, add_pooling_layer=False); s.span = nn.Linear(c.hidden_size, 2); s.si = nn.Linear(c.hidden_size, 1)
    def forward(s, ids, m, tt): h = s.b(input_ids=ids, attention_mask=m, token_type_ids=tt).last_hidden_state; z = s.span(h); return z[..., 0], z[..., 1], s.si(h[:, 0])[:, 0]
def nuovo(base=BASE):
    m = Lettore(base); from safetensors.torch import load_file; w = load_file(os.path.join(base, 'model.safetensors')); w = {k.removeprefix('bert.'): v for k, v in w.items()}; r = m.b.load_state_dict({k: v for k, v in w.items() if not k.startswith('qa_')}, strict=False); print('mancanti', [k for k in r.missing_keys if 'position_ids' not in k][:4])
    if 'qa_outputs.weight' in w: m.span.weight.data.copy_(w['qa_outputs.weight']); m.span.bias.data.copy_(w['qa_outputs.bias']); nn.init.zeros_(m.si.weight); nn.init.zeros_(m.si.bias)
    return m
class Dati:
    """ogni esempio: (domanda, [(titolo, brano, [(a, b)])])"""
    def __init__(s, T): s.T = T; s.cq = {}
    def codifica(s, q, t, b, sp):
        T = s.T
        if q not in s.cq: s.cq[q] = T.encode(q, add_special_tokens=False).ids[:MAXQ]
        qi = s.cq[q]; pre = T.encode(t + ' :', add_special_tokens=False).ids[:16]; e = T.encode(b, add_special_tokens=False); n = MAXT - len(qi) - len(pre) - 4; ids = [0] + qi + [2, 2] + pre + e.ids[:n] + [2]; o = len(qi) + 3 + len(pre); of = e.offsets[:n]; st, en = [], []
        for a, z in sp:
            i = next((k for k, x in enumerate(of) if x[1] > a), None); j = next((k for k in range(len(of) - 1, -1, -1) if of[k][0] < z), None)
            if i is not None and j is not None and i <= j and of[j][1] >= z: st.append(o + i); en.append(o + j)
        return ids, o, len(of), st, en
def gruppi_umani(p):
    o = [x for x in pickle.load(open(os.path.join(V, 'gruppi.pkl'), 'rb')) if x['p'] == p]
    for x in o: x['pos'], x['neg'] = [[y for y in x[k] if '(disambiguation)' not in y[0]] for k in ('pos', 'neg')]
    return o
def esempi(g, veloce=False):
    G = gruppi_umani('train'); o = []
    for L in LG:
        pa = os.path.join(V, f'squad_{L}.jsonl')
        if not os.path.exists(pa): continue
        R = [json.loads(l) for l in open(pa)]; per = {}
        for r in R: per.setdefault(r['t'], []).append(r['c'])
        for r in R:
            k = [c for c in g.sample(per[r['t']], min(4, len(per[r['t']]))) if c != r['c']][:1]; o.append((r['q'], [(r['t'], r['c'], [(r['s'][0], r['s'][0] + len(r['a'][0]))] if r['a'] else [])] + [(r['t'], c, []) for c in k]))
    ns = len(o)
    for x in G:
        ll = [L for L in LG if x['q'].get(L)]
        for L in (g.sample(ll, min(4, len(ll))) if x['pos'] else g.sample(ll, 1)):
            ne = g.sample(x['neg'], min(3, len(x['neg']))); 
            if x['pos']: o.append((x['q'][L], [tuple(p) for p in x['pos'][:2]] + [(t, b, []) for t, b in ne[:3]]))
            elif ne: o.append((x['q'][L], [(t, b, []) for t, b in ne[:2]]))
    # fasci di lunghezza simile: meno riempitivo; l'ordine dei fasci resta casuale
    g.shuffle(o); lu = lambda x: max(len(p[1]) for p in x[1]); o = [x for k in range(0, len(o), 512) for x in sorted(o[k:k + 512], key=lu)]; F = [o[k:k + 8] for k in range(0, len(o) - 7, 8)]; g.shuffle(F); o = [x for f in F for x in f]
    print('esempi', len(o), 'di cui SQuAD', ns, flush=True); return o
def esempi2(g, f, veloci=0):
    """seconda fase: schede e brani che la pagina leggerebbe davvero; se la risposta non c'è, il lettore deve impararlo"""
    o = []
    for x in pickle.load(open(f, 'rb')):
        if x['p'] != 'train': continue
        si = [p[:3] for p in x['pp'] if p[2]]; no = [p[:3] for p in x['pp'] if not p[2]]
        if si: o.append((x['q'], g.sample(si, min(2, len(si))) + g.sample(no[:12], min(4, len(no[:12])))))
        elif g.random() < .3 and no: o.append((x['q'], g.sample(no[:8], min(3, len(no[:8])))))
    print('seconda fase', len(o), flush=True); return o
def fascio(D, ee):
    X, gr = [], []
    for i, (q, pp) in enumerate(ee):
        for t, b, sp in pp: X.append(D.codifica(q, t, b, sp)); gr.append(i)
    n = max(len(x[0]) for x in X); ids = torch.ones(len(X), n, dtype=torch.long); m = torch.zeros(len(X), n, dtype=torch.long); tt = torch.zeros(len(X), n, dtype=torch.long); va = torch.zeros(len(X), n, dtype=torch.bool); S = torch.zeros(len(X), n, dtype=torch.bool); E = torch.zeros(len(X), n, dtype=torch.bool)
    for i, (x, o, k, st, en) in enumerate(X):
        ids[i, :len(x)] = torch.tensor(x); m[i, :len(x)] = 1; va[i, o:o + k] = True; S[i, st] = True; E[i, en] = True
    return ids, m, tt, va, S, E, torch.tensor(gr), X
def a_pezzi(m, ids, ma, tt, n=12):
    """i testi di lunghezza simile insieme: un quarto di conti in meno rispetto a riempire tutto alla lunghezza massima"""
    lu = ma.sum(1); o = torch.argsort(lu); s, e, h = [], [], []
    for k in range(0, len(o), n): i = o[k:k + n]; z = int(lu[i].max()); a, b, c = m(ids[i, :z], ma[i, :z], tt[i, :z]); s.append(F.pad(a.float(), (0, ids.shape[1] - z), value=-1e4)); e.append(F.pad(b.float(), (0, ids.shape[1] - z), value=-1e4)); h.append(c.float())
    r = torch.argsort(o); return torch.cat(s)[r], torch.cat(e)[r], torch.cat(h)[r]
def perdita(s, e, h, va, S, E, gr):
    pos = S.any(1); L2 = F.binary_cross_entropy_with_logits(h.float(), pos.float()); tot, n = 0, 0
    for i in gr.unique():
        r = gr == i
        if not S[r].any(): continue
        for z, Y in ((s, S), (e, E)): x = z[r].float().masked_fill(~va[r], -1e4).flatten(); tot = tot - (torch.logsumexp(x.masked_fill(~Y[r].flatten(), -1e4), 0) - torch.logsumexp(x, 0)); n += .5
    return (tot / n / 2 if n else 0 * h.sum()) + .5 * L2
def migliori(s, e, o, k, n=1, lung=20):
    a, b = s[o:o + k], e[o:o + k]; M = a[:, None] + b[None, :]; M = M.masked_fill(~(torch.triu(torch.ones(k, k, dtype=torch.bool)) & ~torch.triu(torch.ones(k, k, dtype=torch.bool), lung)), -1e9); v, i = M.flatten().topk(min(n, k * k)); return [(float(x), int(j) // k, int(j) % k) for x, j in zip(v, i)]
def valuta(m, D, G, L, n=120):
    m.eval(); ok = tot = 0
    with torch.no_grad(), torch.autocast('cpu', torch.bfloat16):
        for x in [x for x in G if x['pos'] and x['q'].get(L)][:n]:
            pp = [tuple(p) for p in x['pos']] + [(t, b, []) for t, b in x['neg'][:8]]; ids, ma, tt, va, S, E, gr, X = fascio(D, [(x['q'][L], pp)]); s, e, h = m(ids, ma, tt); b = max(((migliori(s[i].float(), e[i].float(), X[i][1], X[i][2])[0][0] + float(h[i]), i) + migliori(s[i].float(), e[i].float(), X[i][1], X[i][2])[0][1:]) for i in range(len(X)) if X[i][2])
            _, i, a, z = b; o = X[i][1]; ok += any(a + o <= t and u <= z + o or t <= a + o and z + o <= u for t, u in zip(X[i][3], X[i][4])); tot += 1
    m.train(); return ok / max(tot, 1)
def valuta2(m, D, U):
    """sui brani veri della pagina (validazione): la campata migliore fra tutti i brani è una di quelle giuste?"""
    m.eval(); ok = {}
    with torch.no_grad(), torch.autocast('cpu', torch.bfloat16):
        for x in U:
            ids, ma, tt, va, S, E, gr, X = fascio(D, [(x['q'], [p[:3] for p in x['pp']])]); s, e, h = a_pezzi(m, ids, ma, tt); r = [(migliori(s[i].float(), e[i].float(), X[i][1], X[i][2])[0], i) for i in range(len(X)) if X[i][2]]; (v, a, z), i = max(r, key=lambda y: y[0][0] + float(h[y[1]])); o = X[i][1]; ok.setdefault(x['id'][:2], []).append(any(a + o <= t and u <= z + o or t <= a + o and z + o <= u for t, u in zip(X[i][3], X[i][4])))
    m.train(); return {k: sum(v) / len(v) for k, v in ok.items()}
if __name__ == '__main__':
    P = argparse.ArgumentParser(); P.add_argument('uscita'); P.add_argument('--passi', type=int, default=6000); P.add_argument('--b', type=int, default=8); P.add_argument('--lr', type=float, default=1e-4); P.add_argument('--da'); P.add_argument('--fase2'); P.add_argument('--base', default=BASE); P.add_argument('--fermi', type=int, default=-1, help='quanti strati restano quelli di partenza, oltre ai vettori delle parole'); P.add_argument('--ogni', type=int, default=500); P.add_argument('--seme', type=int, default=659, help='un altro seme per riprendere (--da) con esempi diversi'); a = P.parse_args()
    torch.manual_seed(a.seme); g = random.Random(659); T = tok(); D = Dati(T); m = nuovo(a.base)
    if a.da: m.load_state_dict(torch.load(a.da, weights_only=True))
    def tutti(g):
        ee = esempi(g)
        if a.fase2: e2 = esempi2(g, a.fase2); ee = e2 + g.sample(ee, min(len(ee), len(e2) // 3)); g.shuffle(ee)
        return ee
    ee = tutti(g); VA = gruppi_umani('val'); g.shuffle(VA); U2 = [x for x in pickle.load(open(a.fase2, 'rb')) if x['p'] == 'val'] if a.fase2 else []; g.shuffle(U2); U2 = [x for k in ('mk', 'mi') for x in [y for y in U2 if y['id'][:2] == k][:120]]
    if a.seme != 659: ee = tutti(random.Random(a.seme))      # le domande di validazione restano le stesse del primo giro: i punteggi si confrontano
    if a.fermi >= 0: [p.requires_grad_(False) for x in [m.b.embeddings, *m.b.encoder.layer[:a.fermi]] for p in x.parameters()]
    Q_ = [(n, p) for n, p in m.named_parameters() if p.requires_grad]; nuova = lambda n: a.base != BASE and not a.da and n.startswith('si.')       # la testa appena nata impara più in fretta
    op = torch.optim.AdamW([{'params': [p for n, p in Q_ if p.ndim > 1 and not nuova(n)], 'weight_decay': .01}, {'params': [p for n, p in Q_ if p.ndim <= 1 and not nuova(n)], 'weight_decay': 0}] + ([{'params': [p for n, p in Q_ if nuova(n)], 'weight_decay': 0, 'lr': 10 * a.lr}] if a.base != BASE and not a.da else []), lr=a.lr, fused=True);  sc = torch.optim.lr_scheduler.LambdaLR(op, lambda i: min(1, i / 300) * max(.02, 1 - i / a.passi)); t0 = time.time(); me = 0; m.train(); np_ = 0; meglio = (-1, 0)
    for i in range(a.passi):
        k = i * a.b % (len(ee) - a.b); f = fascio(D, ee[k:k + a.b]); np_ += len(f[7])
        with torch.autocast('cpu', torch.bfloat16): s, e, h = a_pezzi(m, *f[:3])
        l = perdita(s, e, h, *f[3:7]); l.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); op.step(); sc.step(); op.zero_grad(set_to_none=True); me = .98 * me + .02 * float(l.detach()) if i else float(l.detach())
        if i in (20, 100) or i % 250 == 249: print(i + 1, 'perdita', round(me, 3), round(np_ / (time.time() - t0), 1), 'brani/s', round(time.time() - t0), 's', flush=True)
        if i % a.ogni == a.ogni - 1 or i == a.passi - 1:
            v = {k: round(x, 3) for k, x in valuta2(m, D, U2).items()} if U2 else {L: round(valuta(m, D, VA, L), 3) for L in ('en', 'it', 'de')}; p = sum(v.values()) / len(v); torch.save(m.state_dict(), a.uscita + '.ultimo'); print('  validazione', v, flush=True)
            if p > meglio[0]: meglio = (p, i + 1); os.replace(a.uscita + '.ultimo', a.uscita)                      # in <uscita> resta sempre il migliore
            if p < .7 * meglio[0]: sys.exit(f'FERMATO: validazione {p}, migliore {meglio}')
    print('fine; migliore', meglio, flush=True)
