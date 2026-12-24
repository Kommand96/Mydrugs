# Fase 6.5.6 — Joi dà del tu. OPUS-MT traduce «you» un po' col tu e un po' con voi / lei / usted / vous / Sie / u:
# le risposte formali si ritraducono vietando al traduttore i pezzi di parola di cortesia (CTranslate2, suppress_sequences),
# e «saresti disposto/a», che obbligherebbe a scegliere il genere dell'utente, diventa una forma senza genere.
import re, json, os
F = {
 'it': r"\b(voi|vostr[oaie]|avete|siete|potete|potreste|sentite|dite|pensate|volete|avreste|sareste|vorreste|credete|fate|sapete|notate|provate|trovate|ricordate|immaginate|vedete|vivete|affrontate|tenete|riuscite|prendete|vi|avevate|eravate|stavate|state|\w+(erete|irete|reste|avate|evate)|lei|suo|sua|suoi|sue)\b",
 'es': r"\b(usted(es)?|su|sus|le|les|vosotros|vosotras|vuestr\w+|os|puede|podría|tiene usted|dígame|cuénteme|haya notado|se siente usted|ustedes)\b",
 'fr': r"\b(vous|votre|vos|avez|êtes|pouvez|pourriez|sentez|pensez|voulez|aimeriez|seriez|\w+ez)\b", 'de': r"\b(Sie|Ihnen|Ihr|Ihre[nmrs]?|ihr|euch|eure?[nmrs]?)\b", 'nl': r"\b([uU]|[uU]w|uzelf|jullie)\b",
 'pt': r"\b(vocês|senhora?|vós|voss[oa]s?|os senhores)\b"}
I = {
 'it': r"\b(tu|ti|te|tuo|tua|tuoi|tue|hai|sei|puoi|potresti|senti|pensi|vuoi|credi|saresti|vorresti|riesci|stai|avresti|sai|fai|provi|noti|vedi|avevi|eri|ricorda|prova|cerca|\w+(ti|sti|rai))\b|\w+(arti|erti|irti)\b",
 'es': r"\b(tú|tu|tus|te|ti|contigo|has|eres|estás|tienes|puedes|podrías|sientes|crees|piensas|quieres|estarías|serías|harías|\w+(aste|iste|ías|arte|erte|irte|ándote|éndote)|\w{2,}[aeáé]s)\b",
 'fr': r"\b(tu|te|toi|ton|ta|tes)\b|\bt'", 'de': r"\b(du|dich|dir|dein\w*|[Dd]u)\b", 'nl': r"\b(je|jij|jou|jouw|jezelf)\b", 'pt': r"."}
RF = {L: re.compile(r, 0 if L == 'de' else re.I) for L, r in F.items()}; RI = {L: re.compile(r, re.I) for L, r in I.items()}
TU = re.compile(r"(?<!thank )\b(you|your|yourself|you're|you've)\b", re.I)
# «¿Alguna vez se ha tomado…?», «Ha mai notato…?»: cortesia senza pronome. Si guarda domanda per domanda, dove l'inglese chiede «have / do / could you».
DOM_EN = re.compile(r"\b(have|had|do|did|are|were|can|could|would|will|might|if) you\b", re.I)
VERBO3 = {
 'es': re.compile(r"\b(ha|había|habría|puede|podría|estaría|está|cree|siente|tiene|quiere|piensa|recuerda|nota|se siente|haría|diría|gustaría|sería|es|considera|considerado)\b", re.I),
 'it': re.compile(r"\b(ha|aveva|avrebbe|può|potrebbe|sarebbe|crede|sente|vuole|pensa|ricorda|nota|farebbe|direbbe|vorrebbe|riesce|considera)\b", re.I)}
TU_FORTE = {
 'es': re.compile(r"\b(tú|tu|tus|te|ti|contigo|has|habías|habrías|eres|eras|estás|estabas|tienes|tenías|puedes|podrías|podías|sientes|sentías|crees|piensas|quieres|querías|estarías|serías|harías|dirías|notas|recuerdas|haces|vas|ves|sabes|\w+(aste|iste|ías|arte|erte|irte|ándote|éndote))\b", re.I),
 'it': RI['it']}
def cortesia_nascosta(L, en, t):
    if L not in VERBO3: return False
    qe = [x for x in re.findall(r"[^.?!]*\?", en)]; qt = [x for x in re.findall(r"[^.?!]*\?", t)]
    if len(qe) != len(qt): return False
    return any(DOM_EN.search(a) and VERBO3[L].search(b) and not TU_FORTE[L].search(b) for a, b in zip(qe, qt))
def formale(L, en, t): return bool(RF[L].search(t)) or bool(TU.search(en)) and not RI[L].search(t) or cortesia_nascosta(L, en, t)
TRATTINO = re.compile(r"\s[-–—]\s")
# OPUS-MT portoghese perde le maiuscole accentate: «⁇ s vezes», «⁇ ptimo». Si rimettono le parole sicure; ogni altro ⁇ si toglie.
PERSE = [(r"s(?= )", "Às"), (r"(p?tim[oa]s?)\b", r"Ó\1"), (r"ndia\b", "Índia"), (r"leo\b", "Óleo"), (r"culos\b", "Óculos"), (r"(ltim[oa]s?)\b", r"Ú\1"),
         (r"(nic[oa])\b", r"Ú\1"), (r"(?=(medida|noite|espera|procura|tua|praia)\b)", "À ")]
def maiuscole(t):
    if "⁇" not in t: return t
    for a, b in PERSE: t = re.sub(r"(?<![^\s\"'«“(])⁇ *" + a, b, t)
    return re.sub(r" +([.,!?])", r"\1", re.sub(r"  +", " ", re.sub(r" ?⁇ ?", " ", t))).strip()
# «I'm glad you reached out» reso alla lettera
CONTATTO = [(r"che tu abbia contattato\b", "che tu me ne parli"), (r"\bhayas contactado para obtener apoyo", "hayas buscado apoyo"), (r"de que hayas contactado\b", "de que me lo cuentes"),
            (r"que tu aies contacté\b", "que tu m'en parles"), (r"por teres contactado\b", "por me teres contado")]
def spazi(en, t):
    """OPUS-MT stacca a volte i segni: «¿ Cómo», «ont - ils», «a - t - il». I trattini si riuniscono solo se l'inglese non ne ha."""
    t = re.sub(r"([¿¡])\s+", r"\1", maiuscole(t))
    for a, b in CONTATTO: t = re.sub(a, b, t)
    if not TRATTINO.search(en): t = re.sub(r"(?<=[^\W\d]) - (?=[^\W\d])", "-", t)
    return t
SENZA_GENERE = {
 'it': [(r"\b([Ss])ei dispost[oa] ad? ", r"te la senti di "), (r"\b([Ss])aresti (dispost|pront)[oa] ad? ", "te la sentiresti di "), (r"\b[Tt]i sei sentit[oa]\b", "ti sentivi"), (r"\b[Nn]on sei (il |l')?(sol[oa]|unic[oa])( in questo)?\b(?! (che|a)\b)", "non devi affrontarlo in solitudine")],
 'es': [(r"\bestarías dispuest[oa] a ", "te animarías a "), (r"\bestás dispuest[oa] a ", "te animas a "), (r"\bno estás sol[oa]( en esto)?\b", "no tienes que afrontarlo en soledad")],
 'fr': [(r"\bserais-tu (prête?|disposée?) à ", "aimerais-tu "), (r"\btu serais (prête?|disposée?) à ", "tu aimerais "), (r"\bes-tu (prête?|disposée?) à ", "veux-tu "), (r"\btu n'es pas seule?\b", "tu peux compter sur du soutien")],
 'pt': [(r"\bestarias dispost[oa] a ", "gostarias de "), (r"\bestás dispost[oa] a ", "queres "), (r"\bestaria dispost[oa] a ", "gostaria de "), (r"\bestá dispost[oa] a ", "quer "), (r"\bnão estás? sozinh[oa]\b", "não precisas de enfrentar isto sem ajuda")]}
def neutra(L, t):
    for a, b in SENZA_GENERE.get(L, []):
        def f(m):
            i = m.start(); return b[0].upper() + b[1:] if m.group(0)[0].isupper() else b
        t = re.sub(a, f, t, flags=re.I)
    return t
# genere dell'utente rimasto nella frase (non si sa quale sia): fuori dalla banca
GENERE = {
 'it': r"\b(sei|eri|sarai|saresti|sentirti|sentito|sentita|ti senti|ti sentivi|essere|sentire|ti sei|te stess|da) ?(\w+mente |così |molto |più |mai |stat[oa] )?(sol[oa]|stanc[oa]|prontt?[oa]|sicur[oa]|dispost[oa]|bloccat[oa]|sopraffatt[oa]|stress\w+t[oa]|preoccupat[oa]|spaventat[oa]|ansios[oa]|arrabbiat[oa]|frustrat[oa]|delus[oa]|ferit[oa]|trist[oa]|\w+(at|it|ut)[oa]|isolat[oa])\b|\bte stess[oa]\b|\bconvint[oa]\b",
 'es': r"\b(estás|eres|estabas|sientes|sentías|sentirte|sentido|estar|ser|haberte|tú|has|ti) ?(tan |muy |más )?(sol[oa]|cansad[oa]|list[oa]|segur[oa]|dispuest[oa]|atrapad[oa]|abrumad[oa]|preocupad[oa]|asustad[oa]|ansios[oa]|enojad[oa]|frustrad[oa]|decepcionad[oa]|herid[oa]|estresad[oa]|aislad[oa]|mism[oa]|agotad[oa]|nervios[oa])\b",
 'fr': r"\b(tu es|tu étais|es-tu|te sens|te sentais|te sentir|t'es|être) ?(si |très |plus |aussi )?(seule?|prête?|sûre?|disposée?|bloquée?|submergée?|inquiète?|effrayée?|anxieu(x|se)|fâchée?|frustrée?|déçue?|blessée?|stressée?|isolée?|fatiguée?|épuisée?|nerveu(x|se))\b",
 'pt': r"\b(estás|está|és|é|sentes|sente|sentir-te|sentir|estar|tu|sentias|sentia) ?(tão |muito |mais )?(sozinh[oa]|cansad[oa]|pront[oa]|segur[oa]|dispost[oa]|pres[oa]|sobrecarregad[oa]|preocupad[oa]|assustad[oa]|ansios[oa]|zangad[oa]|frustrad[oa]|desapontad[oa]|magoad[oa]|estressad[oa]|isolad[oa]|exaust[oa]|nervos[oa])\b|\b(ti|você|si) mesm[oa]\b"}
RG = {L: re.compile(r, re.I) for L, r in GENERE.items()}
def col_genere(L, t): return L in RG and bool(RG[L].search(t))

def ritraduci_informali(L, en_t, Traduttore):
    """{en: traduzione} -> {en: nuova traduzione} per le formali; resta fuori chi rimane formale."""
    from traduci_corpus import proposizioni, separa_emoji, ritocca
    mal = [en for en, t in en_t.items() if formale(L, en, t)]
    tr = Traduttore(L); voc = json.load(open(os.path.join(os.environ.get('JOI_MT', '/home/user/hannah/mt'), 'en-' + L, 'shared_vocabulary.json')))
    vieta = [[p] for p in voc if p.startswith('▁') and RF[L].fullmatch(p[1:]) and p[1:] not in ('ihr', 'state', 'vi') or L == 'fr' and p == 'vous' or L == 'de' and p in ('▁Sie', '▁Ihnen')]
    # anche le parole di cortesia che il vocabolario spezza («A|vete»): si vieta la sequenza intera
    PAROLE = {'it': 'avete siete potete potreste sentite pensate volete avreste sareste vorreste credete notate provate trovate ricordate immaginate vostro vostra vostri vostre eravate avevate prova', 'es': 'usted ustedes puede podría su sus vuestro os', 'fr': 'vous votre vos avez êtes pouvez pourriez sentez pensez voulez aimeriez seriez aviez étiez', 'de': 'Sie Ihnen Ihr Ihre Ihren Ihrem Ihrer', 'nl': 'u uw uzelf jullie', 'pt': 'vocês senhor senhora vosso vossa'}[L].replace(' prova', '').split()
    vieta += [q for w in PAROLE for v in {w, w[0].upper() + w[1:]} for q in [tr.tgt.encode(v, out_type=str)] if len(q) > 1]
    pz = [(i, separa_emoji(p)[0]) for i, en in enumerate(mal) for p in proposizioni(en)]; pz = [x for x in pz if x[1]]; o = sorted(range(len(pz)), key=lambda k: len(pz[k][1]))
    toks = [([tr.pre] if tr.pre else []) + tr.src.encode(pz[k][1], out_type=str)[:200] + ['</s>'] for k in o]
    out = tr.tr.translate_batch(toks, beam_size=4, max_batch_size=32, batch_type='examples', max_decoding_length=256, no_repeat_ngram_size=4, suppress_sequences=vieta)
    u = [[] for _ in mal]
    for k, r in zip(o, out): u[pz[k][0]].append((k, ritocca(L, tr.tgt.decode(r.hypotheses[0]))))
    nuove = {en: ' '.join(x for _, x in sorted(v)) for en, v in zip(mal, u)}
    return nuove, sum(formale(L, en, t) for en, t in nuove.items())
