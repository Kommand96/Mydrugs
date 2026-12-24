# Domande umane di StackExchange: scelta (24.000, metà scienze) e traduzione locale con OPUS-MT. Uso: python3 traduci_scambi.py scegli | it es fr de nl pt
import os, sys, re, json, gzip, glob, random, hashlib, time
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', '..', 'sft', 'strumenti'))
V = os.environ.get('JOI_VITAE', '/home/user/vitae'); N = int(os.environ.get('JOI_N', 24000))
FR = re.compile(r'(?<=[.!?])\s+(?=[A-Z0-9"“(])')
FANTASIA = re.compile(r'zombie|star wars|star trek|marvel|dragon|wizard|jedi|pok[eé]mon|skyrim|fallout|batman|superman|hogwarts|harry potter|tolkien|\bRPG\b|\bXbox\b|\bPS[345]\b|steam\b|\bepisode\b|\bmovie\b|\bfilm\b|\bnovel\b|character|\bDC\b|anime|manga|\bseason\b|gandalf|naruto', re.I)
def risposta(a):
    a = re.sub(r'https?://\S+|\[\d+\]|^\s*(TL;?DR:?|Great question[.!]?|Yes[,.]? |No[,.]? )', ' ', a); a = re.sub(r'\s+', ' ', a).strip(); f = FR.split(a); o = ''
    for x in f:
        if len(o) + len(x) > 330: break
        if '$' in x or '\\' in x: continue
        o += (' ' if o else '') + x
    return o
def scegli():
    D = {}
    for p in sorted(glob.glob(os.path.join(V, 'wiki', 'se_*.jsonl.gz'))):
        for l in gzip.open(p, 'rt'):
            d = json.loads(l)
            if FANTASIA.search(d['q'] + ' ' + d['a'][:500]) or '$' in d['q'] or '\\' in d['q'] or len(d['q']) > 130: continue
            r = risposta(d['a'])
            if len(r) < 80: continue
            D[d['q']] = {'q': d['q'], 'r': r, 'd': d['d'], 'v': d['v'] / len(d['q'].split())}
    L = sorted(D.values(), key=lambda d: (-d['v'], d['q'])); S = [d for d in L if d['d'] not in ('matematica', 'informatica', 'linguistica')]; A = [d for d in L if d['d'] in ('matematica', 'informatica', 'linguistica')]
    m = min(len(S), int(N * 0.65)); R = S[:m] + A[:N - m]; random.Random(657).shuffle(R)
    for d in R:
        h = int(hashlib.sha1(d['q'].encode()).hexdigest(), 16) % 100; d['p'] = 'test' if h < 6 else 'val' if h < 12 else 'train'
    json.dump(R, gzip.open(os.path.join(V, 'scambi_en.json.gz'), 'wt'), ensure_ascii=False); print('unici', len(D), 'scienze', len(S), 'scelti', len(R))
def traduci(L):
    from traduci import Traduttore; from traduci_corpus import ritocca
    R = json.load(gzip.open(os.path.join(V, 'scambi_en.json.gz'), 'rt'))[:int(os.environ.get('JOI_NT', 10000))]; T = Traduttore(L); dest = os.path.join(V, f'scambi_{L}.jsonl'); n0 = sum(1 for _ in open(dest)) if os.path.exists(dest) else 0; t0 = time.time()
    with open(dest, 'a') as o:
        for b in range(n0, len(R), 2000):
            pz = []
            for i, d in enumerate(R[b:b + 2000]): pz.append((i, 'q', d['q'])); pz += [(i, 'r', x) for x in FR.split(d['r'])]
            pz.sort(key=lambda x: len(x[2])); tr = T.traduci([x[2] for x in pz]); U = [{} for _ in R[b:b + 2000]]
            idx = {}
            for (i, k, s), t in zip(pz, tr): idx[(i, k, s)] = ritocca(L, t)
            for i, d in enumerate(R[b:b + 2000]): o.write(json.dumps({'q': idx[(i, 'q', d['q'])], 'r': ' '.join(idx[(i, 'r', x)] for x in FR.split(d['r'])), 'd': d['d'], 'p': d['p']}, ensure_ascii=False) + '\n')
            o.flush(); print(L, b + 2000, round(time.time() - t0), 's', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'scegli': scegli()
    else: [traduci(L) for L in sys.argv[1:]]
