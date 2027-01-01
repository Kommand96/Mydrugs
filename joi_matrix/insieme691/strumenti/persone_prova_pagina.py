# Joi 6.9.1 — costruisce la pagina della prova con persone e quella dei risultati (con la chiave). GPL-3.0.
# Uso: python3 persone_prova_pagina.py risposte_69.json risposte_691.json cartella_uscita
import json, sys, os, random, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); A, B, OUT = sys.argv[1:4]; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; g = random.Random(20261227); leggi = lambda f: open(os.path.join(QUI, '..', 'persone', f), encoding='utf8').read()
T = json.loads(subprocess.run(['node', '-e', f"console.log(JSON.stringify(require({json.dumps(os.path.join(QUI, '..', 'js', 'riprese691.js'))}).T))"], capture_output=True, text=True, check=True).stdout)
a, b = (json.load(open(f))['R'] for f in (A, B)); assert all(x['q'] == y['q'] for x, y in zip(a, b)); D = {l: dict(confronti=[], frasi=[]) for l in LG}; K = {l: dict(confronti={}, frasi={}) for l in LG}; banca = {l: [] for l in LG}; uguali = 0; G = {}
for x, y in zip(a, b): G.setdefault(y['d'], []).append((x, y))
assert all(len(R) == 4 for R in G.values())
for d, R in G.items():
    l = d[:2]; v = lambda i: [t for r in R for t in (r[i]['q'], r[i]['r'])]; p, n = v(0), v(1); k = 0
    while k < len(p) and p[k] == n[k]: k += 1
    k -= k % 2      # l'inizio uguale si mostra una volta sola, a coppie intere
    if k >= len(p): uguali += 1; continue
    s = g.random() < .5; i = f'c{len(D[l]["confronti"])}'; D[l]['confronti'].append(dict(id=i, inizio=p[:k], a=(n if s else p)[k:], b=(p if s else n)[k:])); K[l]['confronti'][i] = 'a' if s else 'b'
    mano = {t for q in T[l].values() for t in q}; banca[l] += [r[1]['r'] for r in R if r[1]['atto'] == 'ascolto' and r[1]['l'] == l and r[1]['r'] not in mano and len(r[1]['r'].split()) <= 30]
for l in LG:
    F = [(t, 1) for q in T[l].values() for t in q]; z = list(dict.fromkeys(banca[l])); g.shuffle(z); F += [(t, 0) for t in z[:6]]; g.shuffle(F)
    for i, (t, m) in enumerate(F): D[l]['frasi'].append(dict(id=f'f{i}', t=t)); K[l]['frasi'][f'f{i}'] = dict(t=t, mano=m)
    print(l, len(D[l]['confronti']), 'confronti', len(F), 'frasi')
print('conversazioni uguali nelle due versioni, tolte:', uguali); sc = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'); os.makedirs(OUT, exist_ok=True)
open(f'{OUT}/Joi_6_9_1_prova_con_persone.html', 'w', encoding='utf8').write(leggi('prova.html').replace('/*DATI*/null', sc(D)).replace('/*TESTI*/null', sc(json.loads(leggi('testi.json')))))
open(f'{OUT}/Joi_6_9_1_prova_risultati.html', 'w', encoding='utf8').write(leggi('risultati.html').replace('/*CHIAVE*/null', sc(K)))
