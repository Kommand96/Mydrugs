#!/usr/bin/env python3
# Joi 6.9.3: il blocco dei pesi piccoli: media e scarto dei vettori delle frasi (contesto, risposta; sette lingue in parti uguali), l'agente dell'iniziativa e, se c'e', quello del corpo.  Uso: pesi693.py <uscita.bin.gz> [corpo.bin]    GPL-3.0.
# Formato: [lunghezza dell'intestazione][JSON {nome: [inizio, byte]}][byte]
import sys, json, gzip, random, struct, os, numpy as np
sys.path[:0] = ['/home/user/mydrugs/joi_matrix/sft/strumenti']; import addestra as A
QUI = os.path.dirname(os.path.abspath(__file__)); m = A.Modello.carica('/home/user/hannah/sft/modello.npz'); random.seed(693); C, R = [], []
for l in ('it', 'en', 'es', 'fr', 'de', 'nl', 'pt'):
    T = json.loads(gzip.open(f'/home/user/hannah/sft/esportato/banca_{l}.json.gz').read())['testi']; T = random.sample(T, 3000); Xu, Xp, Xr = A.matrici([dict(u=t, p='', r=t) for t in T]); C.append(m.codifica_contesto(Xu, Xp)); R.append(m.codifica_risposta(Xr))
C, R = np.concatenate(C), np.concatenate(R); P = {'norme': np.concatenate([C.mean(0), C.std(0), R.mean(0), R.std(0)]).astype('<f4').tobytes(), 'iniziativa': open(os.path.join(QUI, '..', 'dati', 'iniziativa.bin'), 'rb').read()}
if len(sys.argv) > 2: P['corpo'] = open(sys.argv[2], 'rb').read()
h, b = {}, b''
for k, v in P.items(): h[k] = [len(b), len(v)]; b += v + bytes(-len(v) % 4)
j = json.dumps(h).encode(); j += b' ' * (-len(j) % 4); open(sys.argv[1], 'wb').write(gzip.compress(struct.pack('<I', len(j)) + j + b, 9, mtime=0)); print(h, os.path.getsize(sys.argv[1]), 'byte')
