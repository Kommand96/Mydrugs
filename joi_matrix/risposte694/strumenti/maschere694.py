#!/usr/bin/env python3
# Joi 6.9.4 — la banca di frasi senza le risposte scartate. Maschera nuova = quella della 6.9.2 oppure i motivi di banca694.py; di ogni risposta nascosta si tolgono anche testo e vettore (il posto resta, così gli indici non cambiano), e la pagina si alleggerisce.
# In più: le altre frasi fisse di dati/fisse694.txt in coda a quelle della relazione. Crisi, salute e minorenni restano identiche. GPL-3.0.
# Uso: python3 maschere694.py relazione692.bin.gz cartella_banche(/sft/esportato) uscita_dir [lingua…]
import sys, os, json, gzip, struct, collections, re, numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, Q)
from banca694 import motivi
LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; FERME = ('min_', 'dipendenza', 'intimo', 'lascio_partner', 'ric_scorda')
def leggi(u):
    n = struct.unpack('<I', u[:4])[0]; h = json.loads(u[4:4 + n]); p = 4 + n; o = {}
    for k, t, d in h['matrici']: N = int(np.prod(d)); L = {'f4': 4 * N, 'u1': N}.get(t, 4 * d[0] + N); o[k] = u[p:p + L]; p += L
    return h, o
def scrivi(h, o): j = json.dumps(h, ensure_ascii=False, separators=(',', ':')).encode(); return struct.pack('<I', len(j)) + j + b''.join(o[k] for k, _, _ in h['matrici'])
def fisse():
    D, k = collections.defaultdict(dict), None
    for r in open(os.path.join(Q, '..', 'dati', 'fisse694.txt'), encoding='utf8'):
        r = r.rstrip('\n')
        if not r or r[0] == '#': continue
        if r[0] == '@': k = r[1:]; continue
        l, t = r.split(': ', 1); D[k][l] = [x.strip() for x in t.split(' | ')]
    return D
def lingua(l, vecchia, B, O):
    b = json.load(gzip.open(f'{B}/banca_{l}.json.gz')); inv = {}; N = len(b['testi']); m = np.unpackbits(np.frombuffer(vecchia, np.uint8), bitorder='little')[:N].astype(bool); C = collections.Counter()
    if l != 'en':
        for x in open('/home/user/hannah/sft/traduzioni_%s.jsonl' % l): x = json.loads(x); inv.setdefault(x['t'], x['en'])
    for i, (t, f) in enumerate(zip(b['testi'], b['fonti'])):
        k = motivi(t if l == 'en' else inv.get(t), b['F'][f])
        if k: m[i] = True; C.update(k)
    u = bytearray(gzip.open(f'{B}/vettori_{l}.bin.gz').read()); n, k = struct.unpack('<2I', u[:8]); assert n == N; V = np.frombuffer(u, np.int8, offset=8 + 4 * N).reshape(N, k); V.flags.writeable or (V := V.copy()); V = V.copy(); V[m] = 0; S = np.frombuffer(bytes(u[8:8 + 4 * N]), np.float32).copy(); S[m] = 0
    b['testi'] = ['' if h else t for t, h in zip(b['testi'], m)]; w = lambda p, x: open(p, 'wb').write(gzip.compress(x, 9, mtime=0))
    a = w(f'{O}/banca_{l}.json.gz', json.dumps(b, ensure_ascii=False, separators=(',', ':')).encode()); v = w(f'{O}/vett_{l}.bin.gz', bytes(u[:8]) + S.tobytes() + V.tobytes()); np.packbits(m, bitorder='little').tofile(f'{O}/m_{l}.bin')
    F = collections.Counter(b['F'][f] for f, h in zip(b['fonti'], m) if not h); print(l, N, 'restano', int((~m).sum()), dict(F), 'testi', a, 'vettori', v, flush=True)
if __name__ == '__main__':
    R, B, O = sys.argv[1:4]; h, o = leggi(gzip.open(R).read()); os.makedirs(O, exist_ok=True)
    if len(sys.argv) > 4: [lingua(l, o['m_' + l], B, O) for l in sys.argv[4:]]
    else:      # tutte le lingue già fatte: si ricompone il blocco della relazione
        for l in LG: x = open(f'{O}/m_{l}.bin', 'rb').read(); assert len(x) == len(o['m_' + l]); o['m_' + l] = x
        n = 0
        for k, v in fisse().items():
            assert not k.startswith(FERME), k
            for l in LG: r = h['risposte'][l][k]; nuove = [t for t in v[l] if t not in r]; r += nuove; n += len(nuove)
        h['v'] = '6.9.4'; z = gzip.compress(scrivi(h, o), 9, mtime=0); open(f'{O}/relazione694.bin.gz', 'wb').write(z); print('relazione', len(z), 'frasi fisse in più', n)
