# Domande umane -> articolo della banca che contiene la risposta (supervisione a distanza): MKQA (CC BY-SA 3.0) e Mintaka (CC BY 4.0). GPL-3.0.
# Positivo: articolo il cui titolo (o un altro nome dell'entità su Wikidata) sta nella domanda E il cui testo contiene la risposta; oppure articolo della risposta che contiene quasi tutte le parole piene della domanda.
# Uso: python3 umane_dati.py  -> vere/umane.pkl  {L: [(domanda, indice articolo, parte, fonte, via)]}
import os, sys, json, gzip, re, pickle, collections, multiprocessing as mp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sft', 'strumenti'), os.path.join(QUI, '..', '..', 'sapere', 'strumenti')]
from caratteristiche import gettoni
import dati_sapere as S, domande_vere as Q
V, W, LG = Q.V, Q.W, Q.LG
def lingua(L):
    B = S.banca(L); bq = json.load(open(os.path.join(W, 'banca_q.json')))[L]; Z = pickle.load(open(os.path.join(W, f'nomi_{L}.pkl'), 'rb')); vu = S.vuote_domanda(L); q2b = {}; noto = json.load(open(os.path.join(W, 'noto.json')))
    for i, b in enumerate(B):
        q = bq.get(b['t']) if isinstance(bq, dict) else bq[i]
        if q: q2b.setdefault(q, i)
    testi = {}; nomi = collections.defaultdict(list)
    for q, i in q2b.items():
        for k, r in (Z['k'].get(q) or {' '.join(gettoni(S.Q.PAR.sub('', B[i]['t']))): 0}).items():
            if k and k not in vu: nomi[k].append((r, i, noto.get(q, 0)))
    def testo(i):
        if i not in testi: testi[i] = ' ' + ' '.join(gettoni(B[i]['t'] + ' . ' + ' '.join(x[1] for x in B[i]['f']))) + ' '
        return testi[i]
    o, c = [], collections.Counter()
    for l in open(os.path.join(V, 'legate.jsonl')):
        d = json.loads(l); t = d['q'].get(L)
        if not t: continue
        g = gettoni(t)[:40]; c[d['f'], 'viste'] += 1; vals = []; rq = []
        for r in d['ris']:
            if r[1] is None: continue
            if r[0] == 'entity': rq.append(r[1]); n = Z['lab'].get(r[1]); vals += [n] if n else []
            elif r[0] == 'date': vals.append(str(r[1])[:4])
            elif r[0] in ('number', 'number_with_unit', 'numerical'): vals.append(re.sub(r'\.0+$', '', str(r[1]).split()[0]))
        vv = {' '.join(gettoni(v)) for v in vals if v}; vv = {v for v in vv if (len(v) >= 3 if v.isdigit() else len(v) > 2)}      # i numeri piccoli si trovano ovunque
        if not vv: continue
        cand = set()
        for n in range(min(8, len(g)), 0, -1):
            for i in range(len(g) - n + 1):
                w = nomi.get(' '.join(g[i:i + n]), []); m = max([x[2] for x in w], default=0)
                for r, a, z in w:
                    if z >= .6 * m and z >= 15: cand.add((n - .5 * r + .01 * z, a))      # l'omonimo più noto
        piene = {x for x in g if x not in vu and len(x) > 2}; ok = [(p + .3 * sum(f' {x} ' in testo(a) for x in piene), a) for p, a in cand if any(f' {v} ' in testo(a) for v in vv)]
        if ok: o.append((t, max(ok)[1], d['p'], d['f'], 'tema')); c[d['f'], 'tema'] += 1; continue
        for q in rq:
            a = q2b.get(q)
            if a is not None and len(piene) >= 2 and sum(f' {x} ' in testo(a) for x in piene) >= .67 * len(piene): o.append((t, a, d['p'], d['f'], 'risposta')); c[d['f'], 'risposta'] += 1; break
    print(L, len(o), dict(collections.Counter((x[2], x[3]) for x in o)), dict(c), [(x[0], B[x[1]]['t'], x[4]) for x in o[7::max(1, len(o) // 9)]][:9], flush=True); return L, o
if __name__ == '__main__':
    with mp.get_context('fork').Pool(2) as p: pickle.dump(dict(p.map(lingua, LG, chunksize=1)), open(os.path.join(V, 'umane.pkl'), 'wb'))
