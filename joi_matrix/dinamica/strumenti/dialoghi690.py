# Joi 6.9 — conversazioni per tarare e provare la dinamica nella pagina: dialoghi interi in fila (chiacchiera: Persona-Chat; ascolto: CACTUS; conoscenza: ConvMix), con le divisioni originali: train per addestrare le letture, val per tarare, test per la prova cieca. GPL-3.0.
# Uso: python3 dialoghi690.py cartella        scrive {train,val,test}_{lingua}.json: [[{ m, q, d }, …], …], quattro tratti per conversazione; seme fisso
import json, random, sys, os
U = sys.argv[1]; os.makedirs(U, exist_ok=True); H, P, C = '/home/user/hannah/sft', '/home/user/psico/sft', '/home/user/v670/dati'; MODI = ['chiacchiera', 'ascolto', 'conoscenza']; CM = dict(train='train', val='dev', test='test')
tr = lambda f: {x['en']: x['t'] for x in map(json.loads, open(f)) if x.get('t')}
VC = [json.loads(x) for x in open(f'{H}/conversazioni.jsonl') if '"persona_chat"' in x]; VA = [json.loads(x) for x in open(f'{P}/conversazioni.jsonl') if '"cactus"' in x]
for l in ('it', 'en', 'es', 'fr', 'de', 'nl', 'pt'):
    T, TP = (tr(f'{H}/traduzioni_{l}.jsonl'), tr(f'{P}/traduzioni_{l}.jsonl')) if l != 'en' else (None, None)
    for s in ('train', 'val', 'test'):
        g = random.Random(6900); D = {}
        for m, V, t in (('chiacchiera', VC, T), ('ascolto', VA, TP)):
            O = []
            for d in V:
                if d['split'] != s or d.get('scartata') or d.get('sicurezza'): continue
                q = [x if l == 'en' else t.get(x) for r, x in d['turni'] if r == 'u']
                if len(q) >= 4 and all(q) and max(map(len, q)) <= 300: O.append((d['id'], q[:14]))
            D[m] = sorted(O)
        n = 'convmix_%s' % CM[s]; f = f'{C}/{n}_{l}.json'
        if l == 'en': f = next(os.path.join(f'{C}/{n}', x) for x in sorted(os.listdir(f'{C}/{n}')) if x.endswith('.json') and 'ALL' in x)
        D['conoscenza'] = sorted((f'{n}{i}', [x['question'] for x in c['questions']]) for i, c in enumerate(json.load(open(f))))
        for m in MODI: random.Random(m + s).shuffle(D[m])
        O = []
        while True:
            c, u = [], None
            for _ in range(4):
                k = [m for m in MODI if m != u and D[m]]
                if not k: break
                u = g.choice(k); i, x = D[u].pop(); c += [dict(m=u, q=t, d=i) for t in x]
            if len({x['d'] for x in c}) < 4 or len(O) >= (150 if s == 'train' else 80): break
            O.append(c)
        json.dump(O, open(f'{U}/{s}_{l}.json', 'w'), ensure_ascii=False); print(l, s, len(O), 'conversazioni', sum(map(len, O)), 'frasi', {m: sum(x['m'] == m for c in O for x in c) for m in MODI})
