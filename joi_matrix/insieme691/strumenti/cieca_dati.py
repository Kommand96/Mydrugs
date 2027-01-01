# Joi 6.9.1 — dati per la prova cieca, generati DOPO il protocollo. GPL-3.0.
# 1) dialoghi mai aperti: sedute CACTUS mai estratte prima (divisione «test» per pensiero, la stessa regola della 6.5.6), tradotte qui con OPUS-MT in locale; Persona-Chat e ConvMix «test» mai usati nella prova della 6.9.  -> cieca_{l}.json
# 2) frasi singole «test» mai estratte (né in vario_test né in vario_test2)  -> vario_cieca_{l}.json      3) persone_test e cenni_test -> persone_cieca, cenni_cieca
# Uso: python3 cieca_dati.py cartella dialoghi | varie <lingua>
import sys, os, json, glob, random, re, collections
QUI = os.path.dirname(os.path.abspath(__file__)); U, COSA = sys.argv[1:3]; V69 = '/home/user/v690/g'; H, P, C = '/home/user/hannah/sft', '/home/user/psico/sft', '/home/user/v670/dati'; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; MODI = ['chiacchiera', 'ascolto', 'conoscenza']
sys.path[:0] = [os.path.join(QUI, '../../sft/strumenti'), os.path.join(QUI, '../../psico/strumenti'), os.path.join(QUI, '../../insieme69/strumenti')]
if COSA == 'varie':
    l = sys.argv[3]; import esporta_psi as X; sys.argv = ['x', U, l]; import vario_dati as W
    gia = {c[0]['q'] for n in ('test', 'test2') for c in json.load(open(f'{V69}/vario_{n}_{l}.json'))}; E = X.esempi(l, ('test',), 6000, 69); V = {1: {}, 0: {}}; g = random.Random(691)
    for t, d, _, en in E:
        if t not in gia and d in V and en and 2 <= len(t.split()) <= 60: V[d][t] = 1
    def meta(L, n): c = [t for t in L if len(t.split()) <= 12]; g.shuffle(c); L = list(L); g.shuffle(L); return list(dict.fromkeys(c[:n // 2] + L))[:n]
    K = []
    for x in W.MK['test']:
        t = x['question'] if l == 'en' else (x['translations'] if isinstance(x['translations'], dict) else W.ast.literal_eval(x['translations'])).get(l)
        if t and t not in gia: K.append(t)
    g.shuffle(K); O = [dict(m='ascolto', q=t) for t in meta(V[1], 300)] + [dict(m='chiacchiera', q=t) for t in meta(V[0], 300)] + [dict(m='conoscenza', q=t) for t in K[:150]]
    json.dump([[o] for o in O], open(f'{U}/vario_cieca_{l}.json', 'w'), ensure_ascii=False); print(l, collections.Counter(o['m'] for o in O)); sys.exit()
import importlib.util, traduci_corpus as TC; from traduci import Traduttore
_s = importlib.util.spec_from_file_location('estrai656', os.path.join(QUI, '../../psico/strumenti/estrai.py')); T6 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T6)      # ce n'è un altro con lo stesso nome in sft/
usati = set()      # dialoghi già aperti in qualunque lingua
for f in glob.glob(f'{V69}/test_*.json'): usati |= {x.get('d') for c in json.load(open(f)) if isinstance(c, list) for x in c}
estratte = {json.loads(x)['id'].rsplit('-', 1)[0] for n in ('conversazioni', 'conversazioni_extra_en') for x in open(f'{P}/{n}.jsonl') if '"cactus' in x}
r = json.load(open(f'{T6.B}/cactus/cactus.json')); nuovi = [i for i in range(len(r)) if f'cactus-{i}' not in estratte and T6.split_di('cactus|' + r[i]['thought']) == 'test']; pens = {json.loads(x)['id'].split('-')[1] for x in open(f'{P}/conversazioni.jsonl') if '"cactus' in x}; visti = {r[int(i)]['thought'] for i in pens}; nuovi = [i for i in nuovi if r[i]['thought'] not in visti]
random.Random(691).shuffle(nuovi); print('sedute mai estratte, con un pensiero mai visto:', len(nuovi)); src = T6.__dict__; codice = open(T6.__file__).read(); A = []
i0 = codice.index('    def una(i):'); i1 = codice.index('    tradotte, extra = [], []'); ns = dict(src); ns['r'] = r; import textwrap; exec(textwrap.dedent(codice[i0:i1]), ns)      # la stessa funzione della 6.5.6
seen = set()
for i in nuovi:
    if r[i]['thought'] in seen: continue
    d = max(ns['una'](i), key=lambda c: len(c['turni']), default=None)
    if d: q = [t for x, t in d['turni'] if x == 'u'][:14]
    if d and len(q) >= 4 and max(map(len, q)) <= 300: A.append((d['id'], q)); seen.add(r[i]['thought'])
    if len(A) >= 80: break
PC = [json.loads(x) for x in open(f'{H}/conversazioni.jsonl') if '"persona_chat"' in x]; PC = [(d['id'], [t for x, t in d['turni'] if x == 'u'][:14]) for d in PC if d['split'] == 'test' and not d.get('scartata') and not d.get('sicurezza') and d['id'] not in usati]
PC = [x for x in PC if len(x[1]) >= 4 and max(map(len, x[1])) <= 300]; print('ascolto', len(A), 'chiacchiera', len(PC)); F = list(dict.fromkeys(t for _, q in A for t in q))
for l in LG:
    if l == 'en': t = {x: x for x in F}; tp = None
    else:
        M = Traduttore(l); pez = [(i, *TC.separa_emoji(p)) for i, f in enumerate(F) for p in TC.proposizioni(f)]; da = sorted([(k, x) for k, (_, x, _) in enumerate(pez) if re.search('[A-Za-z0-9]', x)], key=lambda x: len(x[1])); res = {k: y for (k, _), y in zip(da, M.traduci([x for _, x in da]))}; un = [[] for _ in F]
        for k, (i, x, e) in enumerate(pez): un[i].append(TC.ritocca(l, res.get(k, x)).strip())
        t = {f: ' '.join(x for x in u if x) for f, u in zip(F, un)}; tp = {x['en']: x['t'] for x in map(json.loads, open(f'{H}/traduzioni_{l}.jsonl')) if x.get('t')}
    f = f'{C}/convmix_test_{l}.json'
    if l == 'en': f = next(os.path.join(f'{C}/convmix_test', x) for x in sorted(os.listdir(f'{C}/convmix_test')) if x.endswith('.json') and 'ALL' in x)
    D = {'ascolto': [(i, [t[x] for x in q]) for i, q in A], 'chiacchiera': [(i, q if l == 'en' else [tp.get(x) for x in q]) for i, q in PC], 'conoscenza': [(f'convmix_test{i}', [x['question'] for x in c['questions']]) for i, c in enumerate(json.load(open(f))) if f'convmix_test{i}' not in usati]}
    g = random.Random(6910); O = []
    for m in MODI: D[m] = [x for x in D[m] if all(x[1])]; D[m].sort(); random.Random(m + 'cieca').shuffle(D[m])
    while len(O) < 60:
        c, u = [], None
        for _ in range(4):
            k = [m for m in MODI if m != u and D[m]]
            if not k: break
            u = g.choice(k); i, x = D[u].pop(); c += [dict(m=u, q=y, d=i) for y in x]
        if len({x['d'] for x in c}) < 4: break
        O.append(c)
    json.dump(O, open(f'{U}/cieca_{l}.json', 'w'), ensure_ascii=False); print(l, len(O), 'conversazioni', sum(map(len, O)), 'frasi', collections.Counter(x['m'] for c in O for x in c), flush=True)
