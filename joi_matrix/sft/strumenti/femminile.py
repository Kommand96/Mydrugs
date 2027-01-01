# Joi parla al femminile («sono contenta», «sicura»). L'inglese della banca non ha genere e OPUS-MT sceglie il maschile
# per la prima persona: «I've been busy» -> «sono stato occupato». Queste regole volgono al femminile SOLO gli aggettivi
# e i participi che seguono un verbo in prima persona singolare (it, es, pt, fr), più poche formule fisse
# («obrigado», «désolé»). Sono regole, non un modello: quante frasi toccano e un campione sono in sft/risultati.
import re

SALTA_IT = {'solo', 'uno', 'tutto', 'io', 'molto', 'troppo', 'poco', 'tanto', 'proprio', 'questo', 'quello', 'nuovo', 'mio', 'tuo',
            'suo', 'nostro', 'vostro', 'così', 'mezzo', 'certo', 'meno', 'dopo', 'fuori', 'dentro', 'sopra', 'sotto', 'invece',
            'anno', 'giorno', 'lavoro', 'ragazzo', 'uomo', 'figlio', 'amico', 'fratello', 'marito', 'medico', 'studente', 'tipo',
            'modo', 'punto', 'posto', 'momento', 'pronto?'}
AVV_IT = r"(?:(?:solo|soltanto|così|molto|davvero|un po'|proprio|anche|già|ancora|sempre|tanto|piuttosto|abbastanza|troppo|veramente|un pochino|super|più|mai|non|appena|stat[oa])\s+)*"
VERBI_IT = r"(?:sono|ero|sarò|sarei|mi sento|mi sentivo|mi sono sentit[oa]|mi sono|mi ero|resto|rimango|divento|sono diventat[oa])"

SALTA_ES = {'solo', 'uno', 'todo', 'yo', 'mucho', 'poco', 'tanto', 'muy', 'nuevo', 'mismo', 'medio', 'hijo', 'amigo', 'hermano',
            'chico', 'tipo', 'año', 'trabajo', 'médico', 'momento', 'esto', 'eso'}
AVV_ES = r"(?:(?:solo|sólo|muy|tan|un poco|bastante|realmente|también|todavía|ya|siempre|demasiado|super|más|no|un poquito|algo)\s+)*"
VERBI_ES = r"(?:estoy|estuve|estaré|soy|fui|seré|me siento|me sentí|me quedé|quedé|me he sentido|he estado)"   # solo forme che sono SOLO di prima persona

SALTA_PT = {'solo', 'só', 'um', 'tudo', 'eu', 'muito', 'pouco', 'tanto', 'novo', 'mesmo', 'meio', 'filho', 'amigo', 'irmão',
            'tipo', 'ano', 'trabalho', 'médico', 'momento', 'isso', 'isto'}
AVV_PT = r"(?:(?:só|apenas|muito|tão|um pouco|bastante|realmente|também|ainda|já|sempre|demasiado|super|mais|não|meio)\s+)*"
VERBI_PT = r"(?:estou|estive|estarei|sou|fui|serei|fico|fiquei|ficarei|me sinto|sinto-me|senti-me|me senti|tenho estado|tenho andado)"   # solo prima persona

FR_E = {'content': 'contente', 'prêt': 'prête', 'sûr': 'sûre', 'seul': 'seule', 'parti': 'partie', 'venu': 'venue', 'ravi': 'ravie',
        'surpris': 'surprise', 'déçu': 'déçue', 'né': 'née', 'petit': 'petite', 'fort': 'forte', 'perdu': 'perdue', 'convaincu': 'convaincue',
        'certain': 'certaine', 'grand': 'grande', 'occupé': 'occupée', 'allé': 'allée', 'resté': 'restée', 'arrivé': 'arrivée',
        'rentré': 'rentrée', 'sorti': 'sortie', 'reconnaissant': 'reconnaissante', 'impatient': 'impatiente', 'amoureux': 'amoureuse',
        'heureux': 'heureuse', 'curieux': 'curieuse', 'nerveux': 'nerveuse', 'jaloux': 'jalouse', 'anxieux': 'anxieuse',
        'sérieux': 'sérieuse', 'furieux': 'furieuse', 'joyeux': 'joyeuse', 'actif': 'active', 'attentif': 'attentive', 'vif': 'vive',
        'gentil': 'gentille', 'bon': 'bonne', 'mignon': 'mignonne', 'fier': 'fière', 'désolé': 'désolée', 'épuisé': 'épuisée',
        'fatigué': 'fatiguée', 'inquiet': 'inquiète', 'excité': 'excitée', 'stressé': 'stressée', 'intéressé': 'intéressée',
        'honoré': 'honorée', 'touché': 'touchée', 'flatté': 'flattée', 'ému': 'émue', 'endormi': 'endormie', 'réveillé': 'réveillée',
        'malade': 'malade', 'triste': 'triste', 'tombé': 'tombée', 'passé': 'passée', 'resté': 'restée', 'devenu': 'devenue'}
FR_E['vieux'] = 'vieille'
FR_NO = {'mieux', 'deux', 'yeux', 'ceux', 'lieux', 'jeux', 'feux', 'cheveux', 'eux', 'vieux', 'peux', 'veux', 'neveux', 'aveux'}
VERBI_FR = r"(?:je suis|j'étais|je serai|je serais|je sois|je me sens|je me sentais|je me suis senti|je me suis|je reste|je suis restée?|j'ai été)"
AVV_FR = r"(?:(?:si|très|vraiment|un peu|tellement|aussi|encore|déjà|toujours|trop|super|plus|pas|bien|assez|tout|juste)\s+)*"


def _volgi_it(w):
    if w.lower() in SALTA_IT or len(w) < 4 or not w.endswith('o') or "'" in w: return w
    return w[:-1] + 'a'


def _volgi_es_pt(w, salta):
    lw = w.lower()
    if lw in salta or len(w) < 4 or "'" in w or lw.endswith(('ando', 'endo', 'indo', 'ondo')): return w   # gerundi: estoy haciendo
    if lw.endswith('o'): return w[:-1] + 'a'
    if lw.endswith('os'): return w            # plurale: non riguarda Joi da sola
    return w


def _volgi_fr(w):
    lw = w.lower()
    if lw in FR_E: return FR_E[lw] if w.islower() else FR_E[lw].capitalize()
    if lw.endswith('é') and len(lw) > 3: return w + 'e'
    if lw.endswith('eux') and len(lw) >= 6 and lw not in FR_NO: return w[:-1] + 'se'
    return w


def _applica(s, verbi, avv, volgi, catena=2):
    pat = re.compile(r"(\b" + verbi + r"\s+" + avv + r")([A-Za-zÀ-ÿ']+)", re.I)
    def rep(m):
        testa, w = m.group(1), m.group(2)
        testa = re.sub(r"\bstato\b", 'stata', testa); testa = re.sub(r"\bsentito\b", 'sentita', testa)
        testa = re.sub(r"\bdiventato\b", 'diventata', testa)
        return testa + volgi(w)
    for _ in range(catena):           # «sono stato occupato» -> «sono stata occupata»
        s = pat.sub(rep, s)
    return s


def femminile(s, lingua):
    if lingua == 'it':
        s = _applica(s, VERBI_IT, AVV_IT, _volgi_it)
        s = re.sub(r"\b(sono|ero) (stato)\b", r"\1 stata", s)
    elif lingua == 'es':
        s = _applica(s, VERBI_ES, AVV_ES, lambda w: _volgi_es_pt(w, SALTA_ES))
    elif lingua == 'pt':
        s = _applica(s, VERBI_PT, AVV_PT, lambda w: _volgi_es_pt(w, SALTA_PT))
        s = re.sub(r"\b([Oo])brigado\b", lambda m: m.group(1) + 'brigada', s)
    elif lingua == 'fr':
        s = _applica(s, VERBI_FR, AVV_FR, _volgi_fr)
        s = re.sub(r"(^|[.!?]\s+)(Désolé)(?=[\s,!.])", r"\1Désolée", s)
    return s


if __name__ == '__main__':
    prove = [('it', "Mi sei mancata anche tu, sono solo stato occupato con il lavoro."), ('it', "Sono così stanco oggi, ma sono contento di vederti."),
             ('it', "Sono uno studente e sono sicuro che andrà bene."), ('it', "Mi sento davvero fortunato."), ('it', "Sono io, sono qui."),
             ('es', "Estoy muy cansado pero estoy seguro de que todo irá bien."), ('es', "Soy un poco nervioso."),
             ('pt', "Obrigado! Estou muito cansado hoje."), ('pt', "Fiquei tão preocupado contigo."),
             ('fr', "Je suis tellement fatigué, mais je suis content de te voir."), ('fr', "Désolé, je suis un peu nerveux."), ('fr', "Je suis sûr que oui.")]
    for l, t in prove: print(l, '|', t, '->', femminile(t, l))
