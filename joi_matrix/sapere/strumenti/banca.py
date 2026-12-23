# Sceglie e pulisce gli articoli della banca (lingua originale). Uso: python3 banca.py <lingua> ...   -> articoli_<lingua>.jsonl.gz, vocabolario_<lingua>.pkl
import os, sys, re, json, gzip, glob, pickle, collections, math, multiprocessing as mp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', '..', 'sft', 'strumenti'))
from caratteristiche import gettoni
V = os.environ.get('JOI_VITAE', '/home/user/vitae'); LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
MAX_ART, MAX_AMBITO = 30000, 4500
FINE = re.compile(r"^(note|bibliografia|voci correlate|altri progetti|collegamenti esterni|fonti|see also|references|external links|further reading|notes|sources|bibliography|citations|footnotes|véase también|referencias|bibliografía|enlaces externos|notas|voir aussi|références|notes et références|bibliographie|liens externes|articles connexes|annexes|siehe auch|literatur|weblinks|einzelnachweise|quellen|zie ook|bronnen|externe links?|literatuur|bronnen, noten en/of referenties|referenties|referências|ver também|ligações externas|bibliografia|notas e referências)\b", re.I)
MESI = r"gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre|january|february|march|april|may|june|july|august|september|october|november|december|enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre|janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre|januar|februar|märz|april|juni|juli|august|oktober|dezember|januari|februari|maart|mei|augustus|janeiro|fevereiro|março|maio|junho|julho|setembro|outubro|dezembro"
PERSONA = re.compile(r"^[^.]{0,120}?\((?:[^)]{0,80}?)(?:\d{1,2}\.? (?:de |di |d')?(?:" + MESI + r")(?: de| del)? \d{3,4}|\bborn\b|\*\s*\d|°|\b\d{3,4}\s*[-–—]\s*(?:\w+,? )?(?:\d{1,2} \w+ )?\d{3,4}\b)", re.I)
OPERA = re.compile(r"\b(album|singolo|single by|film|canzone|song|videogioco|video game|videojuego|jeu vidéo|computerspiel|videospiel|computerspel|manga|anime|band|gruppo musicale|romanzo|novel by|novela de|roman de|rivista|television|televisiv\w+|televisión|série télévisée|fernsehserie|televisieserie|board game|card game|video ?games?|gioco da tavolo|juego de mesa|jeu de société|brettspiel|bordspel|book by|book written|libro di|libro de|livre de|buch von|boek van|gemeinde|gemeente|municipality|municipio|município|village|villaggio|township|località|squadra|football club|calciatore|footballer|politician|cognome|surname|apellido|nom de famille|familienname|achternaam|sobrenome|stazione|railway station|asteroid|asteroide|comics|fumett\w+|nave|ship|locomotiv\w+|autovettura|racchetta|wrestling|genere di|genus of|species of|género de|especie de|genre de|espèce de|gattung|geslacht van|soort uit|gênero de|espécie de|famiglia di|family of (?:moths|beetles|flies))\b", re.I)
# comuni come enti: «la più comune precipitazione» non lo è
COMUNE = re.compile(r"\b(?:è|era|fu|es|est|é|ist|is) (?:un|una|une|um|uma)(?: ancienne| ex| antiguo| antica| vecchio)? (?:comune|comuna|commune)\b|\bcomun[ei] (?:italian|frances|tedesc|spagnol|svizzer|austriac|rumen|sparso)", re.I)
# per i concetti di base (molto collegati in ConceptNet, voce estesa) conta solo «è un film», non la parola film da qualche parte
OPERA_B = re.compile(r"\b(?:è|era|fu|es|fue|est|é|foi|ist|war|is|was)(?: \S+){1,4}? (?:album|singolo|single|film|canzone|song|canción|chanson|videogioco|video game|videojuego|jeu vidéo|computerspiel|videospiel|computerspel|manga|anime|romanzo|novel|novela|roman|rivista|magazine|serie televisiva|television series|board game|card game|comune italiano|municipality|municipio|village|villaggio|township|squadra|football club|cognome|surname|apellido|nom de famille|familienname|achternaam|sobrenome|nome proprio|given name|personaggio|character|personaje|personnage|band|rock group|book|fumetto|comic)\b", re.I)
DISAMB = re.compile(r"^[^.\n]{1,40} [–-] |\b(hac\w+ referencia a|en esta enciclopedia|può riferirsi a|may refer to|can refer to|puede referirse a|peut désigner|peut faire référence|steht für|bezeichnet:|kan verwijzen naar|kan betrekking hebben|pode referir-se|pode se referir|may also refer)\b", re.I)
DISC = {'matematica': r"matem|mathem|wiskund|statist|estadíst|estatíst|algebra|álgebra|algèbre|geometr|géométr|meetkund|topolog|\blogica\b|\blogique\b|\blogic\b|\blógica\b|\blogik\b", 'fisica': r"fisica|física|physi[ck]|physique|natuurkund|meccanica|\bmechanics|\bmechanik\b|\bmechanica\b|mécanique|mecánica|mecânica|optic|optik|ottica|óptica|ótica|optique|termodin|thermod|elettrotec",
 'chimica': r"chimi|chemi[es]|química|scheikund|bioch|bioqu", 'medicina': r"medicin|médecin|medizin|geneesk|anatom|farmac|pharma|neurolog|malatti|patolog|pathol|disease|disorder|disturbo|trastorno|\btrouble|störung|stoornis|transtorno|infiamm|inflam|entzünd|ontstek|enfermedad|maladie|krankheit|erkrankung|ziekte|aandoening|doença|s[iíy]n?dr[oó]m", 'biologia': r"biolog|genet|genét|génét|ecolog|écolog|ökolog|enzim|enzym|protein|proteín|protéin|eiwit|hormon|ormone",
 'informatica': r"informati[ckq]|informáti|comput|elettronic|electronic|electrónic|eletrôni|électroni|elektroni|algorit|algoritme|machine learning", 'economia': r"econom|econom|économ|ökonom|volkswirt|finan", 'filosofia': r"filosof|philosoph", 'psicologia': r"psicolog|psycholog", 'linguistica': r"linguist|lingüíst|sprachwissen|taalkund", 'astronomia': r"astronom|sterrenk",
 'terra': r"geolog|géolog", 'diritto': r"diritto|\blaw\b|derecho|\bdroit\b|rechtswiss|rechtsgel|direito", 'societa': r"sociolog", 'ingegneria': r"ingegner|engineer|ingenier|ingénier|engenhar|\btechnik\b|\btechniek\b"}
DISC = {k: re.compile(v, re.I) for k, v in DISC.items()}
MESTIERE = re.compile(r"\b(matematic[oa]|fisic[oa]|chimic[oa]|biolog[oa]|medic[oa]|filosof[oa]|economista|astronom[oa]|ingegnere|professor\w*|scienziat[oa]|psicolog[oa]|linguista|giurista|avvocato|mathematician|physicist|chemist|biologist|physician|philosopher|economist|astronomer|engineer|scientist|psychologist|linguist|lawyer|jurist|theologian|matemátic[oa]|físic[oa]|químic[oa]|biólog[oa]|médic[oa]|filósof[oa]|astrónom[oa]|astrônom[oa]|ingenier[oa]|engenheir[oa]|científic[oa]|cientista|psicólog[oa]|mathématicien\w*|physicien\w*|chimiste|biologiste|médecin|philosophe|économiste|astronome|ingénieure?|scientifique|psychologue|mathematiker\w*|physiker\w*|chemiker\w*|biologe|biologin|arzt|ärztin|mediziner\w*|philosoph|philosophin|ökonom|astronom|ingenieur\w*|psychologe|jurist\w*|theologe|wiskundige|natuurkundige|scheikundige|bioloog|arts|filosoof|econoom|astronoom|psycholoog|theoloog|unternehmen|company|azienda|empresa|entreprise|bedrijf|università|university|universidad|université|universität|universiteit|universidade)\b", re.I)
AZIENDA = re.compile(r"\b(?:società|azienda|impresa|compagnia|compañía|empresa|société|entreprise|companhia|company|corporation|manufacturer|Unternehmen|Konzern|Hersteller|bedrijf|onderneming|organizzazione|organización|organisation|organization|organização|Organisation|organisatie|associazione|asociación|association|associação|Verein|vereniging|editore|editorial|publisher|éditeur|Verlag|uitgeverij|editora|festival|premio|award|prix|Preis|prijs|prêmio|prémio)\b")
# parola di collegamento seguita da un verbo o da punteggiatura: lì mancava un collegamento o una formula
BUCO = re.compile(r"\b(?:di|del|della|dei|delle|dal|dalla|nel|nella|il|lo|la|gli|un|una|de|du|des|le|les|el|los|las|do|da|dos|das|os|um|uma|of|the|an|with|von|der|dem|den|des|ein|eine|einem|van|het|een|met) (?:is|are|was|è|sono|era|es|son|est|sont|ist|sind|war|zijn|wordt|é|são|foi)\b(?! \w+['’])")
PAR = re.compile(r'\s*\([^)]*\)\s*$')
# «con oltre specie», «etwa km»: lì c'era un numero
SENZA_N = re.compile(r"\b(?:oltre|circa|più di|over|about|approximately|more than|plus de|environ|más de|unos|unas|mehr als|etwa|rund|über|meer dan|ongeveer|mais de|cerca de) (?:specie|species|espèces|especies|Arten|soorten|espécies|km|m|cm|mm|kg|g|°C|persone|people|personnes|personas|Menschen|mensen|pessoas|anni|years|ans|años|Jahren?|jaar|anos|abitanti|milioni|millions?|millones|Millionen|miljoen|milhões|%)(?=[\s.,;)]|$)")
VUOTO = re.compile(r"\b(le|la|les|une?|il|lo|gli|el|los|las|der|die|das|ein|eine|het|de|een|the|an?|os?|as?|um|uma)(?: {2,}| \(\s*\) )(?:\(\s*\) *)?(?=\(|ou |oder |of |or |o |est |ist |è |es |is |é )")
def frasi(p):
    p = re.sub(r"\b(dem|am|im|des|der|den|vom|zum|ab|bis|seit|ins|und|oder|frühen|späten|Ludwig|Heinrich|Karl) (\d{1,2})\.(?= [A-ZÄÖÜ])", "\\1 \\2\u0001", p)       # ordinali tedeschi: «seit dem 18. Jahrhundert»
    # frasi senza spezzare le abbreviazioni e le iniziali
    q = re.sub(r"\b(ca|es|ecc|etc|sig|dott|prof|dr|mr|mrs|st|vs|cf|fig|vol|pp?|art|n|nr|bzw|z\.\s?b|d\.\s?h|u\.\s?a|bijv|o\.\s?a|p\.\s?ex|ex|env|approx|e\.g|i\.e|gen|jh|Chr|a\.\s?C|d\.\s?C|inh|sp|var|[A-Z])\.(?=\s)", lambda m: m.group(0).replace('.', '\u0001'), p, flags=re.I)
    return [x.replace('\u0001', '.').strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Þ«\"“„¿¡0-9])", q) if x.strip()]
def pulisci(x):
    x = re.sub(r'\{\|.*?\|\}|^[|!].*$', '', x, flags=re.S | re.M) if '|' in x else x
    x = re.sub(r'^\s*\w+ Article: ', '', x.replace('\xad', '')); x = re.sub(r'\s*\([^()]{0,60}\s\)', '', x); x = re.sub(r'\([^()]{0,160}(?:\s;|;\s*\)|,\s*\)|\(\s*;|: *[,;)])[^()]{0,160}\)', '', x)
    x = re.sub(r'\[\[\s*[^\]]{0,30}\]\]|\[\d+\]', '', x); x = re.sub(r'\(\s*[,;:]?\s*\)|\(\s*[,;]\s*', lambda m: '(' if not m.group(0).endswith(')') else '', x)
    x = re.sub(r',? (?:de |con |mit |met |with |avec |di |do )?(?:s[ií]mbolo|symbol\w*|symbool) +(?:(?:ou|o|or|oder|of|e|y) *)?,', ',', x)      # «de símbolo  ou , com»: il simbolo si era perso
    return re.sub(r'[ \t\xa0]+', ' ', x)
FRANCESE = False      # in francese lo spazio prima di «:» e «;» è la norma, altrove è il segno di qualcosa che manca
def buona(f):
    n = len(f)
    if not 30 <= n <= 520 or f[0].islower() or re.search(r'\w [.,](\s|$)' if FRANCESE else r'\w [.,;:](\s|$)', f) or f[-1] not in '.!?»"”)' : return False
    if BUCO.search(f) or SENZA_N.search(f): return False
    if re.search(r'\\[a-z]+|\{|\}|displaystyle|https?:|www\.|\bISBN\b|= *$', f): return False
    if re.search(r'\b(is|are|è|es|est|ist|is|é)\s*[,.;]|\(\s*[,;)]|  | ,|\bwhere\s+is\b', f): return False      # formule sparite dal testo
    return sum(c.isalpha() or c == ' ' for c in f) / n > 0.82
def sgombra(x):
    """toglie dalla prima frase etimologie, pronunce e parentesi rimaste a metà"""
    p, nl, r = x.partition('\n'); q = re.sub(r'\s*\([^()]*(?:\([^()]*\)[^()]*)*\)', '', p[:900]) + p[900:] if not buona((frasi(pulisci(p)) or [''])[0] or '.') or re.search(r'\([^)]{0,30}(latin|grec|grieg|griech|Grieks|AFI|IPA|pronun|abb?rev|dal |del |du |vom |van )', p[:300], re.I) else p
    return q + nl + r
def sezioni(x):
    L = [r.strip() for r in pulisci(x).split('\n')]; S = [['', []]]
    for i, r in enumerate(L):
        if not r: continue
        if len(r) < 70 and r[-1] not in '.:;,!?»)”"' and not re.match(r'^[-*•]', r):
            if FINE.match(r): break
            S.append([r, []]); continue
        S[-1][1] += [f for f in frasi(r) if buona(f)]
    return [(h, f) for h, f in S if f]
def leggi(L):
    global FRANCESE; FRANCESE = L == 'fr'
    amb, gr = pickle.load(open(os.path.join(V, f'ambiti_{L}.pkl'), 'rb'))
    A = {}; sc = collections.Counter(); voc = collections.Counter()
    for f in sorted(glob.glob(os.path.join(V, 'wiki', f'*wiki-*_{L}.jsonl.gz'))):
        for l in gzip.open(f, 'rt'):
            d = json.loads(l); t, x = d['t'], re.sub(r'^\s*\w+ Article: ', '', d['x']); k = PAR.sub('', t).lower().replace(' ', '_'); ini = x[:420]
            if ':' in t or re.match(r'^[\d\W]', t) or len(t) > 70: sc['titolo'] += 1; continue
            if DISAMB.search(ini): sc['disambigua'] += 1; continue
            if PERSONA.search(ini): sc['persona'] += 1; continue
            b0 = gr.get(k, 0) >= 3 and len(x) >= 2000 and '(' not in t
            if OPERA_B.search(x[:260]) or COMUNE.search(x[:260]) or not b0 and OPERA.search(x[:260]): sc['opera/luogo/specie'] += 1; continue
            nome = PAR.sub('', t); par = t[len(nome):]
            if L in ('it', 'fr') and x[:1] == 'L' and x[1:1 + len(nome)].lower() == nome.lower(): x = "L'" + x[1:]
            if L == 'it' and x[:2] == 'Un' and x[2:2 + len(nome)].lower() == nome.lower(): x = "Un'" + x[2:]      # «Lorologio»: apostrofo perso col grassetto
            if x[:len(nome)] != nome and len(nome.split()) in (2, 3, 4) and k not in amb and all(p[:1].isupper() for p in nome.split()) or (k not in amb and MESTIERE.search(x[:330]) and nome.split()[-1][:1].isupper()): 
                if MESTIERE.search(x[:330]): sc['persona'] += 1; continue
            a = amb.get(k); area = a[0] if a and a[1] >= 1.0 and a[0] != 'arti' else None; s = x[:280]; base = gr.get(k, 0) >= 3 and len(x) >= 2000
            di = next((n for n, r in DISC.items() if r.search(s)), None) if d['c'] & 2 or base else None
            if par: area = di or next((n for n, r in DISC.items() if r.search(par)), None)
            elif di and (area is None or a[1] < 2): area = di
            omo = area is None and base and bool(par) and gr.get(k, 0) >= 5 and len(x) >= 4000      # «IJs (water)»: solo se la voce senza parentesi non c'è
            if area is None and base and (not par or omo): area = a[0] if a else 'generale'
            if area is None and len(x) >= 5000: area = next((n for n, r in DISC.items() if r.search(x[:600])), None)
            if area is None: sc['senza ambito'] += 1; continue
            if nome.lower() not in x[:330].lower(): x = VUOTO.sub(lambda m: m.group(1) + ' ' + (nome if L == 'de' or k not in gr else nome.lower()) + ' ', x[:200], count=1) + x[200:]      # «le  ou la myoclonie»: il titolo in grassetto si era perso
            x = sgombra(x)
            pr = next((r for r in pulisci(x).split('\n') if len(r.strip()) > 60), ''); pf = frasi(pr)
            if pf and len(pf[0]) > 520:      # definizione seguita da un lungo elenco: resta la definizione
                m = re.match(r'.{60,500}?(?=\s?[:;]\s)', pf[0], re.S)
                if m: x = pulisci(x).replace(pf[0], m.group(0) + '.', 1); pf[0] = m.group(0) + '.'
            if not pf or not buona(pf[0]): sc['prima frase rovinata'] += 1; continue
            if AZIENDA.search(pf[0][len(nome):len(nome) + 90]) and nome[1:] and nome[0].isupper() and k not in amb: sc['azienda/ente'] += 1; continue
            S = sezioni(x); n = sum(len(f) for _, ff in S for f in ff)
            if not S or n < 220 or S[0][0] != '': sc['corto'] += 1; continue
            if not any((g[:4] if len(g) < 7 else g[:5]) in x0 for x0 in [' '.join(gettoni(S[0][1][0]))] for g in gettoni(nome) if len(g) > 2 or len(nome) < 4): sc['prima frase persa'] += 1; continue
            if len(S[0][1][0]) < 32: sc['corto'] += 1; continue
            imp = min(n, 6000) / 6000 + 0.35 * math.log1p(gr.get(k, 0)) + (0.3 if a and a[1] >= 1 else 0) + (0.35 if di else 0)
            v = A.get(t)
            if v is None or v['i'] < imp: A[t] = {'t': t, 'd': area, 'i': round(imp, 3), 's': S, 'cn': k if k in gr or k in amb else None, 'omo': omo}
    piene = {PAR.sub('', t).lower() for t, v in A.items() if not v['omo']}; un = {}
    for t, v in A.items():
        if v['omo']: b = PAR.sub('', t).lower(); un[b] = max(un.get(b, (0, '')), (v['i'], t))
    A = {t: v for t, v in A.items() if not v.pop('omo') or PAR.sub('', t).lower() not in piene and un[PAR.sub('', t).lower()][1] == t}
    C = collections.Counter(); out = []
    for v in sorted(A.values(), key=lambda v: -v['i']):
        if C[v['d']] >= MAX_AMBITO: continue
        C[v['d']] += 1; out.append(v)
        if len(out) >= MAX_ART: break
    with gzip.open(os.path.join(V, f'articoli_{L}.jsonl.gz'), 'wt', compresslevel=4) as o:
        for v in out: o.write(json.dumps(v, ensure_ascii=False) + '\n'); voc.update(gettoni(v['t'] + ' ' + ' '.join(f for _, ff in v['s'] for f in ff)))
    pickle.dump(voc, open(os.path.join(V, f'vocabolario_{L}.pkl'), 'wb'))
    print(L, 'candidati', len(A), 'tenuti', len(out), dict(C), 'scartati', dict(sc), flush=True); return L
if __name__ == '__main__':
    LL = sys.argv[1:] or LINGUE
    with mp.get_context('fork').Pool(min(int(os.environ.get('JOI_PROC', 4)), len(LL))) as p: p.map(leggi, LL, chunksize=1)
    if len(LL) == 7: pickle.dump({L: pickle.load(open(os.path.join(V, f'vocabolario_{L}.pkl'), 'rb')) for L in LINGUE}, open(os.path.join(V, 'vocabolario.pkl'), 'wb'))
