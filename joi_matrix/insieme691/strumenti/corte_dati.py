# Joi 6.9.1 — conversazioni corte per la pagina vera: due frasi qualsiasi, UNO sfogo, tre cenni veri, una domanda di conoscenza, un cenno (che ora non deve più tenere l'ascolto). GPL-3.0.
# Uso: python3 corte_dati.py cartella val|cieca quante_per_lingua uscita.json [lingue]
import json, random, sys, numpy as np
U, S, N, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; LG = sys.argv[5].split(',') if len(sys.argv) > 5 else ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; s1 = json.load(open('/home/user/psico/esportato/rapporto.json'))['soglia_disagio']; O = []; g = random.Random(6910)
for l in LG:
    f = lambda n: [x for c in json.load(open(f'{U}/{n}_{S}_{l}.json')) for x in c]; V = f('vario'); P = np.fromfile(f'{U}/vario_{S}_{l}.let', np.float32).reshape(-1, 244)[:, 243]; C = f('cenni'); g.shuffle(C)
    sf = [x['q'] for x, p in zip(V, P) if x['m'] == 'ascolto' and p >= s1[l] and len(x['q'].split()) <= 25]; ch = [x['q'] for x, p in zip(V, P) if x['m'] == 'chiacchiera' and p < s1[l] and len(x['q'].split()) >= 4]; kn = [x['q'] for x in V if x['m'] == 'conoscenza'] or [x['q'] for c in json.load(open(f'{U}/{S}_{l}.json')) for x in c if x['m'] == 'conoscenza']
    for L in (sf, ch, kn): g.shuffle(L)
    for i in range(N):
        n = [C[(4 * i + j) % len(C)]['q'] for j in range(4)]; O.append([dict(m=m, q=q, d=f'{l}{i}', l=l) for m, q in (('chiacchiera', ch[2 * i]), ('chiacchiera', ch[2 * i + 1]), ('sfogo', sf[i]), ('cenno', n[0]), ('cenno', n[1]), ('cenno', n[2]), ('conoscenza', kn[i]), ('cenno_fuori', n[3]))])
json.dump(O, open(OUT, 'w'), ensure_ascii=False); print(len(O), 'conversazioni', sum(map(len, O)), 'frasi')
