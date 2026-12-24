# Cancello della 6.5.7: la frase chiede un sapere o è conversazione? Regressione logistica sulle stesse caratteristiche hash (2^18), sette lingue insieme.
# Sì = domande native sugli articoli e domande umane di StackExchange (parte di addestramento). No = frasi con «?» delle conversazioni della 6.5.5 (parte di addestramento), tradotte.
# Uso: python3 cancello.py  -> cancello.npz, risultati/cancello.json (soglia scelta su validazione e domande di sviluppo)
import os, sys, json, gzip, pickle, random, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import dati_sapere as S
H = '/home/user/hannah/sft'
def righe(tt):
    F = [S.caratteristiche(t) for t in tt]; n = np.array([len(f) for f in F]); return np.concatenate([np.asarray(f, np.int64) % S.D for f in F]).astype(np.int32), np.repeat(np.arange(len(F), dtype=np.int32), n), np.repeat(1 / np.sqrt(np.maximum(n, 1)), n).astype(np.float32)
def lingua(L):
    g = random.Random(6571); P = pickle.load(open(os.path.join(S.V, f'pronti_{L}.pkl'), 'rb'))
    R = json.load(gzip.open(os.path.join(S.V, 'scambi_en.json.gz'), 'rt')) if L == 'en' else [json.loads(l) for l in open(os.path.join(S.V, f'scambi_{L}.jsonl'))]
    tr = None if L == 'en' else {json.loads(l)['en']: json.loads(l)['t'] for l in open(os.path.join(H, f'traduzioni_{L}.jsonl'))}; C = {'train': {}, 'val': {}}
    for l in open(os.path.join(H, 'conversazioni.jsonl')):
        c = json.loads(l)
        if c['split'] in C:
            for r, t in c['turni']:
                t = t if tr is None else tr.get(t)
                if r == 'u' and t and '?' in t and len(t) < 160: C[c['split']][t] = 1
    si = [x[0] for x in P['tr'] if x[2] != 'corpo']; g.shuffle(si); no = list(C['train']); g.shuffle(no); um = [d['q'] for d in R if d['p'] == 'train']; si = si[:12000] + um[:10000]; no = no[:22000]
    # nella conversazione conta anche la sola domanda finale
    no += [x.split('. ')[-1].split('! ')[-1] for x in no if '. ' in x or '! ' in x]
    va = [x[0] for x in P['va'] if x[2] != 'corpo'][:600], [d['q'] for d in R if d['p'] == 'val'][:600], [x for x in C['val'] if x.strip().endswith('?')][:600]; print(L, len(si), len(no), [len(x) for x in va], flush=True)
    return L, righe(si + no), np.r_[np.ones(len(si)), np.zeros(len(no))].astype(np.float32), [righe(x) for x in va]
def main():
    with mp.get_context('fork').Pool(2) as p: R = p.map(lingua, S.LINGUE, chunksize=1)
    # Adam, un passo per lingua a turno: in memoria una lingua per volta
    f = lambda j, i, x, n: np.bincount(i, W[j] * x, n) + b; W = np.zeros(S.D, np.float32); b = 0.; m = np.zeros_like(W); v = np.zeros_like(W); mb = vb = 0.; t = 0
    for ep in range(40):
        es = []
        for _, (j, i, x), y, _ in R:
            t += 1; n = len(y); w = np.where(y > 0, .5 / y.sum(), .5 / (1 - y).sum()); p = 1 / (1 + np.exp(-f(j, i, x, n))); es.append(((p > .5) == (y > .5)).mean()); e = ((p - y) * w).astype(np.float32); G = (np.bincount(j, e[i] * x, S.D) + 3e-7 * W).astype(np.float32); gb = e.sum()
            m = .9 * m + .1 * G; v = .99 * v + .01 * G * G; mb = .9 * mb + .1 * gb; vb = .99 * vb + .01 * gb * gb; W -= (.05 * (m / (1 - .9 ** t)) / (np.sqrt(v / (1 - .99 ** t)) + 1e-9)).astype(np.float32); b -= .05 * (mb / (1 - .9 ** t)) / (np.sqrt(vb / (1 - .99 ** t)) + 1e-9)
        if ep % 10 == 9: print('giro', ep + 1, 'esattezza', round(float(np.mean(es)), 4), flush=True)
    sc = np.abs(W).max() / 127; Wq = np.clip(np.round(W / sc), -127, 127).astype(np.int8); W = Wq.astype(np.float32) * sc; D = json.load(open(os.path.join(QUI, '..', 'prove', 'sviluppo.json'))); z = {}
    for L, _, _, va in R:
        dv = righe([d['q'][L] for d in D]); z[L] = [f(*x, int(x[1].max()) + 1) for x in (*va, dv)]
    u = np.arange(-6, 6, .1); util = [np.mean([(z[L][3] >= s).mean() + .5 * (z[L][1] >= s).mean() + .5 * (z[L][0] >= s).mean() + 1.5 * (z[L][2] < s).mean() for L in z]) for s in u]; s = float(u[int(np.argmax(util))])
    r = {'soglia': s, 'validazione': {L: {k: round(float((a >= s).mean()), 3) for k, a in zip(('domande_sul_titolo', 'umane', 'conversazione_passa', 'sviluppo'), z[L])} for L in z}}
    print(json.dumps(r, indent=0)); json.dump(r, open(os.path.join(QUI, '..', 'risultati', 'cancello.json'), 'w'), indent=1); np.savez(os.path.join(S.V, 'cancello.npz'), W=Wq, sc=sc, b=b, s=s)
    for L in z: print(L, 'sviluppo bocciate', [D[i]['q'][L] for i in np.where(z[L][3] < s)[0]])
if __name__ == '__main__': main()
