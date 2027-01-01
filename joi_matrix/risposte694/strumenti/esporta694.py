#!/usr/bin/env python3
# Joi 6.9.4 — il blocco j694_risposte: la rete degli argomenti in 8 bit (una scala per riga) e i testi scritti a mano (frasi_a, frasi_b, i nodi della 7.0 di casi_vecchi). Formato letto da cpp/risposte.hpp. GPL-3.0.
# In coda la lettura «è davvero una frase problematica?» di strumenti/problema694.py.
# Uso: python3 esporta694.py rete.npz problema.npz uscita.bin.gz
import sys, os, struct, gzip, collections, re, numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(Q, '..', 'dati'); V = os.path.join(Q, '..', '..', 'sinergia70', 'dati'); LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
def argomenti(p):
    o = collections.OrderedDict(); k = None
    for r in open(p, encoding='utf8'):
        r = r.rstrip('\n')
        if not r or r[0] == '#': continue
        if r[0] == '@': k = r[1:].split()[0]; o.setdefault(k, {}); continue
        l, t = r.split(':', 1)
        if l in LG: o[k].setdefault(l, []).append(t.strip())
    return o
def spezza(t):      # «|» fuori dalle graffe
    o, g = [''], 0
    for c in t:
        g += (c == '{') - (c == '}')
        if c == '|' and not g: o.append('')
        else: o[-1] += c
    return [x.strip() for x in o if x.strip()]
def testi():
    T = collections.defaultdict(lambda: collections.defaultdict(lambda: ([], [])))
    for f in ('frasi_a.txt', 'frasi_b.txt'):
        for k, v in argomenti(os.path.join(D, f)).items():
            for l in LG:
                for t in v[l]: r, d = t.split('>>') if '>>' in t else (t, ''); T[k][l][0].extend(spezza(r)); T[k][l][1].extend(spezza(d))
    A, C = argomenti(os.path.join(V, 'nodi_apre.txt')), argomenti(os.path.join(V, 'nodi_chiude.txt'))
    for r in open(os.path.join(D, 'casi_vecchi.txt'), encoding='utf8'):
        if r[0] != '@': continue
        k, x = r[1:].split('=', 1); a, c = x.split('>>'); k = k.strip()
        for l in LG:
            for n in a.split(','): T[k][l][0].extend(y for t in A[n.strip()].get(l, []) for y in spezza(t))
            for n in c.split(','): T[k][l][1].extend(y for t in C[n.strip()].get(l, []) for y in spezza(t))
    return T
def blocco(rete, prob):
    z = np.load(rete); CL = [str(c) for c in z['classi']]; T = testi(); manca = [c for c in CL if c not in ('sapere', 'q_etu') and c not in T]; assert not manca, manca
    for k, v in T.items(): assert all(len(v[l][0]) for l in LG), k; n = {(len(v[l][0]), len(v[l][1])) for l in LG}; assert len(n) == 1, (k, {l: (len(v[l][0]), len(v[l][1])) for l in LG})
    o = [struct.pack('<4I', len(CL), z['a'].shape[1], z['a'].shape[0], z['s'].shape[0])]; txt = lambda s: (lambda b: struct.pack('<I', len(b)) + b + bytes(-len(b) % 4))(s.encode()); f4 = lambda x: np.asarray(x, '<f4').tobytes()
    def i1(x, zero=0.): s = np.maximum(np.abs(x).max(1) / 127, 1e-9).astype(np.float32); q = np.clip(np.rint(x / s[:, None]), -127, 127).astype(np.int8); k = np.abs(x).max(1) <= zero; s[k] = 0; q[k] = 0; b = q.tobytes(); return f4(s) + b + bytes(-len(b) % 4)
    o += [txt('\n'.join(CL)), f4(z['mu']), f4(z['sd']), f4(z['ab']), f4(z['bb']), i1(z['a']), i1(z['b']), i1(z['s'], .02), txt('\n'.join(l + '\t' + k + '\t' + '|'.join(T[k][l][0]) + '\t' + '|'.join(T[k][l][1]) for l in LG for k in T))]; p = np.load(prob); o += [struct.pack('<I', len(p['ab'])), i1(p['a']), f4(p['ab']), f4(np.append(p['b'], p['bb']))]; return b''.join(o)
if __name__ == '__main__':
    b = blocco(*sys.argv[1:3]); g = gzip.compress(b, 9, mtime=0); open(sys.argv[3], 'wb').write(g); print('blocco', len(b), 'gz', len(g))
