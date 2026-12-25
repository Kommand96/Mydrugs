#!/usr/bin/env python3
# Joi 6.5.9: scrive js/farmaci659.js, i nomi di farmaci di una parola sola che la rete sulla salute (js/salute659.js) sa riconoscere. GPL-3.0.
# Uso: python3 farmaci.py <cartella v659> <ndc.zip di openFDA> <cartella con tat_<lingua>_{train,dev}.parquet> <uscita.js>
# Fonti dei nomi, tutte CC0 1.0: Wikidata (ciò che si usa per curare una malattia, P2176, con il nome nelle sette lingue; dal grafo locale, vedi grafo.py) e l'elenco NDC di openFDA
#   (https://open.fda.gov/apis/drug/ndc/; copia del 30/10/2026): marche e principi attivi dei medicinali approvati (NDA, ANDA, BLA).
# Una parola che vuol dire anche altro farebbe scattare la rete a sproposito: si tolgono quelle che compaiono nelle frasi comuni (Tatoeba, domande) e, per le marche, nei testi di Wikipedia della pagina.
#   Queste raccolte servono solo a contare: nel file scritto non c'è niente di loro. Restano le liste a mano SI (si tengono comunque) e NO (si tolgono comunque).
import sys, re, json, zlib, pickle, zipfile, unicodedata, collections, multiprocessing as mp
import numpy as np, pandas as pd
LINGUE = ('it', 'en', 'es', 'fr', 'de', 'nl', 'pt')
SALI = set('''acid acido acide saure zuur sodium sodio natrium potassium potasio kalium calcium calcio magnesium magnesio chloride cloruro hydrochloride cloridrato sulfate solfato human recombinant vitamin vitamina extract oil water glucose dextrose alcohol ethanol
iron ferro ferric ferrous zinc zinco hydrogen aluminum aluminium alluminio'''.split())
SI = set('''aspirin penicillin penicilline penicillina penicilina insulin insulina insuline morphine morfina morfine paracetamol paracetamolo cipro ibuprofen ibuprofeno testosterone testosterona testosteron antalgique antibiotic antidepressant pijnstiller
antibiotico antibiotikum progesterone progesterona melatonin melatonine antidepressivo antidepressivum analgesico analgesic lithium epinephrine methadone actos advil allegra arava botox lipitor provera prozac tylenol viagra ambien aleve depo epipen valium evista emend demerol xylocaine flector acular aveed laxative anticoagulant expectorant natriumchloride'''.split())
NO = set('''aangezichtschirurgie aneura antagonisti antibody anticorpo anticuerpo aromatase arthralgia arthralgie artralgia artralgie azijnzuur bariatria bariatric bariatrie bloedplasma blutplasma cajeput carbonic carbonico carbonique chorionic coenzima coenzyme
diethylether diphtherie drogentherapie eisencarboxymaltose electroconvulsive electroconvulsivotherapie elektroconvulsietherapie elektrokrampftherapie eletroconvulsoterapia embolisatie epispadias essigsaure etere etanoico excelentisimo falloplastica falloplastiek faloplastia
fluidotherapie follikelstimulerend follikelstimulierendes fysiologische geschlechtsangleichende gesichtschirurgie geslachtsaanpassende glicose glucosio glucosa heimlichmanoeuvre hidratacao humanes humaan hypospadias immunglobulintherapie inhibiteur interferao intraveneuze isotonische
kankerimmunotherapie kollagenase krebsimmuntherapie lactico lactique lattico lanthanum lithiumtherapie lorenzos malatiao maxillofacial maxilofacial melkzuur methoxychlor mialgia myalgia myalgie milchsaure nichtsteroidales niedermolekulares oraal ossido ossigenoterapia oxigenoterapia
oxygenotherapie phalloplastie phalloplasty postcoital psicoterapia psychodynamic psychodynamisch pyloroplastie pyloroplastik pyloroplasty radioterapia radiotherapie regeneracao regeneration reprocessing resection resseccao ringerlosung sauerstofftherapie selectieve selektiver
spiegeltherapie stimulans stimulantia strahlentherapie sucrose suero symptomatische talco teacch tranenersatzmittel verslavingszorg vloeistofvervanging zuurstoftherapie ginseng euphorbia harnstoff ureia ureum uree urea xylit xylitol xilitolo xilitol sorbit mannit boorzuur borico borsaure orthoboric orthoborique
sulfate glycerol glicerol glicerolo glicole gallium ethyl estimulacion coenzima acetique acetico rubidium anhydride citrate citrato toxine tossina arsen arsenio arseen arsenico uracil thiosulfate rianimazione stikstofmonoxide waterstofperoxide cetoglutarato gluconato fumarato fumarate hexamine
dihydrate diethyl calciumcarbonaat ergosterol ergosterolo dihydroxyacetone mentolo secretina thrombin trombina ribonuclease epidurale steroid cortisol cortisolo dopamina noradrenalina noradrenaline norepinephrine serotonin histamine adenosina methionine metionina glutamine glutamina glutammina arginine
estrogens hemin ferric ferrous dimethyl methylene methoxy chromic acellular recombinant anhydrous soybean ovine bovine felis canis bacillus streptococcus corynebacterium poliovirus vaccinia chikungunya coagulation technetium lutetium manganese tyrosine cysteine lysine lactic botulinum choline alanine
phenylalanine tryptophan proline histidine angiotensin threonine taurine leucine valine isoleucine glutamic aspartic uridine inosine glucagon fibrinogen plasminogen prothrombin ethanolamine crotalus centruroides dermatophagoides neisseria bordetella haemophilus coccidioides agrostis phleum dactylis cynodon anthoxanthum
monobasic dibasic stannous cupric tetrakis allogeneic zaire hydroquinone fluorescein dextrose
abigale additive aftera allery antara aristada aviane azor azurette bacteriostatic berkley betr breo camila careall careone charlotte cleancare coly crcle cysto derma detrol diluent dolex dolo dotti drax econ edex egaten elliotts emerphed equaline errin exelon exem expectorant flac flex forane gallifrey gencare
goodmeds goodnow gonal gwyn hailey heather heliox idose injoy ipol jaimiess jasmiel joyeaux kaitlib kirkland kirsty kroger lactated larin layolis leukine marlissa mckesson medline membraneblue mili minzoya mono nabi nereus nikki nitro ovide pall perrigo postday pred prolate purified purixan readi reconstituted redicare
rexall ringers sojourn solu stimate sunmark syeda tarina terrell testim tham theo tice tilia tissueblue tobi topcare topco uline ultane unishield vienva visionblue walgreens welby wilate winco xarah xpect adenovirus attero ayuna blip lojaimiess tydemy
apri confi fluad anthim triptan antidote associacao'''.split()) - SI
norma = lambda s: ' '.join(re.sub(r'[^a-z0-9]+', ' ', re.sub(r'[\u0300-\u036f]', '', unicodedata.normalize('NFD', s.lower().replace('ß', 'ss')))).split())
senza = lambda s: re.sub(r'[\u0300-\u036f]', '', unicodedata.normalize('NFD', s.replace('ß', 'ss')))
PAROLA = re.compile(r'[a-zà-öø-ÿœß]{4,}')
def wikidata(v659):   # principi attivi e cure, nelle sette lingue
    Z = np.load(v659 + '/grafo.npz'); p, k, x = Z['p'], Z['k'], Z['x']; T = set(x[(p == 2176) & (k == 0)].tolist()); A = set()
    for l in LINGUE:
        L = pickle.load(open(f'{v659}/etichette_{l}.pkl', 'rb'))
        for n in (L[q] for q in T if q in L):
            for pezzo in re.split(r'[/]| e | and | und | et | en | y ', n):
                w = norma(re.sub(r'\([^)]*\)-?', '', pezzo)).split()
                if len(w) == 1 or len(w) == 2 and w[0] not in SALI: A.add(w[0])
                elif len(w) == 2: A.add(w[1])
    return {w for w in A if len(w) >= 5 and not w.isdigit()}
def openfda(f):   # marche e principi attivi dei medicinali approvati: con ricetta, e da banco solo se si prendono per bocca (niente dentifrici, creme, disinfettanti)
    z = zipfile.ZipFile(f); marche, princ = set(), set()
    for r in json.load(z.open(z.namelist()[0]))['results']:
        t = r.get('product_type') or ''; banco = t.startswith('HUMAN OTC')
        if not re.match(r'(NDA|ANDA|BLA)', r.get('marketing_category') or ''): continue
        if t.startswith('HUMAN PRESC') or t in ('VACCINE', 'PLASMA DERIVATIVE') or banco and 'ORAL' in ' '.join(r.get('route') or []) and not re.search('PASTE|GEL|RINSE|MOUTHWASH|LOZENGE', r.get('dosage_form') or ''):
            b = norma(r.get('brand_name_base') or r.get('brand_name') or '').split(); g = [norma(a['name']) for a in r.get('active_ingredients') or []]
            if b: marche.add(b[0])
            if not banco or len(g) <= 4: princ.update(a.split()[0] for a in g if a)
    return {w for w in marche if len(w) >= 4}, {w for w in princ if len(w) >= 5}
def comuni(tatoeba, v659):   # parole delle frasi di tutti i giorni
    V = set()
    for l in ('it', 'es', 'fr', 'de', 'nl', 'pt'):
        for s in ('train', 'dev'):
            t = pd.read_parquet(f'{tatoeba}/tat_{l}_{s}.parquet')
            for c in ('english', 'non_english'):
                for q in t[c]: V.update(norma(q).split())
    for _, _, q in json.load(open(v659 + '/bis/lingua_dom.json')): V.update(norma(q).split())
    return V
def conta(a):   # quante volte ogni candidato compare in minuscolo nei testi di Wikipedia della pagina (blocchi deflate uno dopo l'altro)
    f, C = a; b = memoryview(open(f, 'rb').read()); c = collections.Counter(); p = 0
    while p < len(b):
        d = zlib.decompressobj(-15); t = []; q = p
        while not d.eof:
            if q >= len(b): raise SystemExit('fine inattesa: ' + f)
            t.append(d.decompress(b[q:q + 300000])); q += 300000
        p = min(q, len(b)) - len(d.unused_data)
        for x in PAROLA.findall(b''.join(t).decode('utf-8', 'ignore')):
            y = x if x.isascii() else senza(x)
            if y in C: c[y] += 1
    return c
def main():
    v659, ndc, tatoeba, uscita = sys.argv[1:5]; A = wikidata(v659); M, G = openfda(ndc); G -= A; M -= A | G; V = comuni(tatoeba, v659); C = A | G | M; c = collections.Counter(); print('candidati: wikidata', len(A), '· principi in più', len(G), '· marche in più', len(M))
    with mp.Pool(2) as p:
        for x in p.imap_unordered(conta, [(f'{v659}/pagina/{f}', C) for f in ['testi.bin'] + [f'vocit_{l}.bin' for l in LINGUE if l != 'en']]): c.update(x)
    lunga = lambda w: len(w) >= 5 and w.isascii() and not re.search(r'\d', w); tiene = lambda w: w in SI or w not in V and w not in NO
    X = sorted({w for w in A | G if lunga(w) and tiene(w)} | {w for w in M if lunga(w) and tiene(w) and (w in SI or c[w] < 25)} | SI & C); print('nomi', len(X))
    open(uscita, 'w', encoding='utf-8').write('''/* Joi 6.5.9 — farmaci659.js: nomi di farmaci di una parola sola (senza accenti, minuscoli), per riconoscere le domande su dosi e medicine (salute659.js). Solo per riconoscerle: qui non c'è nessuna informazione medica.
 * Fonti, tutte CC0 1.0: Wikidata (ciò che si usa per curare una malattia, P2176, con il nome nelle sette lingue) e l'elenco NDC di openFDA (U.S. Food and Drug Administration, https://open.fda.gov/apis/drug/ndc/, copia del 30/10/2026):
 * marche e principi attivi dei medicinali approvati. Tolte le parole che vogliono dire anche altro. Il resto del codice: GPL-3.0. */
const FARMACI659 = new Set((''' + "'" + ' '.join(X) + "'" + ''').split(' '));
''')
if __name__ == '__main__': main()
