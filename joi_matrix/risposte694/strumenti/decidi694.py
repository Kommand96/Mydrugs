#!/usr/bin/env python3
# Joi 6.9.4 — dai pezzi di un messaggio alla mossa: un argomento per ciò che la persona racconta (s) e uno per la domanda rivolta a Joi (q). Gli stessi conti in cpp/risposte.hpp. GPL-3.0.
import re
VAGHI = {'racconto', 'breve', 'reazione', 'accordo', 'saluto', 'sto_bene', 'ridere', 'grazie', 'nome', 'addio', 'augurio'}
RICHIESTE = {'sapere', 'compito', 'non_posso', 'storia'}
TR = .6      # quanto deve sembrare una domanda una frase senza punto interrogativo
def decidi(P, CL, T):
    n = len(T); s = q = None; ps = pq = 0.
    ch = [bool(re.search(r'[?？]["»” )]*$', t)) for t in T]
    for i in range(n):
        p = P[i]; Q = [j for j, c in enumerate(CL) if c.startswith('q_') or c in RICHIESTE]; S = [j for j, c in enumerate(CL) if not (c.startswith('q_') or c in RICHIESTE)]
        mq = sum(p[j] for j in Q); jq = max(Q, key=lambda j: p[j]); js = max(S, key=lambda j: p[j])
        if ch[i] or mq > TR:      # una domanda (o una richiesta senza punto interrogativo); vince l'ultima
            v = p[jq] / max(mq, 1e-9); q, pq = CL[jq], v
        else:
            v = p[js] / max(1 - mq, 1e-9); c = CL[js]; val = v * (.5 if c in VAGHI else 1)
            if val > ps * (.5 if s in VAGHI else 1): s, ps = c, v
    return dict(s=s, ps=ps, q=q, pq=pq)
