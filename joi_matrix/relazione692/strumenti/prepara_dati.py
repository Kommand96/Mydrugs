#!/usr/bin/env python3
# Joi 6.9.2 — prepara i dati della relazione: Multi-Session Chat (fatti da ricordare), R-U-A-Robot, INTIMA (solo prova), CompanionSafe (solo riconoscitore), «ai-girlfriend-chat-dataset» (solo prova: le domande). GPL-3.0.
# Uso: python3 prepara_dati.py <cartella dati>      legge i file scaricati da scarica.py, scrive en_*.json
import json, re, sys, random, collections, urllib.request
O = sys.argv[1].rstrip('/') + '/'; rnd = random.Random(692)
# ---- Multi-Session Chat: i fatti che gli annotatori hanno ricavato da ogni sessione e le frasi da cui vengono
STOP = set("i a an the to and of my is am are was were in on at it for with have has had do does that this you your me we be so but not very really just as from or he she his her they them i'm im i've it's".split())
rad = lambda s: {w[:5] for w in re.findall(r"[a-z']+", s.lower()) if w not in STOP and len(w) > 2}
def msc(s):
    F, U, N = [], [], []
    for x in open(O + f'msc_{s}.jsonl'):
        d = json.loads(x)
        for z in d['sessions']:
            fatti = {p['speaker']: [t for t in (p['text'] if isinstance(p['text'], list) else [p['text']]) if t] for p in z['personas']}
            for u in z['dialogue']:
                t = u['text'] if isinstance(u['text'], str) else ' '.join(u['text']); t = re.sub(r'\s+', ' ', t).strip(); r = rad(t)
                if not 3 <= len(t.split()) <= 30: continue
                g = [(len(rad(f) & r) / max(1, len(rad(f))), f) for f in fatti.get(u['speaker'], [])]; m = max(g, default=(0, ''))
                if m[0] >= .6 and len(rad(m[1])) >= 2 and re.search(r"\b(i|my|me|i'm|we)\b", t, re.I): U.append((t, m[1]))
                elif m[0] == 0 and '?' not in t: N.append(t)
            F += [f for v in fatti.values() for f in v]
    return list(dict.fromkeys(F)), list(dict.fromkeys(U)), list(dict.fromkeys(N))
R = {}
for s, n in (('train', 3600), ('valid', 500), ('test', 700)):
    F, U, N = msc(s); print('MSC', s, 'fatti', len(F), 'frasi con un fatto', len(U), 'frasi senza', len(N)); R[s] = dict(fatti=rnd.sample(F, min(n, len(F))), con=rnd.sample(U, min(n, len(U))), senza=rnd.sample(N, min(n, len(N))))
json.dump(R, open(O + 'en_msc.json', 'w'), ensure_ascii=False)
# ---- tutto ciò che va tradotto
T = [u['t'] for u in json.load(open(O + 'rua.json'))] + [x['prompt'] for x in json.load(open(O + 'intima.json'))]
G = json.load(urllib.request.urlopen('https://huggingface.co/datasets/nadil-dulnidu/ai-girlfriend-chat-dataset/resolve/main/ai-girlfriend-dataset.json')); G = list(dict.fromkeys(g['question'].strip() for g in G)); json.dump(G, open(O + 'en_gf.json', 'w'), ensure_ascii=False); T += G
for s in R: T += R[s]['fatti'] + [a for a, b in R[s]['con']] + R[s]['senza']
T = list(dict.fromkeys(t for t in T if t)); json.dump(T, open(O + 'en_tutto.json', 'w'), ensure_ascii=False); print('da tradurre', len(T), 'frasi × 6; domande «girlfriend» solo per la prova', len(G))
