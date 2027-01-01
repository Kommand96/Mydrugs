# Temi del disagio: etichette deboli sull'inglese (valgono per la traduzione della stessa frase), e idoneità delle risposte.
import re, collections, math
TEMI = {
 'lavoro': r"job|at work|from work|work (is|has|was|life|environment|stress)|(my|your) work|workplace|workload|career|promotion|office|manager|employ\w*|fired|laid off|project|deadlines?|profession\w*|business",
 'soldi': r"money|debts?|financ\w*|bills?|afford|rent|mortgage|budget\w*|savings|broke",
 'scuola': r"school|exams?|tests?|college|university|grades?|class(es|mates?)?|stud(y|ying|ies|ents?)|homework|teachers?|professor|academic\w*|thesis|semester",
 'coppia': r"husband|wife|boyfriend|girlfriend|partner|spouse|marriage|married|dating|relationship with (him|her)|romantic\w*|breakup|broke up|break up|divorc\w*|affair|cheat\w*|fianc\w+|my ex|jealous\w*|infidelity|intimacy",
 'esame': r"exams?|tests?|grades?|midterms?|finals",
 'rottura': r"break-?up|broke up|break up|divorc\w*|separation|my ex|your ex|left (me|you) for|end of (the|your|my) (relationship|marriage)",
 'madre': r"mom|mum|mother|mommy|mama",
 'padre': r"dad|father|daddy|papa|stepdad|stepfather",
 'genitori': r"parents?|folks",
 'fratelli': r"brothers?|sisters?|siblings?|twin",
 'nonni': r"grand(ma|pa|mother|father|parents?|dad|mom)s?|nana",
 'famiglia': r"family|families|aunt|uncle|cousins?|in-laws?|relatives?|household",
 'figli': r"as a parent|good (parent|mother|father|mom|dad)|children|kids?|my (son|daughter|child|children|kids?|baby|toddler)|your (son|daughter|child|children|kids?|baby)|parenting|motherhood|fatherhood|pregnan\w*|postpartum|newborn",
 'amici': r"friends?|friendships?|make friends|bestie",
 'solitudine': r"reject\w*|lonel\w*|isolat\w*|alone|left out|excluded|social (life|situations?|gatherings?|anxiety|events?|interactions?|skills|settings?)|part(y|ies)|judg(e|ed|ing|ment)",
 'capo': r"boss|managers?|supervisor|coworkers?|colleagues?",
 'lutto': r"died|death|passed away|grie(f|ving|ve)|mourn\w*|funeral|lost my|loss of|(your|my) loss|loved one|deceased|bereave\w*",
 'ansia': r"anxi\w*|panic\w*|worr(y|ied|ying|ies)|nervous\w*|fears?|afraid|scared|terrified|overthink\w*|phobia\w*|stress\w*|overwhelm\w*",
 'umore': r"sad(ness)?|depress\w*|hopeless\w*|empty|emptiness|cry(ing)?|unmotivated|motivation|down lately|numb|miserable|meaningless|joy|unhapp\w*",
 'rabbia': r"ang(ry|er)|furious|rage|frustrat\w*|resent\w*|irritat\w*|temper|argu(e|ing|ments?)|fight(s|ing)?|yell\w*",
 'sonno': r"sleep\w*|insomnia|nightmares?|bedtime|awake|tired|exhaust\w*|fatigue\w*|burn(ed|t)?[ -]?out|burnout",
 'autostima': r"guilt\w*|asham\w*|shame\w*|mistakes?|fail(s|ed|ing)?|critici\w*|inadequa\w*|self[- ](esteem|worth|doubt|confidence|image|critic\w*|conscious)|confiden(ce|t)|worthless\w*|failure|not good enough|good enough|insecur\w*|inadequa\w*|imposter|unattractive|ugly|stupid|incompeten\w*",
 'corpo': r"weight|body (image)?|eating|overeat\w*|binge\w*|diet\w*|appearance|fat|food|exercis\w*",
 'salute': r"cancer|illness\w*|sick|hospital\w*|pain|doctors?|caregiv\w*|caring for|hospice|chronic\w*|disease|surgery|health (issues?|problems?|condition)|treatment",
 'dipendenze': r"alcohol\w*|drink(ing)?|drunk|drugs?|addict\w*|smok\w*|sober|sobriety|gambl\w*|porn\w*",
 'identita': r"gay|lesbian|bisexual\w*|transgender|gender|sexual\w*|sex|orientation|coming out|lgbt\w*",
 'trauma': r"abus\w*|trauma\w*|assault\w*|rape[ds]?|raped|molest\w*|flashbacks?|violen\w*|bull(y|ied|ying)",
}
RT = {k: re.compile(r"\b(" + v + r")\b", re.I) for k, v in TEMI.items()}
NOMI = list(TEMI)
FORTI = ['lutto', 'umore', 'solitudine', 'autostima', 'trauma', 'ansia']   # temi che di solito sono già una difficoltà: basta la soglia più bassa
IMPLICA = {k: ['famiglia'] for k in ('madre', 'padre', 'genitori', 'fratelli', 'nonni', 'figli')}; IMPLICA['capo'] = ['lavoro']; IMPLICA['esame'] = ['scuola']; IMPLICA['rottura'] = ['coppia']; IMPLICA['madre'] = IMPLICA['padre'] = ['famiglia', 'genitori']
def temi(t): return [k for k in NOMI if RT[k].search(t)]
assert len(NOMI) <= 30
PAR = re.compile(r"[a-z']+")
# ---- idoneità alla banca (sull'inglese; vale per la traduzione) ----
FUORI = re.compile(r"\b(take care|goodbye|bye|meet again|see you|look(ing)? forward to|until then|have a (great|good|nice)|you're (very )?welcome|the experiment|as we discussed|we('ve| have) (discussed|talked|identified|covered)|"
    r"last time|(your|the|this) (counsel|therap)\w*|counsel(l?ing|l?ors?)|coming (in|here)|brings you here|under 18|my (name|own|friend|wife|husband|family|mom|life|experience)|I('m| am) (glad you're here|going to (guess|assume)|a |an |from )|I was|when I|"
    r"I've (seen|known|been)|I have (seen|known|been)|he|she|him|her|his|hers|he's|she's|himself|herself|God|Lord|pray\w*|Jesus|bless\w*|state|insurance|county|call|hotline|website|online|click|below|above|following|first,|second,|step \d|"
    r"write down for (me|next)|bring it|we'll (review|go over)|report back|check in|let me know how it goes|how it goes|exercise|worksheet)\b", re.I)
def idonea(t, f, soglia=0.02):
    n = len(t.split())
    if not 4 <= n <= 45 or len(t) > 260 or FUORI.search(t): return False
    tolte = set(w for k in RT for m in RT[k].finditer(t) for w in parole(m.group(0)))    # le parole di tema le regola il tema dell'utente
    return all(f.get(w, 0) >= soglia or w in tolte for w in parole(t))
APPESO = re.compile(r"^(Also|This|These|Those|That|They|It (is|was|can|may|will|would|might)|It's|Is it|However|Additionally|Furthermore|Moreover|But|And|Or|So|Another|Once|Then|Second|Third|Finally|Lastly|Such|If so|By (doing|acknowledging)|Again|Perhaps|Being|As for|For example|For instance|Some|Most|Many|Night|First|Firstly|Is it|Yes|No|Well|Now|Here|There|Maybe|Even|Instead|Of course|Regardless|Unfortunately|If (so|not|yes))\b|\b(it,|this approach|these (strategies|steps|activities|tips|skills)|the (above|other))\b")
RINVIO = re.compile(r"\bif (so|yes|not),|\bit,|\b(already|you (said|mentioned|described|stated|wrote)|as I said|mentioned|above|below|the following|listed|your (question|post|message|letter)|another (thing|way|step|option|strategy))\b", re.I)
def brano_ok(t, f):
    """brani di risposte lunghe (counsel-chat, MentalChat): fuori dal loro contesto devono reggersi da soli"""
    return not APPESO.search(t) and not RINVIO.search(t) and idonea(t, f, 0.035)
# saluti e formule da posta del consulente: fuori luogo in una chat (si applica solo in esporta_psi.py)
CONGEDO = re.compile(r"\b(all the best|my best to you|best (wishes|of luck)|(i )?wish you (well|the best|all|luck|peace|much)|good luck|take care|warm(ly|est)? (regards)?|sincerely|regards|hope this helps|thanks? (you )?(for|so much for) (reaching|your question|writing|asking|sharing your question)|great question|good question|be well|next (session|appointment|week|time we meet)|(our|this|today's|last) (session|appointment)|see you)\b", re.I)
# particolari concreti che le sedute sintetiche danno per noti («la tua guida», «l'incidente»): in Joi nessuno li ha detti
CONCRETO = re.compile(r"\b(promotion|heart goes out|another \w+|(these|those) mistakes|schedules?|automatic|data|testing|test (this|that|these|those|it|out)|gather\w*|predictions?|record\w*|journal\w*|track\w*|monitor\w*|label\w*|brainstorm\w*|comparisons?|came to|looked|missed|gone|plans?|planned|commendable|fantastic|promising|rare|decided|hoped|disappointing|uncertainty|catastrophic|meantime|feedback|fired|laid off|deadlines?|positive outcome|(big|major|recent|these|this|the) (change|changes|transition|news|opportunity|competition|outcome|results?|decision|event|criticism|critique|argument|conversation|rejection|uncertainty|behaviou?r|mistake|failure|setback|move)|expecting|(high|great|big) hopes|get what you wanted|didn't get|you('d| had) hoped|your (progress|achievements?|accomplishments?|success\w*)|cook\w*|meals?|recipes?|kitchen|bak(e|ing)|writ(ing|er)|music\w*|sing\w*|instrument|guitar|piano|driv(e|ing|er)|cars?|accidents?|incidents?|games?|play(ing|ed|er)?|runn(ing|er)|races?|runs|marathon|trips?|travel\w*|flying|flight|pets?|dogs?|cats?|books?|read(ing)?|teach(ing|er|ers)|students?|training|team\w*|coach\w*|media|posts?|arts?|artist\w*|paint\w*|draw(ing|ings)?|patients?|projects?|perform\w*|audience|presentations?|speech\w*|hobb(y|ies)|garden\w*|photo\w*|danc\w*|sports?|gym|workouts?|hair|clothes|outfits?|shopping|wedding|ceremony|church|language|english|computer|technology|video\w*|movies?|shows?|camping|hik(e|ing)|swim\w*|walks?|lost your way|getting lost|items?|house|apartment|move|moving to|neighbou?rs?|clients?|customers?|sales|business|compan(y|ies)|restaurant|vacation|holiday\w*|birthday|compliments?|mentioned|you said|as you said|you described|brought you (here|in)|here today|like we discussed|we('ve| have)? (discussed|talked)|discussed|earlier|last time|homework|experiments?|(two|three|four|five|six|seven|ten|\d+) (years?|months?|weeks?|days)|(your|the) (shifts?|role))\\b".replace('\\\\','\\'), re.I)
def concreto(t): return bool(CONCRETO.search(t))
def congedo(t): return bool(CONGEDO.search(t)) or len(t.split()) < 4
def temi_risposta(t):
    return temi(re.sub(r"\b(not|n't|less|feel(ing)?) alone\b|\bcaring for yourself\b|\bcommon fears?\b", ' ', t, flags=re.I))
def parole(t): return PAR.findall(t.lower().replace('’', "'"))
def frequenze(conv):
    """frazione delle conversazioni CACTUS in cui compare ogni parola"""
    df = collections.Counter(); n = 0
    per = collections.defaultdict(set)
    for c in conv:
        if c['fonte'] == 'cactus': per[c['id'].rsplit('-', 1)[0]].update(w for _, t in c['turni'] for w in parole(t))
    for s in per.values(): df.update(s)
    return {w: k / len(per) for w, k in df.items()}
