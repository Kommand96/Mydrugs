#!/usr/bin/env python3
# Joi 6.9.2 — il blocco j692_relazione della pagina: pesi in 8 bit (una scala per riga), risposte, maschere della banca (un bit per risposta). GPL-3.0.
# Uso: python3 esporta692.py situazioni.npz ricordi.npz uscita.bin.gz
import json, gzip, struct, sys, os, collections, numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', 'dati')]
from maschera_regole import motivi, dolce; from risposte692_a import A; from risposte692_b import B; from gusti692 import GUSTI; from giro2 import RIS2; from ricordi692 import PAROLE; from frasi692 import CLASSI
LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; S, R = np.load(sys.argv[1]), np.load(sys.argv[2]); M, dati = [], []
def f4(n, x): x = np.asarray(x, np.float32); M.append([n, 'f4', list(x.shape)]); dati.append(x.tobytes())
def u1(n, x): M.append([n, 'u1', [len(x)]]); dati.append(np.asarray(x, np.uint8).tobytes())
def i1(n, x, zero=0.): s = np.maximum(np.abs(x).max(1) / 127, 1e-9).astype(np.float32); q = np.clip(np.rint(x / s[:, None]), -127, 127).astype(np.int8); s[np.abs(x).max(1) <= zero] = 0; q[s == 0] = 0; M.append([n, 'i1', list(x.shape)]); dati.append(s.tobytes() + q.tobytes())
for n in ('mu', 'sd', 'ab', 'bb'): f4(n, S[n])
i1('a', S['a']); i1('b', S['b']); i1('s', S['s'], .02); f4('rmu', R['mu']); f4('rsd', R['sd']); i1('pa', R['pa']); f4('pab', R['pab']); i1('pq', R['pq']); f4('pqb', R['pqb']); i1('de', R['de']); f4('deb', R['deb']); i1('ar', R['ar']); f4('arb', R['arb']); conto = {}
for l in LG:
    b = json.load(gzip.open(f'/home/user/hannah/sft/esportato/banca_{l}.json.gz')); inv = {}
    if l != 'en':
        for x in open(f'/home/user/hannah/sft/traduzioni_{l}.jsonl'): x = json.loads(x); inv.setdefault(x['t'], x['en'])
    C = collections.Counter(); m, d = [], []
    for t in b['testi']: e = t if l == 'en' else inv.get(t); k = motivi(l, t, e); C.update(k); m.append(bool(k)); d.append(dolce(l, t, e))
    u1('m_' + l, np.packbits(m, bitorder='little')); u1('d_' + l, np.packbits(d, bitorder='little')); conto[l] = dict(banca=len(m), nascoste=sum(m), dolci=sum(d), **C)
h = json.dumps(dict(v='6.9.2', classi=CLASSI, argomenti=list(PAROLE), risposte={l: {**v, **RIS2[l]} for l, v in {**A, **B}.items()}, gusti=GUSTI, matrici=M), ensure_ascii=False, separators=(',', ':')).encode(); u = struct.pack('<I', len(h)) + h + b''.join(dati); z = gzip.compress(u, 9, mtime=0); open(sys.argv[3], 'wb').write(z)
json.dump(conto, open(os.path.join(QUI, '..', 'dati', 'maschere.json'), 'w'), ensure_ascii=False, indent=1); print('blocco', len(u), 'gz', len(z), 'base64', (len(z) + 2) // 3 * 4); [print(l, c) for l, c in conto.items()]
