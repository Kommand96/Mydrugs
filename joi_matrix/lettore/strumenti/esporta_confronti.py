# Impara dai confronti estratti con il codice della pagina (prove/confronti.js estrai) e scrive v659/pagina/confronti.bin.gz. GPL-3.0.  Uso: python3 esporta_confronti.py <confronti.jsonl>
import os, sys, json, gzip
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI] + [os.path.join(QUI, '..', '..', x, 'strumenti') for x in ('vere', 'sft', 'sapere')]
from confronti import impara, decide, D, V; from esporta_fatti import testa, allinea
R = [json.loads(l) for l in open(sys.argv[1])]
for r in R: r['g'] = r['g'].split()                             # decide e impara vogliono l'elenco delle parole
M = impara([r for r in R if r['p'] == 'train']); W = M['W']; sc = np.abs(W).max(0) / 127 + 1e-12; W8 = np.clip(np.round(W / sc), -127, 127).astype(np.int8)
for nome, w in (('float', W), ('int8', W8 * sc)):
    o = sorted(((decide({**M, 'W': w}, r)[1:2] + (decide({**M, 'W': w}, r)[0] == r['t'], r['L'])) for r in R if r['p'] == 'val' and r['d']), key=lambda x: -x[0]); n = len(o); print(nome, n, [(q, round(float(np.mean([x[1] for x in o[:int(n * q)]])), 3)) for q in (.25, .5, .75, 1)])
b = testa({'C': [list(c) for c in M['C']], 'D': D}) + allinea([M['B'].astype('<f4'), sc.astype('<f4'), W8]); f = os.path.join(V, 'pagina', 'confronti.bin.gz'); open(f, 'wb').write(gzip.compress(b, 9, mtime=0)); print(round(os.path.getsize(f) / 1e6, 2), 'MB', len(M['C']), 'classi')
