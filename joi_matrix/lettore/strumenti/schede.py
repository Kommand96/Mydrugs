# Schede: i fatti di Wikidata (CC0) di un'entità scritti come brevi righe inglesi, che il lettore legge come un brano qualunque. GPL-3.0.
# Ogni valore ricorda da quale fatto viene: la risposta torna così nella lingua della domanda con il nome giusto.
import os, sys, re, json, pickle, glob, collections, datetime
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); V = os.environ.get('JOI_V659', '/home/user/v659'); W = '/home/user/vere/wd'
MESI = 'January February March April May June July August September October November December'.split()
# nomi di relazione più vicini a come si chiede
NOMI = {161: 'cast', 569: 'born', 570: 'died', 19: 'place of birth', 20: 'place of death', 31: 'is a', 57: 'director', 50: 'author', 86: 'composer', 175: 'performer', 577: 'published', 571: 'founded or created', 17: 'country', 131: 'located in', 36: 'capital', 1376: 'capital of', 1082: 'population', 2046: 'area', 2044: 'elevation above sea level', 2048: 'height', 47: 'borders', 26: 'spouse', 40: 'children', 22: 'father', 25: 'mother', 3373: 'siblings', 166: 'awards won', 1411: 'nominated for', 54: 'teams played for', 39: 'offices held', 69: 'educated at', 527: 'parts or members', 463: 'member of', 179: 'part of the series', 674: 'characters', 6: 'head of government', 35: 'head of state', 509: 'cause of death', 106: 'occupation', 27: 'citizenship', 495: 'country of origin', 585: 'date', 580: 'start', 582: 'end', 1346: 'winner', 112: 'founder', 127: 'owned by', 800: 'notable works', 136: 'genre', 176: 'manufacturer', 178: 'developer', 61: 'discovered or invented by', 575: 'discovered or invented in', 710: 'participants', 1923: 'participating teams', 276: 'location', 488: 'chairperson', 169: 'chief executive', 2067: 'mass', 1113: 'number of episodes', 2437: 'number of seasons', 840: 'set in', 915: 'filmed in', 144: 'based on', 551: 'residence', 551: 'residence', 451: 'partner', 1619: 'opened', 38: 'currency', 37: 'official language', 30: 'continent', 85: 'anthem', 410: 'rank', 607: 'wars', 413: 'position played', 641: 'sport', 118: 'league', 286: 'coach', 115: 'home venue', 102: 'party', 140: 'religion', 172: 'ethnic group', 1477: 'birth name', 742: 'pseudonym', 1449: 'nickname', 138: 'named after', 610: 'highest point', 186: 'made of', 403: 'flows into', 1365: 'preceded by', 1366: 'followed by', 155: 'follows', 156: 'followed by', 170: 'creator', 84: 'architect', 8345: 'franchise', 1441: 'appears in', 162: 'producer', 58: 'screenwriter', 264: 'record label', 272: 'production company', 749: 'parent company', 355: 'subsidiaries', 159: 'headquarters', 123: 'publisher', 400: 'platforms', 407: 'language', 364: 'original language', 2142: 'box office', 2130: 'cost', 119: 'burial place', 1303: 'instruments', 101: 'field of work', 737: 'influenced by', 828: 'cause', 361: 'part of', 706: 'located on', 200: 'inflows', 201: 'outflows', 205: 'countries in the basin', 4552: 'mountain range', 541: 'office contested', 991: 'elected', 726: 'candidates', 793: 'key events', 1196: 'manner of death', 2101: 'melting point', 2102: 'boiling point', 1086: 'atomic number', 246: 'chemical symbol', 274: 'chemical formula', 225: 'scientific name', 2043: 'length', 4511: 'depth', 2049: 'width', 2250: 'life expectancy', 1181: 'numeric value', 474: 'calling code'}
INV = {161: 'acted in', 57: 'directed', 50: 'wrote', 86: 'composed the music of', 175: 'performed', 179: 'works in the series', 170: 'created', 131: 'places located here', 17: 'located in this country', 19: 'people born here', 20: 'people who died here', 36: 'capital of', 54: 'players', 39: 'held by', 166: 'won by', 1411: 'nominees', 69: 'alumni', 463: 'members', 674: 'works with this character', 112: 'founded', 127: 'owns', 61: 'discovered or invented', 138: 'named after it', 22: 'children', 25: 'children', 176: 'made', 178: 'developed', 1346: 'won', 607: 'people who fought', 710: 'took part in', 1923: 'took part in', 136: 'works of this genre', 31: 'examples', 527: 'part of', 361: 'parts', 84: 'designed', 162: 'produced', 58: 'wrote the screenplay of', 264: 'artists', 840: 'works set here', 915: 'filmed here', 144: 'adaptations', 495: 'made in this country', 27: 'citizens', 276: 'held or located here', 8345: 'works in the franchise', 115: 'home of', 118: 'teams or players in the league', 286: 'coached', 6: 'head of government of', 35: 'head of state of', 509: 'people who died of it', 102: 'party members', 140: 'followers', 106: 'people with this occupation', 413: 'players in this position', 641: 'about this sport', 1441: 'characters', 4969: 'derived from', 101: 'worked in the field', 1303: 'musicians', 186: 'made from it', 38: 'used in', 37: 'official language in', 47: 'borders', 40: 'parent', 26: 'spouse', 3373: 'siblings', 451: 'partner', 1344: 'participants', 1366: 'preceded by', 1365: 'followed by', 155: 'followed by', 156: 'preceded by', 159: 'organizations based here', 551: 'residents', 780: 'symptom of', 541: 'elections', 991: 'elections won', 403: 'tributaries', 123: 'published', 272: 'productions', 749: 'subsidiaries', 737: 'influenced', 30: 'on this continent'}
FUORI = {2561, 1705, 1448, 1549, 2521, 676, 734, 449, 406, 2295, 1716, 1435, 131, 1538}      # nomi, codici e cose che nessuno chiede così
LUNGHI = {39: 48, 179: 40, 57: 40, 50: 40, 175: 40, 161: 40, 6: 40, 35: 40, 1346: 30, 463: 40, 361: 40, 8345: 30, 1441: 40, 674: 30, 86: 30, 170: 30, 31: 40, 166: 40, 17: 30, 131: 30, 54: 30, 118: 40, 527: 30}
DATA_DI = (577, 585, 580, 571, 1619, 569)
class Grafo:
    def __init__(s):
        z = np.load(os.path.join(V, 'grafo.npz')); s.s, s.p, s.k, s.x, s.a, s.b, s.n, s.o = (z[c] for c in 's p k x a b n o'.split()); s.t = pickle.load(open(os.path.join(V, 'grafo_testi.pkl'), 'rb'))
        s.u, i = np.unique(s.s, return_index=True); s.off = np.append(i, len(s.s)); e = np.flatnonzero(s.k == 0); o = np.lexsort((s.p[e], s.x[e])); s.ri = e[o]; s.rx = s.x[s.ri]
        s.noto = np.load(os.path.join(V, 'noto.npy')); s.lab = s.L = None; d = np.isin(s.p, DATA_DI) & (s.k == 2); s.anno = {}
        r = {p: i for i, p in enumerate(DATA_DI)}
        for i in np.flatnonzero(d):
            q = int(s.s[i]); y = s.t[s.x[i]][1]; c = r[int(s.p[i])]
            if q not in s.anno or s.anno[q][0] > c: s.anno[q] = (c, y)
        s.anno = {q: y for q, (_, y) in s.anno.items()}
    def etichette(s, L='en'):
        s.lab = pickle.load(open(os.path.join(V, f'etichette_{L}.pkl'), 'rb')); return s
    def nota(s, q): return int(s.noto[q]) if q < len(s.noto) else 0
    def fatti(s, q):
        i = np.searchsorted(s.u, q)
        return range(s.off[i], s.off[i + 1]) if i < len(s.u) and s.u[i] == q else range(0)
    def inversi(s, q):
        a, b = np.searchsorted(s.rx, [q, q + 1]); return s.ri[a:b]
    def valore(s, i, p=None):
        """testo inglese del valore del fatto i"""
        k, x = s.k[i], int(s.x[i])
        if k == 0: return s.lab.get(x)
        v = s.t[x]
        if k == 3: return v
        if k == 2:
            _, y, m, g, pr = v; bc = ' BC' if y < 0 else ''; y = abs(y)
            if pr >= 11 and g and m: return f'{g} {MESI[m - 1]} {y}{bc}'
            if pr == 10 and m: return f'{MESI[m - 1]} {y}{bc}'
            if pr == 7: return f'{-(-y // 100)}th century{bc}'
            if pr == 8: return f'{y // 10 * 10}s{bc}'
            return f'{y}{bc}'
        n, u = v[1], v[2]; return (f'{n:,.0f}' if abs(n) >= 1000 or n == int(n) else f'{n:g}') + (' ' + (s.lab.get(u) or '') if u else '')
    def coda(s, i):
        a, b, o, n = int(s.a[i]), int(s.b[i]), int(s.o[i]), int(s.n[i]); c = []
        if o in (1, 3, 5): t = s.lab.get(n)
        elif o in (2, 4): t = s.t[n]
        else: t = None
        if t: c.append({1: 'as ', 2: 'as ', 3: 'for ', 4: 'no. ', 5: 'of '}[o] + str(t))
        if a > -32768 or b > -32768: c.append(f'{a}' if a == b or b <= -32768 and s.p[i] in (166, 1411, 1346) else f"{a if a > -32768 else ''}–{b if b > -32768 else ''}")
        return ' (' + ', '.join(c) + ')' if c else ''
    def righe(s, q, tetto=14):
        """[(relazione con segno, testo, [(inizio, fine, fatto)])]: le righe della scheda di q; relazione negativa = letta al contrario"""
        o = []; per = collections.OrderedDict()
        for i in s.fatti(q):
            p = int(s.p[i])
            if p not in FUORI: per.setdefault(p, []).append(i)
        for p, ii in per.items():
            t = (NOMI.get(p) or s.lab.get(-p) or str(p)) + ': '; sp = []
            for i in ii:
                v = s.valore(i)
                if not v: continue
                if sp: t += ', '
                a = len(t); t += v; sp.append((a, len(t), int(i))); t += s.coda(i)
                if len(t) > 480: break
            if sp: o.append((p, t, sp))
        if 569 in per:                                                    # età: si calcola
            g = lambda p: next((s.t[s.x[i]] for i in per.get(p, []) if s.k[i] == 2), None); n, m = g(569), g(570)
            if n and (m or n[1] > 1905):
                f = m or ('t', *(lambda d: (d.year, d.month, d.day))(datetime.date.today()), 11); e = f[1] - n[1] - ((f[2], f[3]) < (n[2], n[3])); t = 'age at death: ' if m else 'age: '
                if 0 <= e < 125: o.append((9569, t + str(e), [(len(t), len(t) + len(str(e)), -e - 1)]))
        r = collections.defaultdict(list); inv = s.inversi(q)
        for i in inv[:60000]: r[int(s.p[i])].append(int(i))
        for p, ii in r.items():
            if p in FUORI and p != 131 or p in (26, 3373, 451) and p in per or p in (22, 25) and 40 in per or p == 40 and (22 in per or 25 in per): continue
            z = s.s[ii]; tot = len(ii); ii = [ii[j] for j in np.argsort(-s.noto[np.minimum(z, len(s.noto) - 1)], kind='stable')[:LUNGHI.get(p, tetto)]]; ii.sort(key=lambda i: s.anno.get(int(s.s[i]), 9999)); no = INV.get(p) or (NOMI.get(p) or s.lab.get(-p) or str(p)) + ' of'; t = no + ': '; sp = []; vis = set()
            def chiudi():
                if sp: o.append((-p, t + (f' … ({tot} in all)' if tot > len(ii) else ''), sp))
            for i in ii:
                q2 = int(s.s[i]); v = s.lab.get(q2)
                if not v or q2 in vis: continue
                vis.add(q2)
                if len(t) > 540: chiudi(); t = no + ' (continued): '; sp = []
                if sp: t += ', '
                a = len(t); t += v; sp.append((a, len(t), int(i))); y = s.anno.get(q2); c = s.coda(i) if p in (161, 39, 54, 166, 1411, 6, 35) else ''; t += c or (f' ({y})' if y is not None and p not in (131, 17, 31, 47) else '')
            chiudi()
        return o
if __name__ == '__main__':
    G = Grafo().etichette()
    for q in map(int, sys.argv[1:] or ['61448040', '495980', '8337']):
        print('==', G.lab.get(q), G.nota(q))
        for p, t, sp in G.righe(q): print('  ', p, t[:260], len(sp))
