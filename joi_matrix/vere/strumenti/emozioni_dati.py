# GoEmotions (Apache 2.0): 27 emozioni e «neutro». Prepara i testi inglesi e li traduce in locale con OPUS-MT. GPL-3.0. Uso: python3 emozioni_dati.py prepara | it es fr de nl pt
import os, sys, re, json, html, random, time
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(QUI, '..', '..', 'sft', 'strumenti'))
V = os.environ.get('JOI_VERE', '/home/user/vere'); G = os.path.join(V, 'go')
CLASSI = 'admiration amusement anger annoyance approval caring confusion curiosity desire disappointment disapproval disgust embarrassment excitement fear gratitude grief joy love nervousness optimism pride realization relief remorse sadness surprise neutral'.split()
NOMI = 'Alex Sam Chris Robin Max Kim Lee Andrea Nicola Toni'.split()
def pulisci(t, g):
    t = html.unescape(t).replace('\u2019', "'"); n = g.choice(NOMI); t = re.sub(r'\[NAME\]', n, t); t = re.sub(r'\[RELIGION\]', 'religion', t); t = re.sub(r'\br/|/s\b|\*+|https?://\S+', '', t); return re.sub(r'\s+', ' ', t).strip()
def prepara():
    import pyarrow.parquet as pq; g = random.Random(658); n = {}
    with open(os.path.join(G, 'en.jsonl'), 'w') as o:
        for p in ('train', 'validation', 'test'):
            for r in pq.read_table(os.path.join(G, p + '.parquet')).to_pylist():
                t = pulisci(r['text'], g)
                if t: o.write(json.dumps({'p': p, 't': t, 'e': r['labels']}, ensure_ascii=False) + '\n'); n[p] = n.get(p, 0) + 1
    print(n)
def traduci(L):
    from traduci import Traduttore; from traduci_corpus import ritocca
    R = [json.loads(l) for l in open(os.path.join(G, 'en.jsonl'))]; R = [r for r in R if r['p'] != 'train'] + [r for r in R if r['p'] == 'train']; T = Traduttore(L); dest = os.path.join(G, f'{L}.jsonl'); n0 = sum(1 for _ in open(dest)) if os.path.exists(dest) else 0; t0 = time.time()
    with open(dest, 'a') as o:
        for b in range(n0, len(R), 4000):
            x = R[b:b + 4000]; i = sorted(range(len(x)), key=lambda k: len(x[k]['t'])); tr = T.traduci([x[k]['t'] for k in i]); y = [None] * len(x)
            for k, t in zip(i, tr): y[k] = ritocca(L, t)
            for r, t in zip(x, y): o.write(json.dumps({'p': r['p'], 't': t, 'e': r['e']}, ensure_ascii=False) + '\n')
            o.flush(); print(L, b + len(x), round(time.time() - t0), 's', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'prepara': prepara()
    else: [traduci(L) for L in sys.argv[1:]]
