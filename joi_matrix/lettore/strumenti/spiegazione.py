# «Vuole un fatto corto o una spiegazione?»: una riga di pesi sopra la media dei gettoni del trovatore, accanto a quella di cancello.py. Senza, il lettore ritagliava tre parole anche per «cosa fanno i globuli bianchi?». GPL-3.0.
# Uso: python3 spiegazione.py <uscita.json>
#  sì: domande dei volontari di Aya (Apache 2.0) con risposta lunga e senza chi, quando, dove, quanto, quale; domande di addestramento di MKQA con risposta lunga che cominciano per come, perché, che cos'è, che cosa fa
#  no: domande di addestramento di MKQA e Mintaka con risposta corta
import sys, json, random, re, gzip
import numpy as np, torch, torch.nn.functional as F
from cancello import sporca, aya, V, LL, QUI, Cod, mini
APRE = r"^(how (do|does|did|is|are|can|to)\b|why\b|what (does|do) .*\b(do|mean|cause)\b|what (is|are) (a|an|the (purpose|function|role|meaning|difference|cause|symptom)\w*)\b)"
if __name__ == '__main__':
    r = random.Random(6591); D = json.load(open(V + '/dom_tv.json')); prova = json.load(open(V + '/p2.json')) + json.load(open('/home/user/vere/v1_test.json')); fuori = {x['id'] for x in json.load(open(V + '/val_tutte.json')) + prova}; en = {x['q'].lower().strip(' ?') for x in prova if x['L'] == 'en'}
    no = [x for x in D if x['id'] not in fuori]; r.shuffle(no); no = [(x['q'][L], 0) for x in no[:2600] for L in LL if x['q'].get(L)]; lunghe = [d['queries'] | {'en': d['query']} for d in map(json.loads, gzip.open('/home/user/vere/mkqa/mkqa.jsonl.gz')) if d['answers']['en'][0]['type'] == 'long_answer' and re.search(APRE, d['query'].lower()) and d['query'].lower().strip(' ?') not in en]
    r.shuffle(lunghe); print('MKQA con risposta lunga', len(lunghe)); vl = lunghe[:60]; si = [(q[L], 1) for q in lunghe[60:] for L in LL if q.get(L)]
    for L in LL: a = aya(L, 'train'); r.shuffle(a); si += [(q, 1) for q in a[:900]]
    C = Cod(); m = mini.Mini(V + '/trovatore.bin'); medie = lambda X: np.stack([a[1] for a in m.ex.map(lambda q: m.medio(C.d(q)), X)])
    Z = si + no; r.shuffle(Z); X = torch.tensor(medie([sporca(r, q) for q, _ in Z])); y = torch.tensor([float(k) for _, k in Z]); mu, sd = X.mean(0), X.std(0) + 1e-3; pw = float((y == 0).sum() / (y == 1).sum()); print('esempi', len(Z), 'spiegazioni', int(y.sum()))
    w = torch.zeros(384, requires_grad=True); b = torch.zeros(1, requires_grad=True); op = torch.optim.LBFGS([w, b], max_iter=300, line_search_fn='strong_wolfe')
    def f(): op.zero_grad(); l = F.binary_cross_entropy_with_logits((X - mu) / sd @ w + b, y, pos_weight=torch.tensor(pw)) + 1e-3 * (w ** 2).sum(); l.backward(); return l
    op.step(f); w, b = w.detach(), b.detach(); p = lambda Q: torch.sigmoid((torch.tensor(medie(Q)) - mu) / sd @ w + b).numpy(); R = {}; J = lambda f: json.load(open(f))
    val = J(V + '/val_a.json') + J(V + '/val_b.json'); R['fatti corti, validazione'] = p([x['q'] for x in val]); f658 = J(QUI + '/../../vere/prove/cieche.json'); s657 = J(QUI + '/../../sapere/prove/cieche.json')
    R['fatti facili, visti'] = p([x['q'][L] for x in f658 if x['tipo'] == 'f' for L in LL]); T = {'spiegazioni 6.5.8, viste': [x['q'][L] for x in f658 if x['tipo'] == 'c' for L in LL], 'argomenti 6.5.7 t, visti': [x['q'][L] for x in s657 if x['tipo'] == 't' for L in LL], 'argomenti 6.5.7 c, visti': [x['q'][L] for x in s657 if x['tipo'] == 'c' for L in LL], 'Aya, validazione': [q for L in LL for q in aya(L, 'val')], 'MKQA lunghe, tenute da parte': [q[L] for q in vl for L in LL if q.get(L)]}
    for k, q in T.items(): R[k] = p(q)
    cv = J(V + '/conv_dom.json'); R['chiacchiere, tenute da parte'] = p([x['q'] for x in cv]); T['chiacchiere, tenute da parte'] = [x['q'] for x in cv]
    for k, v in R.items(): print(f'{k:30} n {len(v):5}', ' '.join(f'≥{t}: {np.mean(v >= t):.3f}' for t in (.1, .2, .3, .5, .7, .8, .9)))
    for i in np.argsort(-R['fatti corti, validazione'])[:15]: print('   fatto preso per spiegazione', round(float(R['fatti corti, validazione'][i]), 2), val[i]['q'][:110])
    for k in list(T)[:3]:
        for i in np.argsort(R[k])[:10]: print('   spiegazione presa per fatto', k[:20], round(float(R[k][i]), 2), T[k][i][:110])
    for i in np.argsort(-R['chiacchiere, tenute da parte'])[:15]: print('   chiacchiera presa per spiegazione', round(float(R['chiacchiere, tenute da parte'][i]), 2), cv[i]['q'][:110])
    k = (w / sd).numpy(); json.dump({'w': [round(float(v), 6) for v in k], 'b': round(float(b - (mu * w / sd).sum()), 6)}, open(sys.argv[1], 'w'))
    json.dump({x['id'] + x['L']: round(float(v), 4) for x, v in zip(val, R['fatti corti, validazione'])}, open(V + '/spiegazione_val.json', 'w'))
