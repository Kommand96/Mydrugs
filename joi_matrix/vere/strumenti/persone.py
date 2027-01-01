# Domande e risposte scritte da persone: Aya Dataset e OASST2 (Apache 2.0). Sceglie coppie adatte a Joi e traduce in locale quelle inglesi. GPL-3.0.
# Uso: python3 persone.py scegli | it es fr de nl pt     -> vere/persone_<L>.jsonl  {q, r, f(onte), o(riginale), p(arte)}
import os, sys, re, json, gzip, collections, hashlib, random, time
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
V = os.environ.get('JOI_VERE', '/home/user/vere'); LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; AYA = dict(zip(['Italian', 'English', 'Spanish', 'French', 'German', 'Dutch', 'Portuguese'], LG))
# niente codice, giochi di ruolo, compiti di scrittura, opinioni politiche, consigli medici o legali, contenuti sessuali o violenti, identità di un'altra IA
VIA = re.compile(r"```|https?://|www\.|\bpython\b|javascript|\bcode\b|\bhtml\b|c\+\+|\bsql\b|linux|github|open ?assistant|language model|chatgpt|gpt-|openai|as an ai|como (?:modelo|ia\b|una ia|uma ia)|modelo de lengua|sprachmodell|modèle de langage|taalmodel|modello linguistico|"
    r"\bsex|porn|erot|\brape|viola(?:ción|tion|zione|ção)|suicid|zelfmoord|selbstmord|\bkill|bomb|weapon|\barma[s]?\b|droga|drug|cocain|heroin|\bnazi|hitler|abort|trump|biden|putin|bolsonaro|\blula\b|zelensk|ukrain|ucrain|israel|palestin|gaza|muslim|islam|\bjew|racis|\bgay\b|lesb|trans(?:gender|exual)|"
    r"dos(?:e|is|i|agem)\b|\bmg\b|medication|medicamento|farmac|medikament|médicament|diagnos|write (?:a|an|me)|escribe|schreib|écri[st]|scriv|schrijf|escrev|poem|poema|gedicht|poesia|essay|story|cuento|história sobre|rap\b|traduc|translat|übersetz|vertaal|traduz|tradui|sigu(?:e|iente)|following|seguent|suivant|folgend|volgend|seguinte|passage|paragra|artic|sentence|frase|satz|\bzin\b|text\b|texto|testo|texte|tekst|title|título|titolo|categor|vero o falso|true or false|verdadero|options?:|opciones", re.I)
ORA = re.compile(r"current|actual|attual|aktuell|huidig|atual|latest|recent|últim|ultim|derni|neuest|202\d|today|\bhoy\b|\boggi\b|heute|vandaag|hoje|aujourd|right now|this year|sri lanka", re.I)
INVOLUCRO = re.compile(r'^(?:Qual è la risposta (?:corretta )?a questa domanda|Rispondi alla (?:seguente )?domanda|Answer (?:this|the) question|Responde (?:a )?(?:esta|la) pregunta|Responda (?:a |à )?(?:esta |essa )?pergunta|Réponds à (?:cette|la) question|Beantwort\w* (?:de|die) (?:vraag|frage)|\d+[.)])\s*[:.\-]?\s*', re.I)
RISP = re.compile(r'^(?:(?:Certo|Sure|Claro|Bien sûr|Hallo|Hola|Hi|Hello)[^.!:]{0,40}[.!:]\s+)?(?:(?:La )?(?:risposta|answer|respuesta|réponse|antwort|antwoord|resposta)(?: corretta)?[^:]{0,40}:\s*)?', re.I)
CHIEDE = re.compile(r"^\W*(?:explain|describe|what|why|how|who|when|where|which|tell me|define|explica|qu[eé]|por|c[oó]mo|qui[eé]n|cu[aá]l|cu[aá]n|d[oó]nde|dime|spiega|cosa|che|perch|come|chi|qual|quand|dov|quant|dimmi|expliq|pourquoi|comment|qu['’]|quel|combien|où|dis|erkl|was|warum|wie|wer|wann|wo|welch|leg|wat|waarom|hoe|wanneer|waar|welk|o que|porqu|quem|onde|diga)", re.I)
FR = re.compile(r'(?<=[.!?])\s+(?=[A-ZÀ-Ý0-9¿¡"“(])')
def taglia(r, lim=520):
    r = re.sub(r'\*\*|__|^#+\s*|\[\d+\]', '', r, flags=re.M); r = re.sub(r'\s*\n\s*(?:[-•*]|\d+[.)])\s*', '; ', r); r = re.sub(r'\s+', ' ', r).strip(); o = ''
    for x in FR.split(r):
        if len(o) + len(x) > lim: break
        o += (' ' if o else '') + x
    return re.sub(r':;\s*', ': ', o)
parte = lambda q: (lambda h: 'test' if h < 10 else 'val' if h < 20 else 'train')(int(hashlib.sha1(q.encode()).hexdigest(), 16) % 100)
def scegli():
    import pyarrow.parquet as pq; D = {L: {} for L in LG}; c = collections.Counter()
    def metti(L, q, r, f):
        q = INVOLUCRO.sub('', re.sub(r'\s+', ' ', q).strip()).strip(' "“”'); q = q[:1].upper() + q[1:]; c[L, f, 'viste'] += 1
        if not 12 <= len(q) <= 160 or not (q.endswith('?') or CHIEDE.match(q)) or VIA.search(q) or ORA.search(q) or re.search(r'\ba\)|\b1\)', q) or VIA.search(r[:900]): return
        r = RISP.sub('', taglia(r)).strip(); r = r[:1].upper() + r[1:]
        if len(r) < 60 or r.count(';') > 6 or r.endswith(':') or re.match(r'(?:sure|of course|claro|por supuesto)\W*$', r, re.I): return
        if q not in D[L]: D[L][q] = {'q': q, 'r': r, 'f': f, 'o': L, 'p': parte(q)}; c[L, f, 'scelte'] += 1
    for x in pq.read_table(os.path.join(V, 'aya', 'train.parquet')).to_pylist():
        if x['language'] in AYA: metti(AYA[x['language']], x['inputs'], x['targets'], 'aya')
    for l in gzip.open(os.path.join(V, 'oasst2', 'ready.jsonl.gz')):
        p = json.loads(l)['prompt']; L = p['lang'][:2]
        if L not in LG: continue
        R = [r for r in p.get('replies') or [] if r['role'] == 'assistant' and not r.get('synthetic') and not r.get('deleted')]
        R.sort(key=lambda r: (r.get('rank') if r.get('rank') is not None else 9)); 
        if R and ((R[0].get('labels') or {}).get('quality') or {'value': .5})['value'] >= .5: metti(L, p['text'], R[0]['text'], 'oasst2')
    print(sorted(c.items())); g = random.Random(2)
    for L in LG:
        with open(os.path.join(V, f'persone0_{L}.jsonl'), 'w') as o:
            for d in D[L].values(): o.write(json.dumps(d, ensure_ascii=False) + '\n')
        for d in g.sample(list(D[L].values()), min(5, len(D[L]))): print(L, d['f'], '|', d['q'], '=>', d['r'][:220])
def traduci(L):
    from traduci import Traduttore; from traduci_corpus import ritocca
    R = [json.loads(l) for l in open(os.path.join(V, f'persone0_{L}.jsonl'))]; E = [json.loads(l) for l in open(os.path.join(V, 'persone0_en.jsonl'))]; T = Traduttore(L); pz = []
    for i, d in enumerate(E): pz.append((len(d['q']), i, -1, d['q'])); pz += [(len(x), i, j, x) for j, x in enumerate(FR.split(d['r']))]
    pz.sort(); tr = T.traduci([x[3] for x in pz]); m = {(i, j): ritocca(L, t) for (_, i, j, _), t in zip(pz, tr)}
    for i, d in enumerate(E): R.append({**d, 'q': m[i, -1], 'r': ' '.join(m[i, j] for j in range(len(FR.split(d['r']))))})
    with open(os.path.join(V, f'persone_{L}.jsonl'), 'w') as o:
        for d in R: o.write(json.dumps(d, ensure_ascii=False) + '\n')
    print(L, len(R), flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'scegli': scegli()
    else: [traduci(L) for L in sys.argv[1:]]
