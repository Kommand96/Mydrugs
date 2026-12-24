# Esporta per la pagina la tabella dei fatti, i nomi per lingua e il classificatore delle intenzioni. GPL-3.0. Uso: python3 esporta_fatti.py <cartella> [fatti] [nomi] [intenti]
import os, sys, json, gzip, struct, pickle, re, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti'), os.path.join(QUI, '..', '..', 'sapere', 'strumenti')]
from caratteristiche import fnv
import intenti as N, dati_sapere as S
V = os.environ.get('JOI_VERE', '/home/user/vere'); W = os.path.join(V, 'wd'); LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
# unità di Wikidata -> (simbolo o parola, fattore, spostamento): quelle anglosassoni si convertono
U = {'1': ('', 1, 0), 'Q712226': ('km²', 1, 0), 'Q11573': ('m', 1, 0), 'Q174728': ('cm', 1, 0), 'Q11570': ('kg', 1, 0), 'Q828224': ('km', 1, 0), 'Q174789': ('mm', 1, 0), 'Q25267': ('°C', 1, 0), 'Q3710': ('m', .3048, 0), 'Q35852': ('ha', 1, 0), 'Q41803': ('g', 1, 0),
     'Q13147228': ('g/cm³', 1, 0), 'Q573': ('@giorni', 1, 0), 'Q794261': ('m³/s', 1, 0), 'Q42289': ('°C', 5 / 9, -160 / 9), 'Q25343': ('m²', 1, 0), 'Q232291': ('km²', 2.589988, 0), 'Q577': ('@anni', 1, 0), 'Q180154': ('km/h', 1, 0), 'Q11579': ('°C', 1, -273.15), 'Q25235': ('@ore', 1, 0), 'Q7727': ('@minuti', 1, 0),
     'Q844211': ('kg/m³', 1, 0), 'Q100995': ('kg', .45359237, 0), 'Q218593': ('cm', 2.54, 0), 'Q5151': ('@mesi', 1, 0), 'Q253276': ('km', 1.609344, 0), 'Q81292': ('ha', .40468564, 0), 'Q531': ('@anni luce', 1, 0), 'Q191118': ('t', 1, 0), 'Q182429': ('m/s', 1, 0), 'Q211256': ('km/h', 1.609344, 0), 'Q1811': ('@UA', 1, 0), 'Q3674704': ('km/s', 1, 0), 'Q11574': ('s', 1, 0), 'Q23387': ('@settimane', 1, 0), 'Q180892': ('M☉', 1, 0), 'Q128822': ('km/h', 1.852, 0)}
UL = sorted({u[0] for u in U.values()}); UI = {u: i for i, u in enumerate(UL)}
PREF = {'Q25267': 0, 'Q828224': 0, 'Q11573': 0, 'Q712226': 0, 'Q174728': 1, 'Q11579': 1, 'Q11570': 0}
NOMIP = {'P6': 'capo del governo|head of government|jefe de gobierno|chef du gouvernement|Regierungschef|regeringsleider|chefe de governo', 'P26': 'coniuge|spouse|cónyuge|conjoint|Ehepartner|partner|cônjuge', 'P27': 'cittadinanza|citizenship|nacionalidad|nationalité|Staatsangehörigkeit|nationaliteit|nacionalidade', 'P35': "capo di Stato|head of state|jefe de Estado|chef d'État|Staatsoberhaupt|staatshoofd|chefe de Estado",
 'P40': 'figli|children|hijos|enfants|Kinder|kinderen|filhos', 'P47': 'confina con|borders|limita con|limitrophe de|grenzt an|grenst aan|faz fronteira com', 'P50': 'autore|author|autor|auteur|Autor|auteur|autor', 'P57': 'regia|director|dirección|réalisation|Regie|regie|realização', 'P61': "scoperta o invenzione di|discoverer or inventor|descubridor o inventor|découvreur ou inventeur|Entdecker oder Erfinder|ontdekker of uitvinder|descobridor ou inventor",
 'P86': 'musica di|music by|música de|musique de|Musik von|muziek van|música de', 'P112': 'fondatore|founder|fundador|fondateur|Gründer|oprichter|fundador', 'P127': 'proprietario|owner|propietario|propriétaire|Eigentümer|eigenaar|proprietário', 'P131': 'si trova in|located in|está en|se trouve en|liegt in|ligt in|fica em', 'P138': "prende il nome da|named after|debe su nombre a|doit son nom à|benannt nach|genoemd naar|deve o nome a",
 'P159': 'sede|headquarters|sede|siège|Hauptsitz|hoofdkantoor|sede', 'P161': 'interpreti|cast|reparto|distribution|Besetzung|rolverdeling|elenco', 'P166': 'premi|awards|premios|distinctions|Auszeichnungen|onderscheidingen|prémios', 'P169': "amministratore delegato|chief executive officer|director ejecutivo|directeur général|Geschäftsführer|bestuursvoorzitter|diretor-geral", 'P170': 'autore|creator|creador|créateur|Urheber|maker|criador',
 'P175': 'interprete|performed by|intérprete|interprète|Interpret|uitvoerende|intérprete', 'P178': 'sviluppo di|developer|desarrollador|développeur|Entwickler|ontwikkelaar|desenvolvedor', 'P186': 'materiale|made of|material|matériau|Material|materiaal|material', 'P225': 'nome scientifico|scientific name|nombre científico|nom scientifique|wissenschaftlicher Name|wetenschappelijke naam|nome científico', 'P276': 'si trova in|located in|está en|se trouve à|befindet sich in|bevindt zich in|encontra-se em',
 'P398': 'satelliti|moons|satélites|satellites|Monde|manen|satélites', 'P403': 'sfocia in|flows into|desemboca en|se jette dans|mündet in|mondt uit in|desagua em', 'P474': 'prefisso telefonico|calling code|prefijo telefónico|indicatif téléphonique|Telefonvorwahl|landnummer|indicativo telefónico', 'P488': 'presidente|chairperson|presidente|président|Vorsitz|voorzitter|presidente', 'P571': 'fondazione o creazione|established|fundación o creación|création|Entstehung|ontstaan|criação',
 'P575': 'scoperta o invenzione|discovered or invented|descubrimiento o invención|découverte ou invention|Entdeckung oder Erfindung|ontdekking of uitvinding|descoberta ou invenção', 'P577': 'uscita|released|estreno o publicación|sortie|Veröffentlichung|uitgebracht|lançamento', 'P580': 'inizio|start|inicio|début|Beginn|begin|início', 'P582': 'fine|end|fin|fin|Ende|einde|fim', 'P585': 'data|date|fecha|date|Datum|datum|data', 'P800': 'opere principali|notable works|obras destacadas|œuvres principales|bedeutende Werke|bekende werken|obras principais',
 'P828': 'causa|cause|causa|cause|Ursache|oorzaak|causa', 'P885': 'nasce da|source|nace en|source|Quelle|bron|nascente', 'P1034': 'si nutre di|main food|se alimenta de|se nourrit de|Nahrung|voedsel|alimenta-se de', 'P1101': 'piani|floors|pisos|étages|Stockwerke|verdiepingen|andares', 'P1120': 'morti|deaths|muertes|morts|Todesopfer|doden|mortes', 'P1181': 'valore|value|valor|valeur|Wert|waarde|valor', 'P1308': 'in carica|office holder|titular|titulaire|Amtsinhaber|ambtsdrager|titular',
 'P1346': 'vincitore|winner|ganador|vainqueur|Sieger|winnaar|vencedor', 'P1376': 'capitale di|capital of|capital de|capitale de|Hauptstadt von|hoofdstad van|capital de', 'P1619': 'inaugurazione|opened|inauguración|ouverture|Eröffnung|opening|inauguração', 'P2044': "altitudine|elevation|altitud|altitude|Höhe über dem Meeresspiegel|hoogte boven zeeniveau|altitude", 'P2054': 'densità|density|densidad|masse volumique|Dichte|dichtheid|densidade', 'P2146': 'periodo orbitale|orbital period|periodo orbital|période orbitale|Umlaufzeit|omlooptijd|período orbital',
 'P4511': 'profondità|depth|profundidad|profondeur|Tiefe|diepte|profundidade', 'P2250': 'durata della vita|life span|esperanza de vida|espérance de vie|Lebenserwartung|levensverwachting|esperança de vida', 'P36': 'capitale o capoluogo|capital|capital|capitale ou chef-lieu|Hauptstadt|hoofdstad|capital'}
scrivi = lambda p, b: open(p, 'wb').write(gzip.compress(b, 7, mtime=0))
def testa(m): h = json.dumps(m, ensure_ascii=False).encode(); b = struct.pack('<I', len(h)) + h; return b + b'\0' * (-len(b) % 8)
def allinea(l):
    o = b''
    for x in l: o += x.tobytes(); o += b'\0' * (-len(o) % 8)
    return o
def fatti(cart):
    T = pickle.load(open(os.path.join(W, 'tabella.pkl'), 'rb')); E = T['ent'] + T['extra']; ix = {q: i for i, q in enumerate(E)}; PR = ['P31'] + sorted({p for v in N.PROP.values() for p in v}); pi = {p: i for i, p in enumerate(PR)}
    off, P, K, X, qa, qu, qy, ta, tm, tp, st = [0], [], [], [], [], [], [], [], [], [], []
    for q in T['ent']:
        for p, vv in sorted(T['fatti'][q].items()):
            if p not in pi: continue
            if p == 'P31': vv = vv[:3]
            if isinstance(vv[0][0], list) and len(vv[0][0]) == 2: vv = sorted(vv, key=lambda x: PREF.get(x[0][1], 2))
            for v, y in vv:
                if isinstance(v, list) and len(v) == 2:
                    if v[1] not in U: continue
                    n, f, s = U[v[1]]; a = float(v[0]); a = float(f'{a * f + s:.4g}') if f != 1 or s else a; K.append(1); X.append(len(qa)); qa.append(a); qu.append(UI[n]); qy.append(int(y) if y.isdigit() else 0)
                elif isinstance(v, list):
                    m = re.match(r'([+-]\d+)-(\d\d)-(\d\d)', v[0])
                    if not m or abs(int(m[1])) > 2e9: continue
                    K.append(2); X.append(len(ta)); ta.append(int(m[1])); tm.append(int(m[2]) * 100 + int(m[3])); tp.append(min(v[1] or 9, 11))
                elif v in ix: K.append(0); X.append(ix[v])
                elif re.fullmatch(r'Q\d+', v): continue
                else: K.append(3); X.append(len(st)); st.append(v)
                P.append(pi[p])
        off.append(len(P))
    A = [np.array(off, '<u4'), np.array(X, '<u4'), np.array(qa, '<f8'), np.array([int(q[1:]) for q in E], '<u4'), np.array(ta, '<i4'), np.array(tm, '<u2'), np.array(qy, '<i2'), np.array(P, 'u1'), np.array(K, 'u1'), np.array(qu, 'u1'), np.array(tp, 'u1'), np.array([min(T['noto'].get(q, 0), 255) for q in T['ent']], 'u1')]
    scrivi(os.path.join(cart, 'fatti.bin.gz'), testa({'N': len(T['ent']), 'M': len(E), 'F': len(P), 'Q': len(qa), 'T': len(ta), 'prop': PR, 'unita': UL, 'st': st}) + allinea(A)); print('fatti', len(P), os.path.getsize(os.path.join(cart, 'fatti.bin.gz')) / 1e6, 'MB', flush=True)
def nomi(a):
    L, cart = a; T = pickle.load(open(os.path.join(W, 'tabella.pkl'), 'rb')); Z = pickle.load(open(os.path.join(W, f'nomi_{L}.pkl'), 'rb')); E = T['ent'] + T['extra']; j = LG.index(L); PR = {p for v in N.PROP.values() for p in v}; R = []
    lp = {p: (NOMIP[p].split('|')[j] if p in NOMIP else Z['lab'].get(p, p)) for p in PR}
    fiume = re.compile(r'^(?:rio|fiume|fleuve|riviere) (.{4,})$|^(.{4,}) river$')      # «rio Danúbio» si chiama anche «Danúbio»
    for i, q in enumerate(T['ent']):
        kk = dict(Z['k'][q])
        for k in list(kk):
            m = fiume.match(k)
            if m and 'P2043' in T['fatti'][q]: kk.setdefault(m[1] or m[2], 1)
        for k, r in kk.items(): R.append((fnv(k), fnv('z|' + k) & 0xffff, i, r))
    R.sort(); testo = '\n'.join((Z['lab'].get(q) or '').replace('\n', ' ') for q in E).encode()
    b = testa({'n': len(R), 'testo': len(testo), 'prop': lp, 'vuote': sorted(S.vuote_domanda(L)), 'note': json.load(open(os.path.join(V, f'note_{L}.json')))}) + allinea([np.array([x[0] for x in R], '<u4'), np.array([x[2] | x[3] << 31 for x in R], '<u4'), np.array([x[1] for x in R], '<u2')]) + testo; scrivi(os.path.join(cart, f'nomi_{L}.bin.gz'), b); print(L, len(R), os.path.getsize(os.path.join(cart, f'nomi_{L}.bin.gz')) / 1e6, 'MB', flush=True)
def intenti(cart):
    z = np.load(os.path.join(V, 'intenti.npz')); import classifica as C; p = os.path.join(QUI, '..', 'risultati', 'taratura_fatti.json'); P = json.load(open(p)) if os.path.exists(p) else {'soglia': .5, 'len': .3, 'noto': .15, 'alias': .3, 'ign': .5, 'rel': .3}
    scrivi(os.path.join(cart, 'intenti.bin.gz'), testa({'D': C.D, 'classi': C.CL, 'prop': N.PROP, 'sc': float(z['sc']), 'solo_articolo': sorted(N.SOLO_ARTICOLO), 'pesi': P, 'b': [float(x) for x in z['b']]}) + z['W'].tobytes()); print('intenti ok')
if __name__ == '__main__':
    c = sys.argv[1]; cosa = sys.argv[2:] or ['fatti', 'nomi', 'intenti']; os.makedirs(c, exist_ok=True)
    if 'fatti' in cosa: fatti(c)
    if 'nomi' in cosa:
        with mp.get_context('fork').Pool(3) as p: p.map(nomi, [(L, c) for L in LG], chunksize=1)
    if 'intenti' in cosa: intenti(c)
