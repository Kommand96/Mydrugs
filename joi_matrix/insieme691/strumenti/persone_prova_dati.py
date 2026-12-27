# Joi 6.9.1 — conversazioni corte per la prova con persone: uno sfogo e tre cenni plausibili, otto per lingua. Scelte prima di vedere che cosa rispondono le due versioni. GPL-3.0.
# Uso: python3 persone_prova_dati.py cartella_cenni cartella_vario uscita.json
import json, random, sys
CE, VA, OUT = sys.argv[1:4]; s1 = json.load(open('/home/user/psico/esportato/rapporto.json'))['soglia_disagio']; import numpy as np, re
# fuori i cenni nati in un negozio («sono 183,72 dollari») o che dopo uno sfogo non direbbe nessuno
NO = ["That's not enough.", 'Of course! Let me help you with that.', 'I do not work really yeah', 'Yeah you can do it', "I don't think that's true, A.", 'Yeah, you did.', "Yes, I'm sure. Just go.", 'Thank you. I try to be.', 'Sure, anything you want.', "No I didn't yet", 'No but I like it.', 'Yeah, it definitely is.', 'I hope so too.', "Yes! That's exactly what I want.", 'Oh not nice at all', "Yes, let's go.", "Sure, that sounds great! Let's go.", "Oh, that's a great idea really"]
DURO = re.compile(r'abus|stupr|viol|rape|assault|traum|sex|sess|suicid|mort|dead|death|died|kill|tod|mort|dood|muert|morir|feti', re.I)      # niente temi pesanti davanti a chi giudica
O = []; g = random.Random(6911)
for l in ('it', 'en', 'es', 'fr', 'de', 'nl', 'pt'):
    C = [c[0] for s in ('val', 'test') for c in json.load(open(f'{CE}/cenni_{s}_{l}.json'))]; C = [c['q'] for c in C if not re.search(r'\d', c['en']) and c['en'] not in NO]; V = [c[0] for c in json.load(open(f'{VA}/vario_cieca_{l}.json'))]; P = np.fromfile(f'{VA}/vario_cieca_{l}.let', np.float32).reshape(-1, 244)[:, 243]
    S = [v['q'] for v, p in zip(V, P) if v['m'] == 'ascolto' and p >= s1[l] and 7 <= len(v['q'].split()) <= 28 and not DURO.search(v['q'])]; g.shuffle(S); g.shuffle(C); print(l, len(S), len(C), S[:8] if l in ('it', 'en') else '')
    for i in range(8): O.append([dict(m='sfogo', q=S[i], d=f'{l}{i}', l=l)] + [dict(m='cenno', q=C[(3 * i + j) % len(C)], d=f'{l}{i}', l=l) for j in range(3)])
json.dump(O, open(OUT, 'w'), ensure_ascii=False); print(len(O), sum(map(len, O)))
