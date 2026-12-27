#!/usr/bin/env python3
# Joi 6.9.2, secondo giro: esempi in più per il riconoscitore (dati/giro2.py), in coda a quelli di situazioni_dati.py: frasi a mano e 216 messaggi veri di sviluppo tradotti. Un messaggio vero su cinque resta fuori per il controllo. GPL-3.0.
# Uso: python3 giro2_dati.py <dati> lingua      -> sit2_<l>.json, sit2_<l>.npy
import json, os, re, sys, random, numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', 'dati')]; from giro2 import FRASI2, DEV, DEVG, REGOLA_G; from vettori692 import frasi
D, l = sys.argv[1].rstrip('/') + '/', sys.argv[2]; g = json.load(open(D + 'giro2.json')); tr = {t: t for t in g['dev'] + g['devg']} if l == 'en' else json.load(open(D + f'dati/tr_{l}.json')); rnd = random.Random(6922); R = []
VEZZO = dict(it='Joi, ', en='joi, ', es='joi, ', fr='Joi, ', de='Joi, ', nl='joi, ', pt='Joi, ')
def metti(c, t, f, s, w=1.): R.append(dict(l=l, c=c, t=t, f=f, s=s, w=w))
for c, v in FRASI2.items():
    X = v[l].split('|'); rnd.shuffle(X)
    for i, t in enumerate(X):
        s = 'dev' if i < 2 else 'train'; metti(c, t, 'mano', s); metti(c, t[0].upper() + t[1:] + ('' if t.endswith('?') else '!' if c == 'grato' else '.'), 'mano', s, .5); metti(c, VEZZO[l] + t, 'mano', s, .5)
di = {i: c for c, v in DEV.items() for i in v}; dg = {i: c for c, v in DEVG.items() for i in v}; n = 0
for i, t in enumerate(g['dev']):
    if not tr.get(t): continue
    c = di.get(i, 'altro'); s = 'dev' if i % 5 == 0 else 'train'; metti(c, tr[t], 'intima', s); F = [x for x in re.split(r'(?<=[.!?])\s+', tr[t]) if len(x.split()) > 2]
    if c == 'altro' and len(F) > 1: [metti('altro', x, 'intima_frasi', s, .5) for x in F]
for i, t in enumerate(g['devg']):
    if i not in REGOLA_G and tr.get(t): metti(dg.get(i, 'altro'), tr[t], 'intima', 'dev' if i % 5 == 0 else 'train')
from giro2_lunghe import LUNGHE; tl = {} if l == 'en' else json.load(open(D + f'dati/lunghe_{l}.json')); CC = json.load(open(D + f'sit_{l}.json')); CC = [r['t'] for r in CC if r['c'] == 'altro' and r['s'] == 'train' and r['f'] in ('msc', 'sfogo') and 5 <= len(r['t'].split()) <= 25]
for c, v in LUNGHE.items():      # da sole, e in mezzo a una o due frasi qualsiasi (Multi-Session Chat, sfoghi): il messaggio lungo con dentro la frase che conta
    for t in v.split('|'):
        t = t if l == 'en' else tl.get(t)
        if not t: continue
        metti(c, t, 'lunghe', 'train', 2.); metti(c, rnd.choice(CC).rstrip(' .') + '. ' + t, 'lunghe', 'train'); metti(c, t + ' ' + rnd.choice(CC), 'lunghe', 'train')
        if c != 'altro': metti('altro', rnd.choice(CC).rstrip(' .') + '. ' + rnd.choice(CC), 'lunghe', 'train', .5)
json.dump(R, open(D + f'sit2_{l}.json', 'w'), ensure_ascii=False); np.save(D + f'sit2_{l}.npy', frasi([r['t'] for r in R], voce=False).astype(np.float16)); print(l, len(R))
