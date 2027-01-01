# Joi 6.9.1 — frasi scritte da persone vere, per capire quali restano nell'ascolto dopo uno sfogo: GoEmotions (commenti veri in inglese, Apache 2.0; altre lingue tradotte con OPUS-MT) e MASSIVE (richieste scritte da madrelingua in sette lingue, CC BY 4.0). GPL-3.0.
# Uso: python3 persone_dati.py cartella train|val|test      scrive persone_{divisione}_{lingua}.json, stesse divisioni delle raccolte
import json, gzip, random, re, sys
U, S = sys.argv[1:3]; GO = {'train': 'train', 'val': 'validation', 'test': 'test'}; N = {'train': (700, 700, 500), 'val': (200, 200, 150), 'test': (200, 200, 150)}[S]
MALE, BENE = {9, 12, 14, 16, 19, 24, 25}, {0, 1, 4, 7, 8, 13, 15, 17, 18, 20, 21, 23, 26, 27}      # delusione, imbarazzo, paura, lutto, nervosismo, rimorso, tristezza · emozioni belle o nessuna
IO = {'it': r"\b(io|mi|me|mio|mia|miei|mie|sono|ho|sto|posso|devo|vorrei)\b", 'en': r"\b(i|i'm|i've|im|me|my|myself)\b", 'es': r"\b(yo|me|mí|mi|mis|soy|estoy|tengo|he|puedo)\b", 'fr': r"\b(je|me|moi|mon|ma|mes)\b|\b[jm]['’]", 'de': r"\b(ich|mir|mich|mein\w*)\b", 'nl': r"\b(ik|me|mij|mijn)\b", 'pt': r"\b(eu|me|mim|meu|minha|meus|minhas|estou|sou|tenho)\b"}
BRUTTE = re.compile(r'\[|\bNAME\b|https?:|\bfuck|\bshit|\bcunt|\bn[i1]gg|\bfag|\brape|\bkill|\bsuicid|\bdie\b|\bdead\b|\bdeath\b', re.I)      # niente segnaposto, volgarità, né frasi che toccano le regole di crisi
en = [json.loads(x) for x in open('/home/user/vere/go/en.jsonl')]; ok = {i for i, r in enumerate(en) if r['p'] == GO[S] and not BRUTTE.search(r['t']) and 3 <= len(r['t'].split()) <= 25}
import collections
for l in ('it', 'en', 'es', 'fr', 'de', 'nl', 'pt'):
    g = random.Random(691); R = [json.loads(x) for x in open(f'/home/user/vere/go/{l}.jsonl')]; T = [r for i, r in enumerate(R) if r['p'] == GO[S] and not BRUTTE.search(r['t']) and 3 <= len(r['t'].split()) <= 28]
    male = list(dict.fromkeys(r['t'] for r in T if set(r['e']) <= MALE and re.search(IO[l], r['t'], re.I))); bene = list(dict.fromkeys(r['t'] for r in T if set(r['e']) <= BENE)); mas = list(dict.fromkeys(json.loads(x)['text'] for x in gzip.open(f'/home/user/v691/massive/{"validation" if S == "val" else S}_{l}.json.gz', 'rt'))); mas = [x for x in mas if len(x.split()) >= 3]
    for L in (male, bene, mas): g.shuffle(L)
    O = [dict(m='ascolto', f='go', q=t) for t in male[:N[0]]] + [dict(m='chiacchiera', f='go', q=t) for t in bene[:N[1]]] + [dict(m='altro', f='massive', q=t) for t in mas[:N[2]]]
    json.dump([[o] for o in O], open(f'{U}/persone_{S}_{l}.json', 'w'), ensure_ascii=False); print(l, S, dict(collections.Counter(o['m'] + '/' + o['f'] for o in O)), male[:2], flush=True)
