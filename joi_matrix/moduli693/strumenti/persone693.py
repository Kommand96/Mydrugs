#!/usr/bin/env python3
# Joi 6.9.3, curiosita': da Multi-Session Chat (Xu e altri 2021, ParlAI, MIT) le caratteristiche di ogni persona (dalle schede e da cio' che dice) e le domande che le persone si fanno.
# Uso: persone693.py <cartella dei msc_*.jsonl> <uscita.json>     GPL-3.0.
import json, re, sys, collections
R = lambda s: re.compile(s, re.I)
NEG = R(r"\b(?:don't|do not|doesn't|never|hate|can't stand|not (?:a|an|into|big|much)|no longer|dislike|haven't|isn't|without|used to|didn't)\b")
# caratteristica: valore -> espressione nelle frasi in prima persona; '-' = come si dice di no
ATT = {
 'animali': {'cane': r"\b(?:my|have|has|own|got|a|an|two|three|our) (?:\w+ ){0,3}(?:dogs?|pupp(?:y|ies)|german shepherd|retriever|poodle|terrier|bulldog|pitbull|corgi)\b", 'gatto': r"\b(?:my|have|own|got|a|an|two|three|four|our) (?:\w+ ){0,2}(?:cats?|kittens?)\b", 'altro': r"\b(?:my|have|own|got|a|two|three|our) (?:\w+ ){0,2}(?:horses?|parrots?|rabbits?|bunny|hamsters?|turtles?|fish tank|lizards?|snakes?|iguana|ferrets?|chickens|guinea pigs?)\b", 'nessuno': r"\b(?:no|any|don't have|do not have) (?:\w+ )?(?:pets?|dogs?|animals)\b|\bnot? pets\b"},
 'lavoro': {'studia': r"\b(?:student|studying|i study|in (?:college|grad school|high school|university)|go to (?:college|school)|my (?:major|classes|degree)|majoring)\b", 'lavora': r"\bi (?:work|teach|am employed|manage)\b|\bi'm (?:a|an) (?:\w+ ){0,2}(?:teacher|nurse|engineer|lawyer|chef|cook|accountant|programmer|manager|worker|driver|artist|writer|doctor|secretary|farmer|mechanic|librarian|designer|salesman|janitor|musician|photographer|vet\w*|dancer|coach|bartender|waitress|waiter|cashier|electrician|plumber|firefighter|police\w*)\b|\bmy (?:job|boss|work|career|office|coworkers)\b", 'casa': r"\b(?:retired|unemployed|stay at home|stay-at-home|lost my job|looking for (?:a|work)|between jobs|housewife|don't (?:have a job|work))\b"},
 'musica': {'rock': r"\b(?:rock(?: ?(?:and|n|&) ?roll)?(?: music| bands?)?|metal|punk|metallica|led zeppelin|ac/dc|nirvana|the beatles|aerosmith|guns n)\b", 'pop': r"\b(?:pop music|love pop|taylor swift|katy perry|lady gaga|justin bieber|bruno mars|ed sheeran|beyonce|adele|ariana|coldplay|imagine dragons)\b", 'classica': r"\b(?:classical(?: music)?|jazz|blues|opera|mozart|beethoven)\b", 'country': r"\b(?:country (?:music|songs?|singers?)|garth brooks|bluegrass|folk music)\b", 'rap': r"\b(?:rap|hip[- ]?hop|r&b|r and b|eminem|kanye|drake)\b"},
 'sport': {'palestra': r"\b(?:gym|lift(?:ing)? weights|weight ?lifting|work(?:ing)? out|yoga|crossfit|bodybuild\w*|exercis\w+)\b", 'aria': r"\b(?:hik(?:e|es|ing)|run(?:ning)? (?:marathons?|every|in the|track)|jog\w*|marathons?|bik(?:e|ing)|cycling|swim\w*|surf\w*|ski(?:ing)?|climb\w*|camping|kayak\w*|fishing)\b", 'squadra': r"\b(?:soccer|basketball|baseball|football|volleyball|hockey|softball|tennis|rugby|golf)\b"},
 'cibo': {'pizza': r"\b(?:pizza|pasta|spaghetti|lasagna|italian food|cheeseburgers?|burgers?)\b", 'carne': r"\b(?:steaks?|meat|barbecue|bbq|bacon|chicken|ribs|hot ?dogs?|grill(?:ing)?)\b", 'verdure': r"\b(?:vegans?|vegetarian|salads?|veggies|vegetables|don't eat meat|healthy food)\b", 'dolci': r"\b(?:chocolate|ice cream|cakes?|cookies|candy|desserts?|sweets|cupcakes?)\b", 'mondo': r"\b(?:sushi|mexican|tacos?|chinese food|thai|indian food|curry|seafood|noodles|asian food)\b"},
 'cucina': {'si': r"\b(?:cooking|i cook|to cook|baking|to bake|i bake|chef|recipes?)\b", '-': 'can.t cook|hate cooking|not cook|don.t cook'},
 'lettura': {'si': r"\b(?:reading|to read|i read|books?|novels?|bookworm|harry potter|library)\b", '-': 'don.t read|not read|hate reading'},
 'film': {'si': r"\b(?:movies?|films?|netflix|tv shows?|watch(?:ing)? tv|anime|series|cinema|star wars|game of thrones)\b", '-': 'don.t watch|no tv'},
 'giochi': {'si': r"\b(?:video ?games?|gam(?:er|ing)|xbox|playstation|nintendo|fortnite|call of duty|minecraft|warcraft|play games)\b", '-': 'don.t play (?:video|games)|not a gamer'},
 'strumento': {'si': r"\b(?:play(?:ing|s)? (?:the |my )?(?:guitar|piano|drums|violin|bass|flute|cello|saxophone|trumpet|banjo|keyboard)|guitarist|drummer|pianist|my (?:guitar|piano|violin))\b", '-': 'don.t play (?:any|an) instr'},
 'viaggi': {'si': r"\b(?:travel(?:l?ing|s|ed)?|vacations?|trips?|been to (?:europe|italy|france|japan|spain|mexico)|visit(?:ed)? \w+ countries|road trip)\b", '-': 'never (?:traveled|left)|don.t travel|hate (?:flying|travel)'},
 'luogo': {'citta': r"\b(?:live|living|moved|apartment|grew up|born) (?:\w+ ){0,4}(?:city|new york|nyc|chicago|los angeles|boston|houston|seattle|san francisco|atlanta|dallas|downtown)\b|\bcity (?:girl|guy|life)\b", 'campagna': r"\b(?:live|living|grew up|raised|born) (?:\w+ ){0,4}(?:farm|small town|country|countryside|ranch|rural|woods|village)\b", 'mare': r"\b(?:live|living|house|grew up) (?:\w+ ){0,4}(?:beach|ocean|coast|lake|mountains?|island)\b"},
 'arte': {'si': r"\b(?:paint(?:ing|s|er)?|draw(?:ing)?|artist|photograph\w*|knit\w*|crafts?|sew(?:ing)?|crochet\w*|pottery|sculpt\w*|writing (?:poems|poetry|stories)|write (?:poems|poetry|stories))\b", '-': 'can.t draw|not artistic|not creative'},
 'fratelli': {'si': r"\bmy (?:\w+ )?(?:brothers?|sisters?|siblings?|twin)\b|\bhave (?:\w+ ){1,2}(?:brothers?|sisters?|siblings?)\b", 'no': r"\bonly child\b|\bno (?:siblings|brothers|sisters)\b|\bany (?:siblings|brothers|sisters)\b"},
 'colore': {'blu': r"\bfavou?rite colou?r (?:is|are) (?:\w+ )?blue|\blove (?:the colou?r )?blue\b", 'rosso': r"\bfavou?rite colou?r is (?:\w+ )?red", 'verde': r"\bfavou?rite colou?r is (?:\w+ )?green", 'viola': r"\bfavou?rite colou?r is (?:\w+ )?(?:purple|pink|violet)|\blove (?:pink|purple)\b", 'altro': r"\bfavou?rite colou?r is (?:\w+ )?(?:yellow|orange|black|white|brown|gray|grey|teal|turquoise)"},
 'giardino': {'si': r"\b(?:garden(?:ing|s)?|plants|flowers|grow (?:my own|vegetables|tomatoes))\b", '-': 'no garden|kill plants'},
 'figli': {'si': r"\bmy (?:\w+ )?(?:kids?|children|sons?|daughters?|baby)\b|\bhave (?:\w+ ){1,2}(?:kids?|children|sons?|daughters?)\b|\b(?:mom|mother|father|dad) of\b", 'no': r"\b(?:no|any) (?:kids|children)\b"},
 'coppia': {'si': r"\bmy (?:\w+ )?(?:husband|wife|boyfriend|girlfriend|fianc\w+|partner|spouse)\b|\bi(?:'m| am| got) (?:married|engaged)\b", 'no': r"\b(?:i'm|i am) (?:\w+ )?(?:single|divorced)\b|\bnot married\b"},
}
SI = [a for a, v in ATT.items() if '-' in v]
# domanda -> (caratteristica, valore chiesto o None)
DOM = [('animali', None, r"\b(?:any|have|own) (?:\w+ )?(?:pets?|animals)\b|\bwhat (?:kind|type) of (?:pets?|animals?)"), ('animali', 'cane', r"\byou (?:have|like|own) (?:a |any )?dogs?\b"), ('animali', 'gatto', r"\byou (?:have|like|own) (?:a |any )?cats?\b"),
 ('lavoro', None, r"\bwhat do you do(?: for (?:a living|work))?\s*\?|\b(?:where|what) (?:do|kind of work do) you (?:work|do for)|\bwhat (?:is|'s) your (?:job|occupation|profession)|\bdo you (?:work|have a job)\b"), ('lavoro', 'studia', r"\bare you (?:a student|in (?:school|college))|\bdo you go to (?:school|college)|\bwhat are you studying"),
 ('musica', None, r"\b(?:what|which) (?:kind|type|sort|genre)s? of music|\blike music\b|\bfavou?rite (?:band|music|singer|song|artist)|\blisten to\b.*\?"), ('musica', 'country', r"\byou like country"), ('musica', 'rock', r"\byou like (?:rock|metal)"),
 ('sport', None, r"\b(?:like|play|watch|into) (?:any )?sports?\b|\bwork out\b|\bfavou?rite sport|\bdo you exercise"), ('cibo', None, r"\bfavou?rite (?:food|meal|dish)|\bwhat (?:kind|type)s? of food|\blike to eat"), ('cibo', 'pizza', r"\byou like (?:pizza|italian|pasta)"), ('cibo', 'verdure', r"\byou (?:a )?(?:vegan|vegetarian)"),
 ('cucina', None, r"\byou (?:like to |enjoy |like )?(?:cook|bake|cooking|baking)\b"), ('lettura', None, r"\byou (?:like to |enjoy |like )?(?:read|reading)\b|\bfavou?rite (?:book|author)|\bwhat (?:kind|type)s? of books"), ('film', None, r"\bfavou?rite (?:movie|film|show|tv)|\blike (?:to watch )?(?:movies|tv)|\bwhat (?:kind|type)s? of (?:movies|shows)|\bwatch (?:movies|tv|any)"),
 ('giochi', None, r"\b(?:video ?games?|gamer)\b.*\?"), ('strumento', None, r"\bplay (?:any |an |a |the )?(?:musical )?(?:instruments?|guitar|piano|drums)"), ('viaggi', None, r"\byou (?:like to |enjoy |like |ever |been )?(?:travel|travell?ing|traveled)\b|\bbeen to\b"), ('luogo', None, r"\bwhere (?:do|are) you (?:live|from|living)\b|\blive in the (?:city|country)"),
 ('arte', None, r"\byou (?:like to |enjoy |like |an? )?(?:paint|draw|artist|art|artistic|drawing|painting)\b"), ('fratelli', None, r"\b(?:any|have) (?:siblings|brothers|sisters)"), ('colore', None, r"\bfavou?rite colou?r"), ('giardino', None, r"\byou (?:like to |enjoy |have a |like )?garden"), ('figli', None, r"\b(?:any|have) (?:kids|children)"), ('coppia', None, r"\b(?:are you|you) (?:married|single|dating)|\bhave a (?:boyfriend|girlfriend|husband|wife)")]
C = {a: {k: R(v) for k, v in q.items()} for a, q in ATT.items()}; D = [(a, v, R(e)) for a, v, e in DOM]
SINO = (R(r"^\W*(?:yes|yeah|yep|yup|sure|i do|i am|i have|of course|absolutely|definitely|oh yes|i love|i like)\b"), R(r"^\W*(?:no|nope|nah|not really|i don't|i do not|never|not at|unfortunately|sadly no|i'm not|i am not)\b"))
def frasi(t): return [s.strip() for s in re.split(r'(?<=[.!?])\s+', t.replace('’', "'").replace("i've", "i have").replace("I've", 'I have').replace("don t", "don't")) if s.strip()]
def leggi(s, o):
    if s.endswith('?') or not re.search(r"\b(?:i|i'm|my|me|we|our|mine)\b", s, re.I): return
    for a, q in C.items():
        for k, r in q.items():
            if k == '-':
                if r.search(s): o.setdefault(a, 'no')
            elif r.search(s) and (k in ('nessuno', 'no', 'casa') or not NEG.search(s)): o.setdefault(a, k)
def domanda(t):
    for s in frasi(t)[::-1]:
        if s.endswith('?'):
            for a, v, r in D:
                if r.search(s): return a, v
    return None
def main(cart, esce):
    out = {}
    for f in ('train', 'valid', 'test'):
        P = []
        for l in open(f'{cart}/msc_{f}.jsonl'):
            d = json.loads(l); S = [{}, {}]; RI = [{}, {}]; Q = [[], []]
            for i, p in enumerate(d['init_personas']):
                for t in p['text']: [leggi(s, S[i]) for s in frasi(t)]
            for s in d['sessions']:
                for p in s['personas']: [leggi(x, S[int(p['speaker'][-1]) - 1]) for t in p['text'] for x in frasi(t)]
            noto = [{}, {}]      # che cosa di i e' gia' uscito nel dialogo
            for s in d['sessions']:
                T = s['dialogue']
                for j, t in enumerate(T):
                    i = int(t['speaker'][-1]) - 1; q = domanda(t['text']); prima = dict(noto[1 - i]); contesto = T[j - 1]['text'] if j else ''
                    for x in frasi(t['text']): leggi(x, noto[i])
                    if j and (z := domanda(T[j - 1]['text'])):      # risposta a una domanda: anche i «no»
                        a, v = z; y = SINO[0].search(t['text']); n = SINO[1].search(t['text']); r = {}; leggi_r(t['text'], a, v, bool(y), bool(n), r)
                        if r: RI[i].setdefault(a, r[a]); noto[i].setdefault(a, r[a])
                    if q: Q[i].append(dict(a=q[0], v=q[1], noto=prima, c=contesto[-200:]))
            for i in (0, 1): P.append(dict(s={**noto[i], **S[i]}, r=RI[i], q=Q[i]))
        out[f] = P; n = sum(len(p['s']) for p in P); print(f, len(P), 'persone; caratteristiche note a testa', round(n / len(P), 2), '; domande riconosciute', sum(len(p['q']) for p in P), '; risposte lette', sum(len(p['r']) for p in P))
    json.dump(out, open(esce, 'w'))
    for a in ATT: c = collections.Counter(p['s'].get(a) for p in out['train']); r = collections.Counter(p['r'].get(a) for p in out['train']); del c[None], r[None]; print(f'{a:10s} schede+frasi {dict(c.most_common())}   risposte {dict(r.most_common())}')
def leggi_r(t, a, v, y, n, r):
    for k, e in C[a].items():
        if k != '-' and e.search(t) and not n: r[a] = k; return
    if a in SI: r.update({a: 'si'} if y else {a: 'no'} if n else {}); return
    if v and y: r[a] = v
    elif n and not v and a in ('animali',): r[a] = 'nessuno'
    elif a in ('fratelli', 'figli', 'coppia') and (y or n): r[a] = 'si' if y else 'no'
if __name__ == '__main__': main(*sys.argv[1:3])
