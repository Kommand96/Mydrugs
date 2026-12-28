#!/usr/bin/env python3
# Joi 7.0 — che cosa il grafo sente di un messaggio: i vettori che la pagina ha già. h: parole e lettere (256), c: contesto conversazionale 6.5.5 (192), t: trovatore 6.5.9 (384), u: trovatore dell'ultima frase (384). GPL-3.0.
import os, sys; import numpy as np
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [Q, os.path.join(Q, '..', '..', 'sft', 'strumenti'), os.path.join(Q, '..', '..', 'relazione692', 'strumenti')]
from pezzi import pezzi; CACHE = '/dev/shm/v700/tratti.npz'; _sft = {}
nor = lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-6)
def sft(T):
    from caratteristiche import matrice
    if not _sft: m = np.load('/home/user/hannah/sft/modello.npz'); _sft.update(E=m['E'], W=m['Wu'])
    H = np.asarray(matrice(T) @ _sft['E'], np.float32); return nor(H), nor(H @ _sft['W'])
def forma(T):      # q: la forma della frase (domanda, lunghezza, segni), gli stessi conti in js/sinergia700.js
    o = np.zeros((len(T), 12), np.float32)
    for i, t in enumerate(T):
        t = t.strip(); n = len(t.split()); d = t.rstrip('"»” )').endswith(('?', '？')); o[i] = [d, '?' in t and not d, '!' in t, n <= 2, 3 <= n <= 5, 6 <= n <= 10, 11 <= n <= 18, n > 18, t[:1] in '"«“*(', any(c.isdigit() for c in t), len(pezzi(t)) > 1, '\n' in t or ':' in t]
    return o
def tratti(T, quali='hct', V=None):
    from vettori692 import frasi
    o = []
    if 'h' in quali or 'c' in quali: h, c = sft(T); o += [h] * ('h' in quali) + [c] * ('c' in quali)
    if 't' in quali: o.append(nor(np.asarray(frasi(T) if V is None else V, np.float32)))
    if 'u' in quali: o.append(nor(frasi([pezzi(t)[-1] if pezzi(t) else t for t in T])))
    return o
