# Dati della 6.5.7: testo della banca (frasi scelte dagli articoli) e coppie domanda -> articolo per l'addestramento SFT.
import os, sys, re, json, gzip, hashlib, random
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI); sys.path.insert(0, os.path.join(QUI, '..', '..', 'sft', 'strumenti'))
from caratteristiche import gettoni, caratteristiche, fnv, D, normalizza
import domande as Q
V = os.environ.get('JOI_VITAE', '/home/user/vitae'); LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
MAX_TESTO = 1500
chiave = lambda t: ' '.join(gettoni(t))
def tavola(L): return json.load(gzip.open(os.path.join(V, f'concetti_{L}.json.gz'), 'rt'))
# parole vuote: non portano concetti (le più frequenti della lingua, dal vocabolario della banca)
# frequenti ma con un argomento loro («perché bolle l'acqua?», «che cos'è il tempo?»): restano parole piene
PIENE = set("acqua tempo numero stato sistema diritto water time number states species system agua tiempo estado derecho enfermedad sistema temps nombre droit france systeme zeit menschen deutschland tijd nederland mensen direito doenca mundo".split())
def vuote(L, n=120):
    import pickle; c = pickle.load(open(os.path.join(V, f'vocabolario_{L}.pkl'), 'rb')); return {w for w, _ in c.most_common(n) if w not in PIENE}
# interrogativi, pronomi e verbi generici della lingua parlata
PARLATO = {k: set(v.split()) for k, v in {
 'it': "perche come chi dove quando cosa che quanto quanta quanti quante fa fai fanno fare vuol dire va vanno andare viene vengono mette mettere prende prendere noi voi tu io lui lei ci vi ti gente persona persone roba cose tanto troppo molto bene male c'e sto stai stiamo",
 'en': "why how what who whom whose where when which does did done doing get gets getting got go goes going make makes making mean means come comes keep keeps put take takes taking happens happening way ways people person thing things stuff really much many we you i he she us our your my them good bad would could should can't don't doesn't there's",
 'es': "por porque que quien donde cuando cuanto cuanta cuantos cuantas hace hacen hacer hago quiere decir va van ir viene vienen pone poner coge coger nosotros vosotros tu yo nos os me gente persona cosas cosa mucho bien mal hay pasa pasan",
 'fr': "pourquoi comment qui ou quand combien que quoi fait font faire veut dire va vont aller vient viennent met mettre prend prendre nous vous tu je moi on gens personne personnes chose choses truc beaucoup trop bien mal c'est y a-t-il a-t-on est-ce t-il t-on raison cause",
 'de': "warum wieso weshalb wie wo wann wer wen wem macht machen machst tut tun heißt heisst geht gehen kommt kommen bekommt bekommen kriegt nimmt nehmen wir ihr du ich mir mich uns leute person sache sachen ding dinge viel gut schlecht passiert groß gross",
 'nl': "waarom hoe wie waar wanneer wat hoeveel doet doen maakt maken heet gaat gaan komen krijgt krijgen krijg neemt nemen wij we jullie jij ik mij ons iemand persoon ding dingen spul goed slecht gebeurt groot",
 'pt': "por porque porque como quem onde quando quanto quanta quantos quantas faz fazem fazer quer dizer vai vao ir vem vindo poe por apanha apanhar pega pegar nos voces tu eu gente pessoa coisas coisa muito bem mal ha acontece tamanho"}.items()}
def vuote_domanda(L):
    """parole con cui si chiede («spiegami in parole semplici»): non sono l'argomento, quindi niente concetti quando stanno da sole"""
    q = list(Q.DEF[L]) + [x for t in Q.SEZ.values() for x in t[L][1]]; return vuote(L) | PARLATO[L] | {w for x in q for w in gettoni(re.sub(r'\{\w\}', ' ', x))}
def concetti(testo, T, vuo, massimo=40):
    """gettoni -> [(da, a, voce)] : espressioni più lunghe per prime, fino a 4 parole; le parole vuote da sole non contano"""
    g = gettoni(testo)[:massimo]; out = []; i = 0
    while i < len(g):
        preso = 0
        for n in (4, 3, 2, 1):
            if i + n > len(g): continue
            k = ' '.join(g[i:i + n])
            if n == 1 and (k in vuo or len(k) < 3): break
            v = T.get(k)
            if v is None and n == 1 and "'" in k: v = T.get(k.split("'", 1)[1])       # l'entropia, d'atomo
            if v: out.append((i, i + n, v)); preso = n; break
        i += preso or 1
    return out
def car_concetti(testo, T, vuo):
    f = []
    for _, _, v in concetti(testo, T, vuo):
        per, amb = v[0], v[1]
        for j, p in enumerate(per):
            h = fnv('k|' + p) % D; f.append(h)
            if j == 0: f.append(h)                       # il primo perno conta doppio
        if amb: f.append(fnv('d|' + amb) % D)
    return f
def scegli(a, L):
    """articolo -> [[tipo sezione, frase], …]: apertura, poi le prime frasi delle sezioni che rispondono a una domanda, poi il resto"""
    S = a['s']; presi = []; tot = 0
    def metti(o, tipo, f):
        nonlocal tot
        if tot + len(f) > MAX_TESTO or any(f == y[2] for y in presi): return
        presi.append((o, tipo, f)); tot += len(f)
    for i, f in enumerate(S[0][1][:4]): metti((0, i), '', f)
    tip = [(j, Q.tipo_sezione(L, h) or '', h, ff) for j, (h, ff) in enumerate(S[1:], 1)]; visti = set()
    for j, t, h, ff in tip:
        if t and t not in visti:
            visti.add(t)
            for i, f in enumerate(ff[:2]): metti((j, i), t, f)
    for i, f in enumerate(S[0][1][4:7], 4): metti((0, i), '', f)
    for j, t, h, ff in tip:
        for i, f in enumerate(ff[:2]): metti((j, i), t, f)
    presi.sort(key=lambda x: x[0]); return [[t, f] for _, t, f in presi]
def banca(L):
    out = []
    for l in gzip.open(os.path.join(V, f'articoli_{L}.jsonl.gz'), 'rt'):
        a = json.loads(l); out.append({'t': a['t'], 'd': a['d'], 'i': a['i'], 'f': scegli(a, L), 'sez': [h for h, _ in a['s'][1:]]})
    return out
def parte(T, titolo):
    """divisione per concetto: lo stesso concetto sta nella stessa parte in tutte le lingue quando ConceptNet dà lo stesso perno inglese"""
    k = chiave(Q.PAR.sub('', titolo)); v = T.get(k); c = v[0][0] if v else k
    h = int(hashlib.sha1(c.encode()).hexdigest(), 16) % 100
    return 'test' if h < 8 else 'val' if h < 16 else 'train'
def sinonimi(T, titolo):
    k = chiave(Q.PAR.sub('', titolo)); v = T.get(k)
    if not v: return []
    # solo sinonimi davvero diversi: nessuna parola in comune (nemmeno la radice) col titolo
    rad = {w[:5] for w in k.split()}
    return [s for s in v[2] if not any(w[:5] in rad for w in s.split()) and len(s) > 2]
def domande_articolo(a, L, T, g, n=3):
    """[(domanda, tipo)] — definizioni, sezioni, sinonimi; a volte minuscole e senza punto, come si scrive in chat"""
    form = Q.forme(L, a['t'], a['f'][0][1]); out = []; ts = {}
    for h in a['sez']:
        t = Q.tipo_sezione(L, h)
        if t: ts.setdefault(t, h)
    for _ in range(n):
        u = g.random()
        if ts and u < 0.45: t = g.choice(list(ts)); q = Q.chiedi(g.choice(Q.domande_sezione(L, t, ts[t]) or Q.DEF[L]), *form)
        else: t = 'def'; q = Q.chiedi(g.choice(Q.DEF[L]), *form)
        out.append((q, t))
    return out
def rovina(q, g):
    if g.random() < 0.4: q = q.rstrip(' ?').lstrip('¿')
    if g.random() < 0.3: q = q.lower()
    if g.random() < 0.15: q = normalizza(q)
    return q
def frase_corpo(a, g):
    """una frase lontana dall'apertura, senza le parole del titolo: chi chiede spesso non sa il nome della cosa"""
    ff = [f for _, f in a['f'][3:] if len(f) > 60]
    if not ff: return None
    rad = {w[:5] for w in gettoni(a['t']) if len(w) > 3}; w = [x for x in gettoni(g.choice(ff)) if x[:5] not in rad]
    n = g.randint(6, 22); i = g.randint(0, max(0, len(w) - n)); return ' '.join(w[i:i + n]) if len(w) >= 6 else None
def testo_articolo(a): return a['t'], ' '.join(f for _, f in a['f'][:3])
