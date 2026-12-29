#!/usr/bin/env python3
# Joi 6.9.3: conversazioni vere (Multi-Session Chat, prova) per misurare i segnali dell'agente: vettori delle frasi in ordine e testi. Uso: segnali693.py <uscita> <quante>    GPL-3.0.
import sys, json, numpy as np
sys.path[:0] = ['/home/user/mydrugs/joi_matrix/sft/strumenti']; import addestra as A
m = A.Modello.carica('/home/user/hannah/sft/modello.npz'); C = []
for l in open('/home/user/v692/dati/msc_valid.jsonl'):
    S = json.loads(l)['sessions']; C.append([t['text'] for s in S[:3] for t in s['dialogue'] if int(t['speaker'][-1]) == 1])
C = C[:int(sys.argv[2])]; T = [t for c in C for t in c]; X = np.concatenate([m.codifica_contesto(*A.matrici([dict(u=t, p='', r=t) for t in T[i:i + 4096]])[:2]) for i in range(0, len(T), 4096)]).astype('<f4'); X.tofile(sys.argv[1] + '.f32'); json.dump(C, open(sys.argv[1] + '.json', 'w')); print(len(C), len(T))
