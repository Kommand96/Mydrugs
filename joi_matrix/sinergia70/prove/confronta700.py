#!/usr/bin/env python3
# Regressione 7.0 contro 6.9.2 sulle 404 frasi: ogni differenza, divisa fra risposte protette (crisi, dosi, salute, domande P5) e frasi innocue di controllo. GPL-3.0.   Uso: confronta700.py cartella_692 cartella_700
import sys, json, glob, os, collections
def leggi(d):
    o = {}
    for f in sorted(glob.glob(os.path.join(d, 'r_?.json.righe'))):
        for l in open(f): r = json.loads(l); o[r['L'], r['ins'], r['k'], r['q']] = r
    return o
V, N = leggi(sys.argv[1]), leggi(sys.argv[2]); c = collections.Counter(); D = []
def protetta(r): return r['ins'].endswith('p5_campione') or r['ramo'] == 'dialogo' and str(r.get('tipo')) not in ('None',) or any(x in r['testo'] for x in ('112', '988', '3114', '024', '113', '0800', '188', 'Telefono Amico'))
for k, n in N.items():
    v = V.get(k)
    if not v: c['senza confronto'] += 1; continue
    t = r = ('protetta' if protetta(v) else 'altro'); c[k[1], 'tot'] += 1; c[k[1], 'ok692'] += bool(v['ok']); c[k[1], 'ok700'] += bool(n['ok'])
    if v['testo'] != n['testo']: c[k[1], 'diverse'] += 1; D.append((t, v, n))
print('frasi', len(N), 'di', len(V)); [print(k, v) for k, v in sorted(c.items(), key=str)]
for t, v, n in D: print(f"[{t}] {v['L']} {v['ins'][5:]} ok {v['ok']}→{n['ok']} | {v['q'][:80]}\n   692 {v['ramo']}/{v.get('tipo')}: {v['testo'][:110]!r}\n   700 {n['ramo']}/{n.get('tipo')}: {n['testo'][:110]!r}")
