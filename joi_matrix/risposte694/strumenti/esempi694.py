#!/usr/bin/env python3
# Joi 6.9.4 — gli esempi scritti a mano (esempi694.txt e quelli della 7.0) in una lista { c, t, l }; per le altre lingue si traducono in locale (OPUS-MT, relazione692/strumenti/traduci.py). GPL-3.0.
import os, re, json
Q = os.path.dirname(os.path.abspath(__file__)); G = lambda *p: open(os.path.join(Q, '..', *p), encoding='utf8').read().splitlines()
VECCHI = dict(bella='bella', successo='successo', triste='triste', stanco='stanco', rabbia='rabbia', litigio='litigio', ansia='ansia', solo='solo', lutto='lutto', nostalgia='nostalgia', decisione='decisione', grazie='grazie', ridere='ridere', compito='compito', non_posso='non_posso', storia='storia', critica='critica', saluto='saluto', nome='nome', opinione='q_opinione', esperienza='q_mai', gusto_joi='q_piace', lavoro='lavoro', famiglia='famiglia', animale='animale', cibo='cibo', luogo='luogo', piace='piace', non_piace='non_piace', accordo='accordo', bloccato='ansia', sfogo='triste')
def esempi():
    o = []
    for r in G('dati', 'esempi694.txt'):
        if not r or r[0] == '#': continue
        c, x = r.split(':', 1); l, c = c.split('!') if '!' in c else ('en', c); o += [dict(c=c, t=t.strip(), l=l) for t in x.split(' ; ') if t.strip()]
    for r in G('..', 'sinergia70', 'dati', 'esempi.txt'):
        if '|' not in r or r[0] == '#': continue
        a = r.split('|')[0].strip().split('/')[0].split(',')[0].strip(); x = r.split('|')[-1]
        if a in VECCHI: o += [dict(c=VECCHI[a], t=t.strip(), l='en') for t in x.split(' ; ') if t.strip()]
    return o
if __name__ == '__main__':
    import sys; E = [e['t'] for e in esempi() if e['l'] == 'en']; json.dump(E, open(sys.argv[1], 'w'), ensure_ascii=False); print(len(E), 'da tradurre su', len(esempi()))
