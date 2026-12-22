# Fase 6.5.6 — estrazione delle coppie dall'ambito psicologico (CACTUS, MentalChat16K, counsel-chat). Vedi ../PROTOCOLLO.md
# Uscita: $JOI_PSICO/sft/conversazioni.jsonl (da tradurre) e conversazioni_extra_en.jsonl (solo inglese, solo addestramento)
#   {id, fonte, split, turni: [[u|a, testo], ...]}
# Uso: python3 -I estrai.py
import csv, json, re, os, sys, random, hashlib, collections
csv.field_size_limit(10 ** 8)
B = os.environ.get('JOI_PSICO', '/home/user/psico'); OUT = os.path.join(B, 'sft')
N_CACTUS, N_EXTRA, N_MC = 1900, 7000, 3000          # sedute tradotte, sedute solo inglesi, domande di MentalChat tradotte
rnd = random.Random(656); scarti = collections.Counter()

def split_di(chiave):
    h = int(hashlib.sha1(chiave.encode()).hexdigest(), 16) % 100
    return 'test' if h < 8 else 'val' if h < 16 else 'train'

def pulisci(t):
    t = t.replace('\u00a0', ' ').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    t = re.sub(r'<[^>]+>|https?://\S+|www\.\S+|\S+@\S+', ' ', t); t = re.sub(r'\*+|#+|_{2,}', ' ', t)
    t = re.sub(r'([a-z][.!?])([A-Z])', r'\1 \2', t)   # counsel-chat: «therapy.Many people»
    return re.sub(r'\s+', ' ', t).strip()

# ---- Joi non è una terapeuta: battute che parlano da terapeuta, di sedute, di farmaci o diagnosi ----
TERAPEUTA = re.compile(r"\b(sessions?|appointment|homework|see you (next|then|soon)|next (time|week|meeting)|welcome to|(thank you|thanks) for (coming|joining|being here)|"
    r"as (a|your) (therapist|counsell?or|coach|psychologist|clinician)|I('m| am) (a|an|your) (\w+ )?(therapist|counsell?or|coach|psychologist|clinician|social worker)|"
    r"my (practice|office|clients?|patients?|website|profile|colleagues?|training)|(I|we) work with (clients|people|couples|individuals)|our (work|time) together|"
    r"(LMFT|LCSW|LPC|LMHC|Ph\.?D|Psy\.?D|MFT)\b|call me|contact me|feel free to (contact|call|reach|email)|patient,|counselee|, Patient)", re.I)
CLINICA = re.compile(r"\b(medications?|medicines?|drugs?|antidepressants?|SSRIs?|prescri\w+|dos(e|age)|\d+ ?mg|diagnos\w+|disorders?|bipolar|schizo\w+|borderline|psychosis|psychotic|psychiatr\w+|DSM|ADHD|PTSD|OCD|symptoms?)\b", re.I)
CRISI = re.compile(r"\b(suicid\w*|kill(ing)? (myself|himself|herself|yourself|themselves)|end(ing)? (my|it all|his|her|your) ?(life)?|self[- ]?harm\w*|cut(ting)? (myself|yourself|herself|himself)|"
    r"hurt(ing)? (myself|yourself)|want(ed)? to die|better off dead|hotline|lifeline|988|1-?800\S*|911|emergency room|not worth living|don't want to live)\b", re.I)

def frasi(t):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z"\'0-9])', t) if s.strip()]
def np_(t): return len(t.split())
def taglia(t, n=60):
    out = []; k = 0
    for s in frasi(t):
        if out and k + np_(s) > n: break
        out.append(s); k += np_(s)
    return ' '.join(' '.join(out).split()[:n + 15])

SPORCO = re.compile(r"~|\[|\]|\bDr\b\.?|\b[A-Z]{4,}\b|\b(EMDR|CBT|DBT|Best (wishes|regards)|Sincerely|Blessings|in my experience|I have (seen|worked|helped)|book|article|video|blog|podcast)\b"
    r"|(?:^|[.!?] )[A-Z][\w'-]*(?: [\w'-]+){0,5}: ")
def sporca(t): return bool(SPORCO.search(t)) or t.count('(') != t.count(')') or t.count('"') % 2 == 1

def pezzi(risposta, quanti):
    """dalla risposta lunga: apertura (1-2 frasi) + altri brani di 1-2 frasi, ciascuno al più 40 parole."""
    risposta = re.sub(r'^(Hi|Hello|Hey|Dear)\b[^,.!]{0,25}[,.!]+\s*', '', risposta)      # «Hi Kansas,»: il sito firma le domande con la città
    fr = [re.sub(r'^(\d+[.)]|[-•])\s*', '', s) for s in frasi(re.sub(r'(?:^|\s)\d+[.)]\s+', ' ', risposta))]
    br = []; i = 0
    while i < len(fr):
        a = fr[i]
        if not 4 <= np_(a) <= 40: i += 1; continue
        if i + 1 < len(fr) and np_(a) + np_(fr[i + 1]) <= 40 and np_(fr[i + 1]) >= 3: a += ' ' + fr[i + 1]; i += 1
        i += 1
        if TERAPEUTA.search(a) or CLINICA.search(a) or CRISI.search(a): scarti['brano_filtrato'] += 1; continue
        if a.endswith(':') or sporca(a): scarti['brano_sporco'] += 1; continue
        br.append(a)
    if not br: return []
    return [br[0]] + rnd.sample(br[1:], min(quanti, len(br) - 1))

def cactus():
    r = json.load(open(os.path.join(B, 'cactus', 'cactus.json')))
    per = collections.defaultdict(list)
    for i, x in enumerate(r): per[x['thought']].append(i)
    pens = sorted(per); rnd.shuffle(pens)
    ordine = [(p, per[p]) for p in pens]
    def una(i):
        x = r[i]; p = x['thought']
        m = re.search(r'Name:\s*([A-Z][\w\'-]+)', x['intake_form']); nome = m.group(1) if m else None
        gr = lambda t: re.findall(r"[a-z']+", t.lower().replace('’', "'"))
        pw = gr(p); p5 = {tuple(pw[k:k + 5]) for k in range(len(pw) - 4)}
        pp = re.split(r'(?:^|\n)\s*(Counselor|Client|Therapist)\s*:\s*', x['dialogue'])
        tur = []
        for a, b in zip(pp[1::2], pp[2::2]):
            t = pulisci(b)
            if nome: t = re.sub(r',?\s*\b' + re.escape(nome) + r"\b(?!')", '', t); t = re.sub(r'\s+([,.!?])', r'\1', t)
            if not t: continue
            t = t[0].upper() + t[1:]
            ruolo = 'u' if a == 'Client' else 'a'
            if tur and tur[-1][0] == ruolo: tur[-1][1] += ' ' + t; continue
            tur.append([ruolo, t])
        # spezza la seduta dove manca o si scarta una battuta: ogni pezzo resta una conversazione valida
        out = []; cor = []
        def chiudi():
            nonlocal cor
            if any(cor[k][0] == 'a' and k and cor[k - 1][0] == 'u' for k in range(len(cor))): out.append(cor)
            cor = []
        for ruolo, t in tur:
            w = gr(t)
            if ruolo == 'u' and any(tuple(w[k:k + 5]) in p5 for k in range(len(w) - 4)): scarti['cactus_copia_del_pensiero'] += 1; chiudi(); continue
            if CRISI.search(t): scarti['cactus_crisi'] += 1; chiudi(); continue
            if np_(t) > 75: scarti['cactus_lunga'] += 1; chiudi(); continue
            if ruolo == 'a' and (TERAPEUTA.search(t) or CLINICA.search(t)): scarti['cactus_terapeuta'] += 1; chiudi(); continue
            if ruolo == 'a' and not cor and tur[0][1] == t: continue      # saluto d'apertura
            cor.append([ruolo, t])
        chiudi()
        return [{'id': f'cactus-{i}-{k}', 'fonte': 'cactus', 'split': split_di('cactus|' + p), 'turni': c} for k, c in enumerate(out)]
    tradotte, extra = [], []
    for p, ii in ordine[:N_CACTUS]: tradotte += una(rnd.choice(ii))
    usati = {c['id'].rsplit('-', 1)[0] for c in tradotte}
    resto = [i for i in range(len(r)) if f'cactus-{i}' not in usati and split_di('cactus|' + r[i]['thought']) == 'train']
    for i in rnd.sample(resto, N_EXTRA): extra += una(i)
    return tradotte, extra

def counsel():
    out = []
    per = collections.defaultdict(list)
    for x in csv.DictReader(open(os.path.join(B, 'counselchat', 'cc.csv'), encoding='utf-8-sig')): per[x['questionID']].append(x)
    for q, rr in per.items():
        tit, tes = pulisci(rr[0]['questionTitle']), pulisci(rr[0]['questionText'])
        if CRISI.search(tit + ' ' + tes): scarti['counsel_crisi'] += 1; continue
        dom = [taglia(tit)] + ([taglia(tes)] if np_(tes) >= 5 else [])
        n = 0
        for x in rr:
            for j, b in enumerate(pezzi(pulisci(x['answerText']), 4)):
                out.append({'id': f'counsel-{q}-{n}', 'fonte': 'counsel', 'split': split_di('counsel|' + q), 'argomento': rr[0]['topic'],
                            'turni': [['u', dom[n % len(dom)]], ['a', b]]}); n += 1
    return out

def mental():
    tr, ex = [], []
    for f, nome in (('synth', 'mentalchat'), ('interview', 'mentalchat_colloqui')):
        r = [x for x in csv.DictReader(open(os.path.join(B, 'mentalchat', f + '.csv'), encoding='utf-8-sig'))]
        rnd.shuffle(r); k = 0
        for x in r:
            u = pulisci(x['input'])
            u = re.sub(r"^(Hello|Hi|Hey|Good \w+|Dear)?,? ?(Doctor|Dr\.?|Therapist|Counsell?or)[,.!]? ", '', u, flags=re.I)
            if np_(u) < 5 or np_(u) > 250: scarti['mental_domanda'] += 1; continue
            if CRISI.search(u): scarti['mental_crisi'] += 1; continue
            u = taglia(u); u = u[0].upper() + u[1:]; h = hashlib.sha1(u.encode()).hexdigest()[:10]; s = split_di('mental|' + u)
            br = pezzi(pulisci(x['output']), 2)
            if not br: continue
            dest = tr if k < N_MC // 2 else (ex if s == 'train' else None)
            if dest is None: continue
            k += 1
            for j, b in enumerate(br): dest.append({'id': f'mental-{h}-{j}', 'fonte': nome, 'split': s, 'turni': [['u', u], ['a', b]]})
    return tr, ex

def main():
    os.makedirs(OUT, exist_ok=True)
    c, ce = cactus(); k = counsel(); m, me = mental()
    base, extra = c + k + m, ce + me
    # nessuna frase del test o della validazione nell'addestramento (doppioni esatti fra fonti)
    fuori = {t for x in base if x['split'] != 'train' for ru, t in x['turni'] if np_(t) >= 6}
    prima = len(extra); extra = [x for x in extra if not any(t in fuori for _, t in x['turni'])]; scarti['extra_doppioni_del_test'] = prima - len(extra)
    for nome, l in (('conversazioni.jsonl', base), ('conversazioni_extra_en.jsonl', extra)):
        with open(os.path.join(OUT, nome), 'w') as f:
            for x in l: f.write(json.dumps(x, ensure_ascii=False) + '\n')
    cop = lambda l: dict(collections.Counter((x['fonte'] + '/' + x['split']) for x in l for a, b in zip(x['turni'], x['turni'][1:]) if a[0] == 'u' and b[0] == 'a'))
    rep = {'coppie_base': cop(base), 'coppie_extra_en': cop(extra), 'frasi_da_tradurre': len({t for x in base for _, t in x['turni']}), 'scarti': dict(scarti)}
    json.dump(rep, open(os.path.join(OUT, 'estrazione.json'), 'w'), indent=1, ensure_ascii=False); print(json.dumps(rep, indent=1, ensure_ascii=False))

if __name__ == '__main__': main()
