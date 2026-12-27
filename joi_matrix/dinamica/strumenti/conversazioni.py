# Dinamica fra moduli — le conversazioni: dialoghi interi uno dopo l'altro, in tre modi: chiacchiera (Persona-Chat, MIT; persone), ascolto (CACTUS, GPL; sintetici), conoscenza (ConvMix, CC BY 4.0; persone). Solo le frasi della persona.
# La lunghezza di ogni tratto è quella vera del dialogo. Traduzioni in italiano: OPUS-MT, già fatte per la 6.5.5, la 6.5.6 e la 6.7. GPL-3.0.
# Uso: python3 conversazioni.py cartella      scrive taratura_{l}.json, scelta_{l}.json, cieca_{l}.json: [[{ m, q }, …], …], una lista di conversazioni lunghe; seme fisso, nessun dialogo in due parti
import json, random, sys, os
U = sys.argv[1]; os.makedirs(U, exist_ok=True); H, P, C = '/home/user/hannah/sft', '/home/user/psico/sft', '/home/user/v670/dati'; MODI = ['chiacchiera', 'ascolto', 'conoscenza']
def tr(f): return {x['en']: x['t'] for x in map(json.loads, open(f)) if x.get('t')}
def dialoghi(f, fonti, l, T):
    O = []
    for d in map(json.loads, open(f)):
        if not any(d['fonte'].startswith(x) for x in fonti) or d.get('scartata'): continue
        q = [t if l == 'en' else T.get(t) for r, t in d['turni'] if r == 'u']
        if len(q) >= 3 and all(q) and max(map(len, q)) <= 300: O.append((d['id'], q))
    return O
def convmix(f): return [('cm' + str(i), [x['question'] for x in c['questions']]) for i, c in enumerate(json.load(open(f)))]
for l in ('it', 'en'):
    g = random.Random(6900); T = tr(f'{H}/traduzioni_{l}.jsonl') if l != 'en' else None; TP = tr(f'{P}/traduzioni_{l}.jsonl') if l != 'en' else None
    D = {'chiacchiera': dialoghi(f'{H}/conversazioni.jsonl', ['persona_chat'], l, T), 'ascolto': dialoghi(f'{P}/conversazioni.jsonl', ['cactus'], l, TP), 'conoscenza': convmix(f'{C}/convmix_train/train_set_ALL.json' if l == 'en' else f'{C}/convmix_train_{l}.json')}
    for m in MODI: D[m].sort(key=lambda x: x[0]); random.Random(m).shuffle(D[m]); print(l, m, len(D[m]), 'dialoghi, lunghezza media', round(sum(len(q) for _, q in D[m]) / len(D[m]), 1))
    n = min(len(D[m]) for m in MODI); q = [0, n // 2, n * 3 // 4, n]
    for nome, a, z in zip(('taratura', 'scelta', 'cieca'), q, q[1:]):
        R = {m: D[m][a:z][::-1] for m in MODI}; O = []
        while True:
            c, u = [], None
            for _ in range(12):
                k = [m for m in MODI if m != u and R[m]]
                if not k: break
                u = g.choice(k); i, x = R[u].pop(); c += [dict(m=u, q=t, d=i) for t in x]
            if len({x['d'] for x in c}) < 12: break
            O.append(c)
        json.dump(O, open(f'{U}/{nome}_{l}.json', 'w'), ensure_ascii=False); print(' ', nome, len(O), 'conversazioni', sum(map(len, O)), 'frasi')
