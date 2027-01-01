# Controllo indipendente della traduzione: ogni risposta candidata alla banca, tradotta nella lingua L, viene
# ritradotta in inglese con un modello DIVERSO (OPUS-MT L->en) e confrontata con l'originale con chrF
# (F-score sui n-grammi di caratteri 1..6, beta=2, minuscole). Uscita: ritraduzioni_L.jsonl {en, t, bt, chrf}
# Uso: python3 ritraduci.py it es fr de nl pt
import json, os, sys, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from traduci import Traduttore
from traduci_corpus import proposizioni, separa_emoji, ritocca
import esporta as X

SFT = os.path.join(os.environ.get('JOI_HANNAH', '/home/user/hannah'), 'sft')

def chrf(hyp, ref, nmax=6, beta=2.0):
    hyp = ' '.join(hyp.lower().split()); ref = ' '.join(ref.lower().split())
    P = R = 0.0; k = 0
    for n in range(1, nmax + 1):
        h = collections.Counter(hyp[i:i + n] for i in range(len(hyp) - n + 1))
        r = collections.Counter(ref[i:i + n] for i in range(len(ref) - n + 1))
        if not h or not r: continue
        m = sum((h & r).values()); P += m / sum(h.values()); R += m / sum(r.values()); k += 1
    if not k: return 0.0
    P /= k; R /= k
    return 0.0 if P + R == 0 else (1 + beta ** 2) * P * R / (beta ** 2 * P + R)

def main():
    conv = [json.loads(l) for l in open(os.path.join(SFT, 'conversazioni.jsonl'))]
    risposte = []; visti = set()
    for c in conv:
        for r, t in c['turni']:
            if r == 'a' and t not in visti: visti.add(t); risposte.append(t)
    vmin = X.vocabolario_minuscolo(t for c in conv for _, t in c['turni'])
    risposte = [t for t in risposte if X.idonea(t, vmin)]
    print('risposte candidate', len(risposte), flush=True)
    for L in sys.argv[1:]:
        tr = {}
        for l in open(os.path.join(SFT, f'traduzioni_{L}.jsonl')):
            d = json.loads(l); tr[d['en']] = ritocca(L, d['t'])
        dest = os.path.join(SFT, f'ritraduzioni_{L}.jsonl')
        fatte = set(json.loads(l)['en'] for l in open(dest)) if os.path.exists(dest) else set()
        resto = [t for t in risposte if t in tr and t not in fatte]
        T = Traduttore(L, verso=f'{L}-en'); t0 = time.time(); out = open(dest, 'a')
        for b in range(0, len(resto), 2000):
            bl = resto[b:b + 2000]
            pezzi = [(i, separa_emoji(p)[0]) for i, en in enumerate(bl) for p in proposizioni(tr[en])]
            pezzi = [(i, p) for i, p in pezzi if p]
            o = sorted(range(len(pezzi)), key=lambda k: len(pezzi[k][1]))
            bt = T.traduci([pezzi[k][1] for k in o])
            unite = [[] for _ in bl]
            for k, x in zip(o, bt): unite[pezzi[k][0]].append((k, x))
            for en, u in zip(bl, unite):
                b_ = ' '.join(x for _, x in sorted(u))
                ref = separa_emoji(en)[0]
                out.write(json.dumps({'en': en, 't': tr[en], 'bt': b_, 'chrf': round(chrf(b_, ref), 4)}, ensure_ascii=False) + '\n')
            out.flush()
            n = b + len(bl); el = time.time() - t0
            print(f'{L} {n}/{len(resto)} {n/el:.1f}/s', flush=True)
        out.close()

if __name__ == '__main__':
    main()
