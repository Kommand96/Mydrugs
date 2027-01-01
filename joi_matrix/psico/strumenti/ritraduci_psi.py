# Fase 6.5.6 — controllo della traduzione: ogni risposta idonea alla banca, tradotta in L, torna in inglese con un altro modello
# (OPUS-MT L->en) e si confronta con l'originale (chrF). Traduce anche le frasi di crisi dei dataset (prova indipendente).
# Uso: python3 ritraduci_psi.py it es fr de nl pt
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dati_psi as D, temi as T, informale as N
from traduci import Traduttore
from traduci_corpus import proposizioni, separa_emoji, ritocca
from ritraduci import chrf

def a_pezzi(tr, frasi):
    pz = [(i, separa_emoji(p)[0]) for i, f in enumerate(frasi) for p in proposizioni(f)]; pz = [x for x in pz if x[1]]
    o = sorted(range(len(pz)), key=lambda k: len(pz[k][1])); r = tr.traduci([pz[k][1] for k in o]); u = [[] for _ in frasi]
    for k, x in zip(o, r): u[pz[k][0]].append((k, x))
    return [' '.join(x for _, x in sorted(v)) for v in u]

conv = [json.loads(l) for l in open(os.path.join(D.PSFT, 'conversazioni.jsonl'))]
fr = T.frequenze(conv + [json.loads(l) for l in open(os.path.join(D.PSFT, 'conversazioni_extra_en.jsonl'))])
ris = [t for t in dict.fromkeys(t for c in conv for r, t in c['turni'] if r == 'a') if T.idonea(t, fr)]
crisi = json.load(open(os.path.join(D.B, 'crisi_dataset_en.json')))
print('risposte idonee', len(ris), flush=True)
for L in sys.argv[1:]:
    pr = os.path.join(D.PSFT, f'ritraduzioni_{L}.jsonl')
    if os.path.exists(pr) and sum(1 for _ in open(pr)) == len(ris): print(L, 'già fatto', flush=True); continue
    pc = os.path.join(D.B, f'crisi_dataset_{L}.json')
    if not os.path.exists(pc): json.dump([ritocca(L, t) for t in a_pezzi(Traduttore(L), [x['en'] for x in crisi])], open(pc, 'w'), ensure_ascii=False)
    grezze = {en: ritocca(L, t) for en, t in ((d['en'], d['t']) for d in map(json.loads, open(os.path.join(D.PSFT, f'traduzioni_{L}.jsonl'))))}
    nuove, restano = N.ritraduci_informali(L, {t: grezze[t] for t in ris}, Traduttore)
    json.dump(nuove, open(os.path.join(D.PSFT, f'informali_{L}.json'), 'w'), ensure_ascii=False); print(L, 'formali', len(nuove), 'ancora formali', restano, flush=True)
    D.traduzioni.cache_clear(); tr = D.traduzioni(L); T2 = Traduttore(L, verso=f'{L}-en'); bt = a_pezzi(T2, [tr[t] for t in ris])
    with open(os.path.join(D.PSFT, f'ritraduzioni_{L}.jsonl'), 'w') as f:
        for en, b in zip(ris, bt): f.write(json.dumps({'en': en, 'bt': b, 'chrf': round(chrf(b, en), 4)}, ensure_ascii=False) + '\n')
    print(L, 'fatto', flush=True)
