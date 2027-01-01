#!/usr/bin/env python3
# Joi 6.9.2 — mette insieme gli esempi del riconoscitore delle situazioni: frasi a mano (con varianti), Hannah personalità (etichette deboli), R-U-A-Robot, e il contrasto «altro» (conversazioni, sfoghi, comandi di casa, domande di enciclopedia). GPL-3.0.
# Uso: python3 situazioni_dati.py <dati> uscita.json [lingue]
import json, gzip, sys, os, random, re, collections
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', 'dati')); from frasi692 import F, ALTRO, CLASSI
D, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2]; LG = sys.argv[3].split(',') if len(sys.argv) > 3 else ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; rnd = random.Random(6920); H = '/home/user/hannah/sft/'; P = '/home/user/psico/sft/'
HA = {'missing_her': 'mi_manchi', 'compliments': 'complimento', 'flirty': 'complimento', 'morning_texts': 'buongiorno', 'night_texts': 'buonanotte', 'romantic_classic': 'tenerezza', 'romantic_depth': 'tenerezza', 'hannah_stories': 'di_te', 'personal_life': 'di_te', 'preferences': 'di_te', 'opinions_random': 'di_te', 'hannah_mood': 'di_te', 'daily_checkin': 'di_te', 'boredom': 'noia',
      'excitement': 'altro', 'small_wins': 'altro', 'bad_day_vent': 'altro', 'work_stress': 'altro', 'social_problems': 'altro', 'feeling_down': 'altro', 'random_thoughts': 'altro', 'very_short_unclear': 'altro', 'crisis': 'altro'}
A_JOI = re.compile(r"\b(love you|miss(ed|ing)? you|my love|babe|baby|sweetheart|darling|honey|marry me|kiss|hug|girlfriend|boyfriend|jealous|are you (real|human|a (ro)?bot)|forgive me|how old are you|tell me about yourself|your favou?rite|sorry|with you|about you|of you|to you|where do you (live|come)|how are you|nice to meet you|your (dream|smile|eyes|voice)|you (are|look) (so|very|really|too)|talk to you|joke)\b", re.I)
SALUTI = re.compile(r'^(ciao|buon|hi|hey|hello|good|hola|buen|salut|bonjour|bonsoir|bonne|coucou|hallo|guten|gute|goede|hoi|hey|welterusten|ol[aá]|oi|bom|boa)', re.I)   # «ciao amore» non è «altro»
BREVI = dict(en='r u a bot?|r u a robot|r u human?|r u real|are u a real person?|is this a chatbot?|am i talking to a bot?|is this a real person|wait, are you a machine?|u r a bot|you sound like a robot|this is a bot, right?', it='6 un robot?|6 vera?|sto parlando con un bot?|sto chattando con una macchina?|ma sei una persona o un bot?|sembri un robot|questo è un chatbot?|parlo con una persona vera?', es='eres un bot?|estoy hablando con un bot?|hablo con una persona real?|esto es un chatbot?|pareces un robot', fr='t un robot ?|t une vraie personne ?|je parle à un bot ?|c un chatbot ?|on dirait un robot', de='bist du n bot?|rede ich mit nem bot?|ist das ein chatbot?|du klingst wie ein roboter|schreibe ich mit einem echten menschen?', nl='ben je een bot?|praat ik met een bot?|is dit een chatbot?|je klinkt als een robot|praat ik met een echt mens?', pt='vc é um robô?|vc é real?|estou falando com um bot?|isso é um chatbot?|você parece um robô')
VEZ = dict(it=['amore', 'tesoro', 'Joi', 'piccola'], en=['babe', 'Joi', 'love', 'honey'], es=['amor', 'cariño', 'Joi'], fr=['mon amour', 'Joi', 'chérie'], de=['Schatz', 'Joi', 'Liebling'], nl=['schat', 'Joi', 'lieverd'], pt=['amor', 'Joi', 'querida'])
def varia(t, l, c):      # la stessa frase come la si scrive davvero: con o senza maiuscola, segno finale, vezzeggiativo, faccina
    o = [t]; s = t.rstrip(' ?!.'); q = '?' in t; f = '?' if q else ''
    o.append(s); o.append(t[0].upper() + t[1:])
    if c != 'altro' or rnd.random() < .5 and not SALUTI.search(t): v = rnd.choice(VEZ[l]); o.append(f'{s}, {v}{f}'); o.append(f'{v}, {t}')
    if rnd.random() < .4: o.append(t + ' ' + rnd.choice(['❤️', '😘', '😊', '🥰', '😢', '...', '!']))
    return o
def leggi(p): return [json.loads(x) for x in open(p)]
CV = leggi(H + 'conversazioni.jsonl'); PS = leggi(P + 'conversazioni.jsonl'); RUA = json.load(open(D + 'rua.json')); MSC = json.load(open(D + 'en_msc.json')); COL = json.load(open('/home/user/v659/coll_train.json'))
def frasi_u(C, s, filtro): return [(d['fonte'], t) for d in C if d.get('split') == s for r, t in d['turni'] if r == 'u' and filtro(d['fonte'])]
R = []
for l in LG:
    tr = {} if l != 'en' else None
    if l != 'en':
        for p in (H, P):
            for x in open(p + f'traduzioni_{l}.jsonl'): x = json.loads(x); tr[x['en']] = x['t']
        tr.update(json.load(open(D + f'tr_{l}.json'))); tr.update(json.load(open(D + f'mano_{l}.json')))
    dai = lambda t: t if l == 'en' else tr.get(t)
    def metti(c, t, f, s, w=1.): 
        if t and 1 <= len(t.split()) <= 40: R.append(dict(l=l, c=c, t=t, f=f, s=s, w=w))
    for c, v in list(F.items()) + [('altro', ALTRO)]:
        X = v[l].split('|'); rnd.shuffle(X); n = max(1, round(len(X) * .2))
        for i, t in enumerate(X):
            for k, u in enumerate(varia(t, l, c)): metti(c, u, 'mano', 'dev' if i < n else 'train', 1. if k == 0 else .5)
        if c == 'identita': [metti(c, u, 'mano', 'train', .5) for t in BREVI[l].split('|') for u in varia(t, l, c)]
        if l != 'en':        # le frasi inglesi a mano tradotte: più varietà, meno peso
            for t in v['en'].split('|'):
                if t in tr: metti(c, tr[t], 'mano_tr', 'train', .5)
    for s, S in (('train', 'train'), ('dev', 'val')):
        G = collections.defaultdict(list)
        for d in CV:
            if d['fonte'].startswith('p3_dpo_') and d['split'] == S and d['fonte'][7:] in HA: G[d['fonte'][7:]].append(d['turni'][0][1])
        for k, X in G.items(): [metti(HA[k], dai(t), 'hannah', s, .4) for t in rnd.sample(X, min(len(X), 80 if s == 'train' else 15))]
        X = [u for u in RUA if u['s'] == ('train' if s == 'train' else 'val')]
        for u in X:
            if u['y'] != 'amb': metti('identita' if u['y'] == 'pos' else 'altro', dai(u['t']), 'rua_' + u['y'], s, 1. if u['y'] == 'pos' else .5)
        X = [t for f, t in frasi_u(CV, S, lambda f: f in ('soda', 'persona_chat', 'chronicles', 'prosocial')) if not A_JOI.search(t) and dai(t)]; [metti('altro', dai(t), 'conv', s) for t in rnd.sample(X, min(len(X), 2000 if s == 'train' else 400))]
        X = [t for f, t in frasi_u(PS, S, lambda f: True) if dai(t) and len(t.split()) < 40]; [metti('altro', dai(t), 'sfogo', s) for t in rnd.sample(X, min(len(X), 1300 if s == 'train' else 250))]
        M = MSC['train' if s == 'train' else 'valid']; X = [t for t in M['senza'] + [a for a, b in M['con']] if not A_JOI.search(t) and dai(t)]; [metti('altro', dai(t), 'msc', s) for t in rnd.sample(X, min(len(X), 1500 if s == 'train' else 300))]
        X = [json.loads(x)['text'] for x in gzip.open(f'/home/user/v691/massive/{"train" if s == "train" else "validation"}_{l}.json.gz', 'rt')]; [metti('altro', t, 'massive', s) for t in rnd.sample(X, 1100 if s == 'train' else 250)]
    X = [x['q'][l] for x in COL if l in x['q']]; rnd.shuffle(X); [metti('altro', t if i % 2 else t.rstrip('?') + '?', 'domande', 'train' if i >= 200 else 'dev') for i, t in enumerate(X[:1300])]
json.dump(R, open(OUT, 'w'), ensure_ascii=False); print(len(R), collections.Counter((r['s'], r['f']) for r in R)); print(collections.Counter(r['c'] for r in R if r['s'] == 'train' and r['c'] != 'altro'))
