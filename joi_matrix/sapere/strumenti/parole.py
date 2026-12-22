# «Come si dice X in …»: tavola delle traduzioni dai sinonimi fra lingue di ConceptNet, con accenti e maiuscole tedesche. -> parole_<lingua>.json.gz {parola: {lingua: [fino a 3]}}
# punteggio = peso dell'arco + vicini in comune nelle altre lingue (triangolazione) + frequenza nella lingua d'arrivo; niente forme flesse
import os, sys, json, gzip, pickle, collections, math, re
V = os.environ.get('JOI_VITAE', '/home/user/vitae'); LL = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', '..', 'sft', 'strumenti'))
from caratteristiche import gettoni
def main():
    _, syn, forma = pickle.load(open(os.path.join(V, 'concetti.pkl'), 'rb')); voc = pickle.load(open(os.path.join(V, 'vocabolario.pkl'), 'rb')); ch = lambda t: ' '.join(gettoni(t.replace('_', ' ')))
    maiu = collections.Counter()
    for l in gzip.open(os.path.join(V, 'articoli_de.jsonl.gz'), 'rt'):
        for _, ff in json.loads(l)['s']:
            for f in ff: maiu.update(re.findall(r'(?<=[a-zäöüß,] )[A-Za-zÄÖÜäöüß]+', f))
    def bello(y):
        t = re.sub(r"(['’]) ", r'\1', y[3:].replace('_', ' '))
        if y[:3] == 'de/': t = ' '.join(w[0].upper() + w[1:] if maiu[w[0].upper() + w[1:]] > maiu[w] else w for w in t.split(' '))
        return t
    fr = {}
    def f(y):
        if y not in fr: k = ch(y[3:]).split(' '); fr[y] = min((voc[y[:2]][w] for w in k), default=0)
        return fr[y]
    for L in LL:
        T = {}
        for x, N in syn.items():
            if x[:3] != L + '/' or f(x) < 3 or len(ch(x[3:]).split(' ')) > 3: continue
            pr = {}
            for A in LL:
                if A == L: continue
                C = [(w + .35 * min(6, len(set(N) & set(syn.get(y, ())))) + .5 * math.log10(1 + f(y)) - (1.2 if y in forma else 0), y) for y, w in N.items() if y[:3] == A + '/' and not y.endswith('_translations')]
                C = [c for c in sorted(C, reverse=True) if c[0] > 1.2][:3]
                if C: pr[A] = [bello(y) for s, y in C if s > C[0][0] - 1.5]
            k = ch(x[3:])
            if pr and (k not in T or len(pr) > len(T[k])): T[k] = pr
        json.dump(T, gzip.open(os.path.join(V, f'parole_{L}.json.gz'), 'wt', compresslevel=9), ensure_ascii=False, separators=(',', ':')); print(L, len(T), os.path.getsize(os.path.join(V, f'parole_{L}.json.gz')), flush=True)
        if L == 'it': print({w: T.get(w) for w in ('cane', 'farfalla', 'malattia', 'amore', 'cuore', 'albero', 'grazie', 'felice', 'mal di testa')})
        if L == 'en': print({w: T.get(w) for w in ('headache', 'friend', 'tree', 'to love', 'run', 'house', 'beautiful', 'gravity')})
if __name__ == '__main__': main()
