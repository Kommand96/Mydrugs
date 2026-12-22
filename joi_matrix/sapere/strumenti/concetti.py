# ConceptNet per la comprensione: tabella «parola o espressione -> perni inglesi (concetti condivisi dalle sette lingue), ambito, sinonimi».
#   perni: per una parola straniera i sinonimi inglesi di ConceptNet, per l'inglese la parola stessa (forma base) e i suoi sinonimi forti
# Produce concetti_<lingua>.json.gz: {chiave: [[perni], ambito|null, [sinonimi nella stessa lingua]]}. Uso: python3 concetti.py
import os, sys, json, gzip, pickle, collections, re, unicodedata
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', '..', 'sft', 'strumenti'))
from caratteristiche import gettoni
V = os.environ.get('JOI_VITAE', '/home/user/vitae'); LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
def chiave(t): return ' '.join(gettoni(t.replace('_', ' ')))
def main():
    amb, syn, forma = pickle.load(open(os.path.join(V, 'concetti.pkl'), 'rb'))
    voc = pickle.load(open(os.path.join(V, 'vocabolario.pkl'), 'rb'))      # {lingua: Counter dei gettoni negli articoli}
    # frequenza inglese dei perni: un perno generico («thing») dice poco
    for L in LINGUE:
        vc = voc[L]; tab = {}; termini = set(); P0 = re.compile(r'\s*\([^)]*\)\s*$')
        tit = {chiave(P0.sub('', json.loads(l)['t'])) for l in gzip.open(os.path.join(V, f'articoli_{L}.jsonl.gz'), 'rt')}      # titoli della banca
        vic = lambda x: any(z[:3] == L + '/' and chiave(z[3:]) in tit for z in syn.get(x, ()))
        for x in list(syn) + list(forma) + list(amb):
            if x[:3] == L + '/': termini.add(x)
        for x in termini:
            k = chiave(x[3:]); w = k.split(' ')
            if not k or len(w) > 4 or len(k) < 3 or (any(vc[p] < 3 for p in w) and not (x in syn and vic(x))): continue       # parole rare: solo se portano a un articolo
            basi = [x] if x in syn or L == 'en' and x not in forma else []
            for y in dict.fromkeys(forma.get(x, ())):
                if y in syn or L == 'en': basi.append(y)
            basi = basi[:3]
            if not basi: continue
            P = collections.Counter(); S = collections.Counter()
            for i, y in enumerate(basi):
                pe = 1.0 if i == 0 else 0.7
                if L == 'en': P[chiave(y[3:])] += 3 * pe
                for z, q in syn.get(y, {}).items():
                    q = min(q, 3.0) * pe
                    if z[:3] == 'en/': P[chiave(z[3:])] += q * (0.5 if L == 'en' else 1)
                    if z[:3] == L + '/': S[chiave(z[3:])] += q
            a = amb.get(x) or next((amb[y] for y in basi if y in amb), None)
            per = [p for p, _ in P.most_common(4) if p][:3]; sin = [s for s, _ in S.most_common(9) if s and s != k][:6]
            if not per: continue
            lem = [z for z in dict.fromkeys(chiave(y[3:]) for y in forma.get(x, ()) if y[:3] == L + '/') if z and z != k][:3]
            v = [per, a[0] if a and a[1] >= 1.0 else None, sin] + ([lem] if lem else [])
            # due termini con la stessa chiave (accenti diversi): si tiene quello con più sinonimi
            if k not in tab or len(sin) > len(tab[k][2]): tab[k] = v
        json.dump(tab, gzip.open(os.path.join(V, f'concetti_{L}.json.gz'), 'wt', compresslevel=6), ensure_ascii=False, separators=(',', ':'))
        print(L, len(tab), 'con ambito', sum(v[1] is not None for v in tab.values()), 'espressioni', sum(' ' in k for k in tab), flush=True)
if __name__ == '__main__': main()
