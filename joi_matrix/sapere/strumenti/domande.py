# Domande native da titoli e sezioni di Wikipedia, con articolo e preposizione giusti ricavati dalla prima frase. Sette lingue.
import re, random
ART = {'it': r"(il|lo|la|l'|i|gli|le)", 'fr': r"(le|la|l'|les)", 'es': r"(el|la|los|las)", 'pt': r"(o|a|os|as)", 'de': r"(der|die|das)", 'nl': r"(de|het)", 'en': r"(the)"}
DI = {'it': {'il': 'del ', 'lo': 'dello ', 'la': 'della ', "l'": "dell'", 'i': 'dei ', 'gli': 'degli ', 'le': 'delle ', '': 'di '}, 'fr': {'le': 'du ', 'la': 'de la ', "l'": "de l'", 'les': 'des ', '': 'de '},
      'es': {'el': 'del ', 'la': 'de la ', 'los': 'de los ', 'las': 'de las ', '': 'de '}, 'pt': {'o': 'do ', 'a': 'da ', 'os': 'dos ', 'as': 'das ', '': 'de '},
      'de': {'die': 'der ', '': 'von '}, 'nl': {'de': 'van de ', 'het': 'van het ', '': 'van '}, 'en': {'the': 'of the ', '': 'of '}}
IND = {'it': r"(un'|uno|una|un)", 'fr': r'(une|un)', 'es': r'(una|un)', 'pt': r'(uma|um)', 'de': r'(eine|ein)', 'nl': r'(een)', 'en': r'(an|a)'}
DI1 = {'it': 'di ', 'fr': "d'", 'es': 'de ', 'pt': 'de ', 'nl': 'van ', 'en': 'of '}
SCOP = re.compile(r'scop|discov|descub|découv|entdeck|ontdek|descob', re.I)
PAR = re.compile(r'\s*\([^)]*\)\s*$')
def forme(L, titolo, prima):
    """(X con articolo, «di X») dalla prima frase; il nome comune torna minuscolo"""
    n = PAR.sub('', titolo); m = re.search(r"(?:^|\b)" + ART[L] + (r"\s*" if L in ('it', 'fr') else r"\s+") + re.escape(n[:1]) + '?' + re.escape(n[1:]) + r"\b", prima[:len(n) + 90], re.I)
    x = n
    if L != 'de' and n[:1].isupper() and (len(n) < 2 or not n[1].isupper()) and len(n.split()) < 6:
        # minuscolo se nel testo compare minuscolo o se è un nome comune con l'articolo
        if re.search(r'(?<![.!?] )\b' + re.escape(n[0].lower() + n[1:]), prima) or not re.search(r'\s[A-Z]', n): x = n[0].lower() + n[1:]
    a = m.group(1).lower() if m else ''
    if not a:
        m = re.search(r"(?:^|\b)" + IND[L] + r"\s*" + re.escape(n) + r"\b", prima[:len(n) + 90], re.I)
        if m:
            u = m.group(1).lower(); s = '' if u == "un'" else ' '
            return u + s + x, ('von ' + x if L == 'de' else DI1[L] + u + s + x), x
    if L in ('it', 'fr') and a == "l'": conart = "l'" + x
    else: conart = (a + ' ' if a else '') + x
    if L == 'de' and a not in ('die', ''): gen = 'von ' + x
    else: gen = DI[L].get(a, DI[L]['']) + x
    if L == 'fr' and not a and re.match(r'[aeiouhéèê]', x, re.I): gen = "d'" + x
    return conart, gen, x
# {a} X con articolo, {d} «di X», {x} X nudo
DEF = {
'it': ["che cos'è {a}?", "cos'è {a}?", "cosa significa {x}?", "mi spieghi {a}?", "parlami {d}", "che cosa si intende per {x}?", "{x}: di che si tratta?", "sai cos'è {a}?", "spiegami in parole semplici {a}", "{x}", "vorrei sapere qualcosa {d}", "definizione {d}", "come definiresti {a}?"],
'en': ["what is {a}?", "what's {x}?", "what does {x} mean?", "can you explain {a}?", "tell me about {a}", "explain {x} in simple terms", "do you know what {x} is?", "{x}", "definition {d}", "what do you know about {x}?", "I'd like to understand {x}", "what exactly is {a}?"],
'es': ["¿qué es {a}?", "¿qué significa {x}?", "¿me explicas {a}?", "háblame {d}", "¿qué se entiende por {x}?", "¿sabes qué es {a}?", "explícame {a} de forma sencilla", "{x}", "quiero saber más {d}", "definición {d}", "¿en qué consiste {a}?"],
'fr': ["qu'est-ce que {a} ?", "c'est quoi {a} ?", "que signifie {x} ?", "peux-tu m'expliquer {a} ?", "parle-moi {d}", "qu'entend-on par {x} ?", "tu sais ce qu'est {a} ?", "explique-moi {a} simplement", "{x}", "définition {d}", "en quoi consiste {a} ?"],
'de': ["was ist {a}?", "was bedeutet {x}?", "kannst du mir {x} erklären?", "erzähl mir etwas über {x}", "was versteht man unter {x}?", "weißt du, was {x} ist?", "erkläre {x} in einfachen Worten", "{x}", "Definition {d}", "was genau ist {x}?"],
'nl': ["wat is {a}?", "wat betekent {x}?", "kun je {a} uitleggen?", "vertel me over {a}", "wat wordt verstaan onder {x}?", "weet je wat {a} is?", "leg {x} eenvoudig uit", "{x}", "definitie {d}", "wat houdt {a} in?"],
'pt': ["o que é {a}?", "o que significa {x}?", "podes explicar {a}?", "pode me explicar {a}?", "fala-me {d}", "o que se entende por {x}?", "sabes o que é {a}?", "explica {a} de forma simples", "{x}", "definição {d}", "em que consiste {a}?"]}
SEZ = {   # tipo -> lingua -> (parole del titolo di sezione, domande)
'causa': {'it': (r"\bcaus|eziolog|origine|fattori di rischio", ["quali sono le cause {d}?", "da cosa è causato {x}?", "perché viene {a}?", "che cosa provoca {a}?"]), 'en': (r"\bcause|etiolog|risk factor|\borigin", ["what causes {x}?", "what are the causes {d}?", "why does {x} happen?"]),
  'es': (r"\bcausa|etiolog|factores de riesgo|\borigen", ["¿cuáles son las causas {d}?", "¿qué causa {a}?", "¿por qué se produce {a}?"]), 'fr': (r"\bcause|étiolog|facteurs de risque|\borigine", ["quelles sont les causes {d} ?", "qu'est-ce qui provoque {a} ?", "à quoi est dû {x} ?"]),
  'de': (r"ursache|ätiolog|entstehung|risikofaktor", ["was sind die Ursachen {d}?", "wodurch entsteht {x}?", "was verursacht {x}?"]), 'nl': (r"oorzaak|oorzaken|ontstaan|risicofactor", ["wat zijn de oorzaken {d}?", "waardoor ontstaat {x}?", "wat veroorzaakt {x}?"]), 'pt': (r"\bcausa|etiolog|fatores de risco|\borigem", ["quais são as causas {d}?", "o que causa {a}?", "por que ocorre {a}?"])},
'sintomi': {'it': (r"sintom|segni|clinic", ["quali sono i sintomi {d}?", "come si riconosce {a}?", "che sintomi dà {a}?"]), 'en': (r"symptom|signs|clinical|presentation", ["what are the symptoms {d}?", "how do you recognize {x}?"]), 'es': (r"síntoma|signos|clínic", ["¿cuáles son los síntomas {d}?", "¿cómo se reconoce {a}?"]),
  'fr': (r"symptôm|signes|cliniqu", ["quels sont les symptômes {d} ?", "comment reconnaître {a} ?"]), 'de': (r"symptom|klinisch|anzeichen|krankheitsbild", ["was sind die Symptome {d}?", "woran erkennt man {x}?"]), 'nl': (r"symptom|verschijnselen|klachten", ["wat zijn de symptomen {d}?", "hoe herken je {x}?"]), 'pt': (r"sintoma|sinais|clínic", ["quais são os sintomas {d}?", "como reconhecer {a}?"])},
'cura': {'it': (r"tratt|terap|cura\b|cure\b|prevenz", ["come si cura {a}?", "qual è la terapia {d}?", "come si tratta {a}?"]), 'en': (r"treat|therap|management|prevent", ["how is {x} treated?", "what is the treatment {d}?", "how can {x} be prevented?"]), 'es': (r"tratam|terap|prevenc", ["¿cómo se trata {a}?", "¿cuál es el tratamiento {d}?"]),
  'fr': (r"trait|thérap|prévent|prise en charge", ["comment soigner {a} ?", "quel est le traitement {d} ?"]), 'de': (r"behandl|therap|vorbeug|prävent", ["wie behandelt man {x}?", "was ist die Behandlung {d}?"]), 'nl': (r"behandel|therap|prevent", ["hoe wordt {x} behandeld?", "wat is de behandeling {d}?"]), 'pt': (r"tratam|terap|preven", ["como se trata {a}?", "qual é o tratamento {d}?"])},
'storia': {'it': (r"\bstoria|scoperta|storici", ["qual è la storia {d}?", "chi ha scoperto {a}?", "quando è stato scoperto {x}?"]), 'en': (r"histor|discover", ["what is the history {d}?", "who discovered {x}?", "when was {x} discovered?"]), 'es': (r"histor|descubrim", ["¿cuál es la historia {d}?", "¿quién descubrió {a}?"]), 'fr': (r"histor|découvert", ["quelle est l'histoire {d} ?", "qui a découvert {a} ?"]),
  'de': (r"geschicht|entdeckung|histor", ["was ist die Geschichte {d}?", "wer hat {x} entdeckt?"]), 'nl': (r"geschiedenis|ontdekking|histor", ["wat is de geschiedenis {d}?", "wie ontdekte {x}?"]), 'pt': (r"histór|descobert", ["qual é a história {d}?", "quem descobriu {a}?"])},
'uso': {'it': (r"\busi\b|\buso\b|utilizz|applicaz|impieg", ["a cosa serve {a}?", "quali sono gli usi {d}?", "come si usa {a}?", "quali applicazioni ha {a}?"]), 'en': (r"\buses?\b|usage|applicat", ["what is {x} used for?", "what are the applications {d}?", "how is {x} used?"]), 'es': (r"\busos?\b|utiliz|aplicac", ["¿para qué sirve {a}?", "¿cuáles son los usos {d}?"]), 'fr': (r"\busages?\b|utilis|applicat|emploi", ["à quoi sert {a} ?", "quelles sont les applications {d} ?"]),
  'de': (r"verwend|anwend|nutzung|gebrauch|einsatz", ["wofür wird {x} verwendet?", "was sind die Anwendungen {d}?"]), 'nl': (r"gebruik|toepass", ["waarvoor wordt {x} gebruikt?", "wat zijn de toepassingen {d}?"]), 'pt': (r"\busos?\b|utiliz|aplica", ["para que serve {a}?", "quais são os usos {d}?"])},
'funzione': {'it': (r"funzion|meccanism|principio", ["come funziona {a}?", "qual è la funzione {d}?"]), 'en': (r"function|mechanism|principle|operation", ["how does {x} work?", "what is the function {d}?"]), 'es': (r"funci|mecanism|principio", ["¿cómo funciona {a}?", "¿cuál es la función {d}?"]), 'fr': (r"fonction|mécanism|principe", ["comment fonctionne {a} ?", "quelle est la fonction {d} ?"]),
  'de': (r"funktion|mechanism|prinzip|wirkung", ["wie funktioniert {x}?", "was ist die Funktion {d}?"]), 'nl': (r"functie|werking|mechanism|principe", ["hoe werkt {a}?", "wat is de functie {d}?"]), 'pt': (r"funç|funciona|mecanism|princípio", ["como funciona {a}?", "qual é a função {d}?"])},
'tipi': {'it': (r"classificaz|\btipi|tipologi|varietà", ["quali tipi {d} esistono?", "come si classifica {a}?"]), 'en': (r"classif|\btypes?\b|varieties", ["what types {d} are there?", "how is {x} classified?"]), 'es': (r"clasificac|\btipos", ["¿qué tipos {d} existen?", "¿cómo se clasifica {a}?"]), 'fr': (r"classif|\btypes?\b|variétés", ["quels types {d} existent ?", "comment classe-t-on {a} ?"]),
  'de': (r"klassifi|einteilung|\barten\b|typen|formen", ["welche Arten {d} gibt es?", "wie teilt man {x} ein?"]), 'nl': (r"classific|indeling|soorten|typen|types", ["welke soorten {d} zijn er?", "hoe wordt {x} ingedeeld?"]), 'pt': (r"classifica|\btipos", ["que tipos {d} existem?", "como se classifica {a}?"])},
'proprieta': {'it': (r"propriet|caratterist|struttura|composiz", ["quali sono le proprietà {d}?", "com'è fatto {x}?", "che caratteristiche ha {a}?"]), 'en': (r"propert|characterist|structure|composition", ["what are the properties {d}?", "what is {x} made of?", "what is the structure {d}?"]), 'es': (r"propied|característ|estructura|composic", ["¿cuáles son las propiedades {d}?", "¿qué características tiene {a}?"]), 'fr': (r"propriét|caractérist|structure|composition", ["quelles sont les propriétés {d} ?", "quelles caractéristiques a {a} ?"]),
  'de': (r"eigenschaft|merkmal|aufbau|struktur|zusammensetz", ["welche Eigenschaften hat {x}?", "wie ist {x} aufgebaut?"]), 'nl': (r"eigenschap|kenmerk|bouw|structuur|samenstelling", ["wat zijn de eigenschappen {d}?", "hoe is {x} opgebouwd?"]), 'pt': (r"propried|característ|estrutura|composiç", ["quais são as propriedades {d}?", "que características tem {a}?"])}}
SEZ = {k: {L: (re.compile(r, re.I), q) for L, (r, q) in v.items()} for k, v in SEZ.items()}
def tipo_sezione(L, h):
    for k, v in SEZ.items():
        if v[L][0].search(h): return k
    return None
def domande_sezione(L, tipo, h):
    q = SEZ[tipo][L][1]
    return q if tipo != 'storia' or SCOP.search(h) else [x for x in q if not SCOP.search(x)]
def chiedi(modello, a, d, x): return modello.replace('{a}', a).replace('{d}', d).replace('{x}', x)
if __name__ == '__main__':
    print(forme('it', 'Cefalea', 'La cefalea è un dolore'), forme('fr', 'Entropie', "L'entropie est une grandeur"), forme('de', 'Reibung', 'Die Reibung ist'), forme('en', 'Black hole', 'A black hole is'), forme('it', 'Bosone di Higgs', 'Il bosone di Higgs è'), forme('pt', 'Buraco negro', 'Um buraco negro é'), forme('es', 'Agujero negro', 'Un agujero negro es'))
    for L in DEF: a = forme(L, 'Test', ''); print(L, [chiedi(q, *a) for q in DEF[L]][:3], [chiedi(SEZ[k][L][1][0], *a) for k in SEZ])
