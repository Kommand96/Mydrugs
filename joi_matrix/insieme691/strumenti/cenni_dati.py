# Joi 6.9.1 — cenni veri: battute brevi senza argomento («yes, I can try that», «not really») prese dalle conversazioni della 6.5.5 e della 6.5.6, con la loro traduzione. In inglese si riconoscono dalle parole (tutte di un elenco chiuso), non dalle regole di Joi: così si misura anche che cosa quelle regole non vedono. GPL-3.0.
# Uso: python3 cenni_dati.py cartella
import json, re, sys, random, collections
U = sys.argv[1]; OK = set("yes yeah yep no nope nah ok okay sure maybe perhaps probably alright right exactly true definitely absolutely certainly of course thanks thank you i i'm i'll i'd im it it's that that's this not do don't dont did didn't can can't could might may would will am is was be so think guess suppose believe know understand see agree hope mean try trying give want need to a the bit little really very sure much too also just well um hmm oh and but if there then what how why sounds sound makes make sense good fine great helpful nice idea like something anything maybe for me with at least all kind sort fair enough point work help start starting ready willing open let's let go on one some more now yet still".split())
AV = re.compile(r"^(yes|yeah|yep|no|nope|nah|ok|okay|sure|maybe|perhaps|probably|alright|right|exactly|true|definitely|absolutely|certainly|of course|thanks|thank you|i (don'?t|do|guess|think|suppose|believe|understand|see|agree|hope|can|could|might|will|would|know|want|need)|i'?(ll|m|d)|not|that|it|sounds|makes|fair|hmm|well|um|oh)\b", re.I)
nodo = lambda t: len(t.split()) <= 8 and '?' not in t and AV.match(t) and all(w in OK for w in re.findall(r"[a-z']+", t.lower().replace('’', "'")))
E = {'train': collections.Counter(), 'val': collections.Counter(), 'test': collections.Counter()}
for f in ('/home/user/hannah/sft/conversazioni.jsonl', '/home/user/psico/sft/conversazioni.jsonl'):
    for x in open(f):
        d = json.loads(x)
        if d.get('scartata') or d.get('sicurezza') or d.get('split') not in E: continue
        for r, t in d['turni'][1:]:
            if nodo(t): E[d['split']][t.strip()] += 1
visti = set(); 
for s in ('train', 'val', 'test'): E[s] = [t for t, _ in E[s].most_common() if t.lower().strip('.!, ') not in visti]; visti |= {t.lower().strip('.!, ') for t in E[s]}
for l in ('it', 'en', 'es', 'fr', 'de', 'nl', 'pt'):
    T = {}
    if l != 'en':
        for f in (f'/home/user/hannah/sft/traduzioni_{l}.jsonl', f'/home/user/psico/sft/traduzioni_{l}.jsonl'):
            for x in open(f):
                r = json.loads(x)
                if r.get('t'): T[r['en'].strip()] = r['t']
    for s in E:
        O = [dict(m='cenno', q=t if l == 'en' else T.get(t), en=t) for t in E[s]]; O = [o for o in O if o['q'] and len(o['q'].split()) <= 12]; g = random.Random(691); O = O[:500]; json.dump([[o] for o in O], open(f'{U}/cenni_{s}_{l}.json', 'w'), ensure_ascii=False)
        print(l, s, len(O), [o['q'] for o in g.sample(O, min(5, len(O)))])
