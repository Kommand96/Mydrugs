#!/usr/bin/env python3
# Joi 7.0 — il grafo di sinergia che scrive la risposta (GPL-3.0). Nodi: aperture e chiusure scritte a mano; archi: messaggio→nodo (sul vettore del «trovatore»), nodo→nodo (F).
# s(a,c|M) = b_a + G_a·m + b_c + G_c·m + F_ac ;  E = −s ;  p = exp(s/τ)/Z con Z esatto su tutte le coppie ;  perdita = −log Σ_{(a,c) buone} p  (le buone stanno una volta sola dentro Z).
import json, os, sys; import numpy as np, torch
Q = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(Q, '..', 'dati'); LINGUE = ('it', 'en', 'es', 'fr', 'de', 'nl', 'pt')
def nodi(f):
    o = {}
    for b in open(os.path.join(D, f)).read().split('\n@')[1:]:
        l = [x for x in b.split('\n') if x.strip()]; o[l[0].strip()] = {x[:2]: [z.strip() for z in x[3:].split('|')] for x in l[1:]}
    return o
APRE, CHIUDE = nodi('nodi_apre.txt'), nodi('nodi_chiude.txt'); A, C = list(APRE), list(CHIUDE); IA, IC = {a: i for i, a in enumerate(A)}, {c: i for i, c in enumerate(C)}
def esempi():
    o = []
    for l in open(os.path.join(D, 'esempi.txt')):
        if l[0] == '#' or not l.strip(): continue
        a, c, s = [x.strip() for x in l.split('|')]; o += [(x.strip(), a.split('/'), c.split(',')) for x in s.split(' ; ')]
    return o
def etichette(f):
    o = {}
    for l in open(os.path.join(D, f)):
        if l[0] == '#' or not l.strip(): continue
        i, a, c, j = l.split(); a, c = a.split(','), c.split(','); assert all(x in IA for x in a) and all(x in IC for x in c), l; o[int(i)] = (a, c, int(j))
    return o
def bersagli(X):
    ya, yc = torch.zeros(len(X), len(A)), torch.zeros(len(X), len(C))
    for k, (a, c) in enumerate(X): ya[k, [IA[x] for x in a]] = 1; yc[k, [IC[x] for x in c]] = 1
    return ya, yc
class Grafo:
    # Z = Σ_a e^{s_a} Σ_c e^{F_ac} e^{s_c}: un prodotto di matrici, esatto, senza scrivere tutte le coppie
    @staticmethod
    def logz(sa, sc, F, ma=None, mc=None):
        x, y = sa.detach().amax(1, True), sc.detach().amax(1, True); u, v = (sa - x).exp(), (sc - y).exp()
        if ma is not None: u, v = u * ma, v * mc
        return ((u @ F.exp()) * v).sum(1).clamp_min(1e-30).log() + (x + y)[:, 0]
    def __init__(s, V, ya, yc, peso, l2=.0015, lf=.003, passi=60, da=None, copri=0.):
        X = V; d = X.shape[1]; P0 = [p.clone() for p in da.P] if da else [torch.zeros(len(A), d), torch.zeros(len(A)), torch.zeros(len(C), d), torch.zeros(len(C)), torch.zeros(len(A), len(C))]; P = [p.clone().requires_grad_() for p in P0]; o = torch.optim.LBFGS(P, max_iter=passi, history_size=10, line_search_fn='strong_wolfe'); w = peso / peso.sum(); qa, qc = ya / ya.sum(1, True), yc / yc.sum(1, True)      # copri: quota di perdita che chiede di dare probabilità a tutte le risposte buone, non a una sola
        def f():
            o.zero_grad(); sa, sc = X @ P[0].T + P[1], X @ P[2].T + P[3]
            z = s.logz(sa, sc, P[4]); l = (w * (z - (1 - copri) * s.logz(sa, sc, P[4], ya, yc) - copri * ((sa * qa).sum(1) + (sc * qc).sum(1) + ((qa @ P[4]) * qc).sum(1)))).sum() + l2 * ((P[0] - P0[0]).pow(2).sum() + (P[2] - P0[2]).pow(2).sum()) + lf * (P[4] - P0[4]).pow(2).sum(); l.backward(); return l
        o.step(f); s.P = [p.detach() for p in P]
    def punti(s, V): X = V; P = s.P; return (X @ P[0].T + P[1])[:, :, None] + (X @ P[2].T + P[3])[:, None, :] + P[4]
    def scegli(s, V, tau=1.):
        S = s.punti(V); p = (S / tau).flatten(1).softmax(1).view_as(S); k = S.flatten(1).argmax(1); return k // len(C), k % len(C), p.flatten(1).max(1).values, p.sum(2)
