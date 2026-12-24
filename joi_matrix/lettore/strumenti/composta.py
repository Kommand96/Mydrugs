# «Si risponde con un solo fatto o ne servono due?»: una riga di pesi sopra la media dei gettoni del trovatore, accanto a quelle di cancello.py e spiegazione.py. GPL-3.0.
# Senza, il modulo dei fatti a «qual è la capitale del paese dove si trova la Torre Eiffel?» diceva, sicuro, «Francia».
# Uso: python3 composta.py <uscita.json>
#  sì: domande di addestramento di Mintaka (Amazon, CC BY 4.0) con due passaggi, un ordine («il quarto libro»), un superlativo, un'esclusione, due condizioni      no: domande di addestramento di Mintaka con un fatto solo, e di MKQA con risposta corta
import sys, json, random
import numpy as np, torch, torch.nn.functional as F
from cancello import sporca, V, LL, QUI, Cod, mini
SI, NO = {'multihop', 'ordinal', 'superlative', 'difference', 'intersection'}, {'generic'}
def leggi(f): return [({'en': x['question']} | {L: x['translations'].get(L) for L in LL if L != 'en'}, x['complexityType'], x['id']) for x in json.load(open(f'/home/user/vere/mintaka/{f}.json'))]
if __name__ == '__main__':
    r = random.Random(6594); T = leggi('train'); dv = leggi('dev'); fuori = {x['id'] for f in ('val_tutte.json', 'p2.json', 'p3.json') for x in json.load(open(f'{V}/{f}'))} | {x['id'] for x in json.load(open('/home/user/vere/v1_test.json'))}; T = [x for x in T if x[2] not in fuori and 'mi' + x[2] not in fuori]
    si = [(q[L], 1, t) for q, t, _ in T if t in SI for L in r.sample(LL, 3) if q.get(L)]; no = [(q[L], 0, t) for q, t, _ in T if t in NO for L in LL if q.get(L)]; D = json.load(open(V + '/dom_tv.json')); mk = [x for x in D if x['id'].startswith('mk') and x['id'] not in fuori]; r.shuffle(mk); no += [(x['q'][L], 0, 'mkqa') for x in mk[:2200] for L in r.sample(LL, 4) if x['q'].get(L)]
    C = Cod(); m = mini.Mini(V + '/trovatore.bin'); medie = lambda X: np.stack([a[1] for a in m.ex.map(lambda q: m.medio(C.d(q)), X)]); Z = si + no; r.shuffle(Z); print('esempi', len(Z), 'composte', sum(k for _, k, _ in Z))
    X = torch.tensor(medie([sporca(r, q) for q, _, _ in Z])); y = torch.tensor([float(k) for _, k, _ in Z]); mu, sd = X.mean(0), X.std(0) + 1e-3; w = torch.zeros(384, requires_grad=True); b = torch.zeros(1, requires_grad=True); op = torch.optim.LBFGS([w, b], max_iter=300, line_search_fn='strong_wolfe')
    def f(): op.zero_grad(); l = F.binary_cross_entropy_with_logits((X - mu) / sd @ w + b, y) + 1e-3 * (w ** 2).sum(); l.backward(); return l
    op.step(f); w, b = w.detach(), b.detach(); p = lambda Q: torch.sigmoid((torch.tensor(medie(Q)) - mu) / sd @ w + b).numpy()
    for t in sorted(SI | NO | {'count', 'comparative'}):
        q = [d[L] for d, c, _ in dv if c == t for L in LL if d.get(L)]; v = p(q); print(f'dev {t:13} n {len(q):5}', ' '.join(f'≥{s}: {np.mean(v >= s):.3f}' for s in (.2, .3, .5, .7, .8, .9)))
    fac = json.load(open(QUI + '/../../vere/prove/cieche.json')); v = p([x['q'][L] for x in fac if x['tipo'] == 'f' for L in LL]); print('fatti facili, visti   ', ' '.join(f'≥{s}: {np.mean(v >= s):.3f}' for s in (.2, .3, .5, .7, .8, .9)))
    k = (w / sd).numpy(); json.dump({'w': [round(float(x), 6) for x in k], 'b': round(float(b - (mu * w / sd).sum()), 6)}, open(sys.argv[1], 'w'))
