# Quanto ci si può fidare di una risposta del modulo dei fatti? Seconda versione: oltre ai suoi indizi e a ciò che dice la lettura, la domanda composta, un nome più lungo che contiene quello trovato, un'altra cosa nota con lo stesso nome, e se a confermare o a smentire è un brano di Wikipedia
# (le schede sono ancora Wikidata: una scheda che concorda non è una conferma). Regressione logistica. Anche il tipo di fatto conta (le date d'uscita e i luoghi sbagliano più delle nascite): entrano tutti i tipi con almeno 5 domande diverse, senza sceglierli a mano. GPL-3.0.
# Uso: python3 fiducia_fatti2.py <conferme.jsonl>… [--scrivi <uscita.json>]     conferme: uscita di prove/fatti_conferme.js
import sys, json, re, zlib, math, collections
import numpy as np
from fiducia_fatti import tara, fid, MOBILI
NOMI = ['prob', 'parole', 'noto', 'altro nome', 'ripiego', 'inspiegate', 'concorda', 'discorda', 'lettura contro', 'lettura a favore', 'composta', 'nome più lungo', 'confermata da brani', 'smentita da brani', 'omonimo']
MISURA, NUDO = re.compile(r'(\d[\d.,\s\u00a0\u202f]*?)[\s\u00a0\u202f]?(mm|cm|m|km|m²|km²|ha|g|kg|t|°C|K)\.?$'), re.compile(r'^\D{0,3}\d[\d.,\s]*$')
def indizi(r):       # uguale a indiziFatto in js/scelta659.js; un numero senza unità non è un'altezza: non smentisce
    u, g = r['u'], [x for x in r['g'] if not (MISURA.search(r['fatto']) and NUDO.match(x['t']))]; a = g[0] if g else None; c = a['a'] if a else 0; f = a['f'] if a else 0; vicina = .5 if c < 0 and any(x['a'] == 1 for x in g[:3]) else 0
    si = max([x['f'] for x in g if x['a'] == 1 and x['nb']] or [0]); no = max([x['f'] for x in g if x['a'] != 1 and x['nb']] or [0])
    return [math.log(u['prob'] + 1e-3), math.log1p(u['con']), u['no'] / 57, u['alias'], 1 if u['j'] else 0, 1 if u['ign'] else 0, 1 if c > 0 else vicina, 1 if c < 0 and not vicina else 0, f if c < 0 else 0, f if c > 0 else 0, r['co'], r['piu'], si, no, u['omo']]
FRENO, MINIMO = .1, 5
# «Quando è morto Alexander Hamilton?», chiave «duello»: chi chiede una data e trova una chiave senza una cifra ha una chiave difettosa, non una risposta sbagliata. Fuori dalla taratura (non dai conti delle prove)
QUANDO = re.compile(r'^\W*(?:quando|when|cuándo|cuando|quand|wann|wanneer|(?:in (?:che|quale|what|which|welchem|welk)|en (?:qué|que|quelle)|em que) (?:anno|year|año|ano|année|jahr|jaar))\b', re.I)
def difettosa(r): return bool(QUANDO.match(r['q'])) and not any(ch.isdigit() for t in (r['testi'] or []) + [str(x) for x in (r['numeri'] or [])] for ch in t)
# «How tall is Big Ben?», chiave 315: sono piedi, e i 96 metri del fatto sono giusti. Piedi, miglia, libbre, miglia quadrate, gradi Fahrenheit
VERSO = {'m': lambda x: x * 3.28084, 'km': lambda x: x * .621371, 'kg': lambda x: x * 2.20462, 'km²': lambda x: x * .386102, '°C': lambda x: x * 1.8 + 32, 'cm': lambda x: x / 2.54}
def altra_unita(r):
    m = MISURA.search(r['fatto']); K = [float(x) for x in (r.get('numeri') or []) if isinstance(x, (int, float))]
    if not m or not K or m[2] not in VERSO: return False
    t = re.sub(r'[\s\u00a0\u202f]', '', m[1]).strip('.,'); L = r['L']; t = t.replace(',', '') if L == 'en' else t.replace('.', '').replace(',', '.')
    try: v = VERSO[m[2]](float(t))
    except ValueError: return False
    return any(abs(v - k) <= .03 * abs(k) for k in K)
def media(p, y, w): return float((y * w).sum() / max(w.sum(), 1e-9))
if __name__ == '__main__':
    arg = sys.argv[1:]; dove = arg[arg.index('--scrivi') + 1] if '--scrivi' in arg else None; ff = [a for a in arg if a.endswith('.jsonl')]; vis = {}
    for f in ff:
        for l in open(f): r = json.loads(l); vis[r['ins'], r['id'], r['L']] = r
    R = [r for r in vis.values() if r['ok'] is not None]; print('righe', len(R), 'senza esito', len(vis) - len(R)); D = [r for r in R if r['ins'] != 'facili' and difettosa(r)]; print('chiavi difettose, fuori:', [(r['q'][:60], r['testi'][:1]) for r in D]); R = [r for r in R if r not in D]; U = [r for r in R if not r['ok'] and altra_unita(r)]; print('giusti in un\'altra unità di misura:', [(r['q'][:50], r['fatto'][-24:], r['numeri'][:1]) for r in U]); [r.update(ok=1) for r in U]; T = [r for r in R if r['ins'] != 'facili' and r['i'] not in MOBILI]; E = [r for r in R if r['ins'] == 'facili']
    per = collections.defaultdict(set); [per[r['i']].add(r['id']) for r in T]; TIPI = sorted((k for k, v in per.items() if len(v) >= MINIMO), key=lambda k: (-len(per[k]), k)); print('tipi', TIPI)
    riga_x = lambda r: indizi(r) + [float(r['i'] == k) for k in TIPI]
    X, y = np.array([riga_x(r) for r in T], float), np.array([r['ok'] for r in T], float); idq = [r['id'] for r in T]; n = collections.Counter(idq); w = np.array([1 / n[i] for i in idq]); print('domande', len(n), 'giuste', round(media(None, y, w), 3)); gr = np.array([zlib.crc32(i.encode()) % 10 for i in idq])
    def prova(col, l2=.02):
        p = np.zeros(len(T))
        for k in range(10): tr = gr != k; p[gr == k] = fid(tara(X[tr][:, col], y[tr], l2), X[gr == k][:, col])
        return p
    def riga(nome, p):
        o = []
        for s in (.6, .7, .75, .8, .85, .9): k = p >= s; o.append(f'≥{s}: {media(None, y[k], w[k]):.3f} ({w[k].sum() / w.sum():.0%})')
        q = np.argsort(-p); c = np.cumsum(w[q]); o.append('| i più sicuri: ' + ' '.join(f'{z:.0%} {media(None, y[q][c <= z * c[-1]], w[q][c <= z * c[-1]]):.3f}' for z in (.2, .3, .4, .5, .6, .7))); print(f'{nome:34}', ' '.join(o)); return p
    tutte = list(range(len(NOMI))); riga('indizi di prima', prova(tutte[:10])); riga('+ composta', prova(tutte[:11])); riga('+ composta e nome più lungo', prova(tutte[:12])); riga('+ brani', prova(tutte[:14])); [riga(f'tutti, freno {l2}', prova(tutte, l2)) for l2 in (.05, .1, .2, .3)]; riga('pochi', prova([0, 2, 5, 6, 7, 11, 12, 13, 14], FRENO)); p = riga('tutti e tipo di fatto', prova(list(range(X.shape[1])), FRENO))
    for ins in ('val', 'v1_test', 'p3', 'nq'): k = np.array([r['ins'] == ins for r in T]); print('  ', ins, 'domande', round(w[k].sum(), 1), ' '.join(f'≥{s}: {media(None, y[k & (p >= s)], w[k & (p >= s)]):.3f} ({(w[k & (p >= s)]).sum():.0f})' for s in (.7, .8, .85, .9)))
    P = tara(X, y, FRENO); print({a: round(float(b), 2) for a, b in zip(NOMI + TIPI, P[2])}); pe = fid(P, np.array([riga_x(r) for r in E], float)) if E else np.zeros(0); print('facili già viste', len(E), ' '.join(f'≥{t}: {np.mean(pe >= t):.2f}' for t in (.7, .75, .8, .85, .9)) if len(E) else '')
    for i in np.argsort(-p):
        if p[i] < .75: break
        if not y[i]: r = T[i]; print('   errore', round(float(p[i]), 2), r['ins'], r['L'], r['i'], 'co', r['co'], '|', r['q'][:80], '→', r['fatto'][:80], '| lettura', [(g['t'][:24], g['f'], g['nb'], g['ns']) for g in r['g'][:2]], '| chiave', (r['testi'] or [])[:2], (r['numeri'] or [])[:1])
    if dove: k = P[2][:-1] / P[1]; json.dump({'nomi': NOMI, 'w': [round(float(x), 6) for x in k[:len(NOMI)]], 'tipi': {a: round(float(x), 6) for a, x in zip(TIPI, k[len(NOMI):])}, 'b': round(float(P[2][-1] - (P[0] * k).sum()), 6)}, open(dove, 'w')); print('scritto', dove)
