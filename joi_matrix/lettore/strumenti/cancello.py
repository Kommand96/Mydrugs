# «È una domanda di conoscenza o una chiacchiera?»: una sola riga di pesi sopra la media dei gettoni del trovatore. Senza, la lettura risponderebbe con un brano anche a «che ne dici?». GPL-3.0.
# Uso: python3 cancello.py <uscita.json>      sì: domande di addestramento di MKQA e Mintaka, e domande dei volontari di Aya che vogliono una spiegazione; no: domande rivolte all'altro nelle conversazioni di addestramento della 6.5.5, tradotte nelle sette lingue
import os, sys, json, random, re
import numpy as np, torch, torch.nn.functional as F
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', 'motore')]
from addestra_trovatore import Cod; import mini
V = os.environ.get('JOI_V659', '/home/user/v659'); H = '/home/user/hannah/sft/'; LL = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
def sporca(r, q):       # maiuscole e punto interrogativo non devono tradire da dove viene la domanda
    q = q.strip(); q = q.rstrip(' ?？') if r.random() < .35 else re.sub(r'[ ?？]*$', '?', q); return q.lower() if r.random() < .5 else q[:1].upper() + q[1:]
def chiacchiere(split, n, r):
    T = {'en': None}
    for L in LL:
        if L != 'en': T[L] = {}; 
    en = sorted({t.strip() for l in open(H + 'conversazioni.jsonl') for x in [json.loads(l)] if x['split'] == split for a, t in x['turni'] if t.rstrip().endswith('?') and 8 < len(t) < 160}); r.shuffle(en); en = en[:n]; S = set(en)
    for L in T:
        if L != 'en':
            for l in open(H + f'traduzioni_{L}.jsonl'):
                try: x = json.loads(l)
                except ValueError: continue
                if x['en'].strip() in S: T[L][x['en'].strip()] = x['t']
    return [(L, t if L == 'en' else T[L][t], t) for t in en for L in LL if L == 'en' or t in T[L]]
# domande dei volontari di Aya che vogliono una spiegazione: risposta lunga, e niente chi, quando, dove, quanto, quale
FATTO = {'it': r"\b(chi|quando|dove|quant\w*|qual\w*|in che anno|che anno)\b", 'en': r"\b(who|whose|when|where|how (many|much|old|long|far|tall|big|high)|which|what (year|time|date|country|city|is the (name|capital|largest|longest|biggest)))\b", 'es': r"\b(qui[eé]n\w*|cu[aá]ndo|d[oó]nde|cu[aá]nt\w*|cu[aá]l\w*|qu[eé] (a[nñ]o|pa[ií]s\w*))\b",
         'fr': r"\b(qui|quand|o[uù]|combien|quel\w*)\b", 'de': r"\b(wer|wen|wem|wann|wo|wieviel\w*|wie (viel\w*|alt|lang|hoch|gro[sß]\w*)|welche\w*)\b", 'nl': r"\b(wie|wanneer|waar|hoeveel|hoe (oud|lang|hoog|groot)|welk\w*)\b", 'pt': r"\b(quem|quando|onde|quant\w*|qual|quais|que (ano|pa[ií]s|l[ií]ngua))\b"}
def aya(L, p): return [x['q'].strip() for x in map(json.loads, open(f'/home/user/vere/persone{"_" if L != "en" else "0_"}{L}.jsonl')) if x['f'] == 'aya' and x['p'] == p and 8 < len(x['q']) < 130 and x['q'].rstrip().endswith('?') and len(x['r'].split()) >= 20 and not re.search(FATTO[L], x['q'].lower())]
if __name__ == '__main__':
    r = random.Random(659); D = json.load(open(V + '/dom_tv.json')); fuori = {x['id'] for f in ('val_tutte.json', 'p2.json') for x in json.load(open(f'{V}/{f}'))} | {x['id'] for x in json.load(open('/home/user/vere/v1_test.json'))}
    si = [x for x in D if x['id'] not in fuori]; r.shuffle(si); print('domande di addestramento', len(si), 'su', len(D)); si = [(L, x['q'][L], x['id']) for x in si[:2600] for L in LL if x['q'].get(L)]; no = chiacchiere('train', 2600, r); sp = [(L, q, 'aya') for L in LL for A in [aya(L, 'train')] for q in r.sample(A, min(700, len(A)))]; print('spiegazioni', len(sp)); si += sp; C = Cod(); m = mini.Mini(V + '/trovatore.bin')
    def medie(X): return np.stack([a[1] for a in m.ex.map(lambda q: m.medio(C.d(q)), X)])
    Z = [(q, 1, g) for _, q, g in si] + [(q, 0, g) for _, q, g in no]; r.shuffle(Z); X = torch.tensor(medie([sporca(r, q) for q, _, _ in Z])); y = torch.tensor([float(k) for _, k, _ in Z]); mu, sd = X.mean(0), X.std(0) + 1e-3; print('esempi', len(Z), 'conoscenza', int(y.sum()))
    w = torch.zeros(384, requires_grad=True); b = torch.zeros(1, requires_grad=True); op = torch.optim.LBFGS([w, b], max_iter=200, line_search_fn='strong_wolfe')
    def f(): op.zero_grad(); l = F.binary_cross_entropy_with_logits((X - mu) / sd @ w + b, y) + 2e-3 * (w ** 2).sum(); l.backward(); return l
    op.step(f); w, b = w.detach(), b.detach(); p = lambda Q: torch.sigmoid((torch.tensor(medie(Q)) - mu) / sd @ w + b).numpy()
    val = json.load(open(V + '/val_a.json')); cv = json.load(open(V + '/conv_dom.json')); R = {'validazione': p([x['q'] if x['q'].rstrip().endswith('?') else x['q'] + '?' for x in val]), 'validazione minuscola': p([x['q'].lower().rstrip(' ?') for x in val[:800]]), 'chiacchiere': p([x['q'] for x in cv])}
    f658 = json.load(open(QUI + '/../../vere/prove/cieche.json')); R['fatti facili'] = p([x['q'][L] for x in f658 if x['tipo'] == 'f' for L in LL]); R['perché/come'] = p([x['q'][L] for x in f658 if x['tipo'] == 'c' for L in LL])
    s657 = json.load(open(QUI + '/../../sapere/prove/cieche.json')); R['argomenti, visti'] = p([x['q'][L] for x in s657 for L in LL]); R['Aya, validazione'] = p([q for L in LL for q in aya(L, 'val')])
    for k, v in R.items(): print(f'{k:22} n {len(v):5}', ' '.join(f'≥{t}: {np.mean(v >= t):.3f}' for t in (.05, .1, .2, .3, .5, .7)))
    for i in np.argsort(-R['chiacchiere'])[:12]: print('   chiacchiera presa per domanda', round(float(R['chiacchiere'][i]), 2), cv[i]['q'][:110])
    for i in np.argsort(R['validazione'])[:12]: print('   domanda presa per chiacchiera', round(float(R['validazione'][i]), 2), val[i]['q'][:110])
    k = (w / sd).numpy(); json.dump({'w': [round(float(v), 6) for v in k], 'b': round(float(b - (mu * w / sd).sum()), 6)}, open(sys.argv[1], 'w'))
