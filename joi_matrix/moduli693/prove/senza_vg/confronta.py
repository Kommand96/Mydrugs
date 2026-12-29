#!/usr/bin/env python3
# Prova «senza nulla»: ripetizioni e controlli nelle tre pagine. Uso: confronta.py <r692.json> <r_vg.json> <r_senza.json>      GPL-3.0.
import sys, json, re, collections
a, b, c = (json.load(open(p)) for p in sys.argv[1:4])
def rip(r):      # r: risposte alla stessa frase, in ordine
    return sum(x == y for x, y in zip(r, r[1:])), sum(r[i] in r[max(0, i - 3):i] for i in range(1, len(r))), len(set(r)), len(r)
def raccogli(coppie):
    d = collections.OrderedDict()
    for q, r in coppie: d.setdefault(q, []).append(r)
    return d
def stampa(nome, d):
    T = [0] * 4
    for q, r in d.items():
        x = rip(r); T = [i + j for i, j in zip(T, x)]
    print(f'{nome:22} risposte {T[3]:3}  uguale alla precedente {T[0]:2}  a una delle ultime 3 {T[1]:2}  diverse {T[2]}')
scena = lambda x, n: [p for s in x['R'] if s['nome'] == n for p in s['passi'] if 'q' in p]
S692 = [r for r in a['R'] if r['c'] == 0]
stampa('fisse 6.9.2', raccogli((r['q'], r['r']) for r in S692))
for n, x in (('fisse 6.9.3', b), ('fisse senza vg', c)): stampa(n, raccogli((p['q'], p['r'][0]) for p in scena(x, 'fisse')))
def modello(q, r):      # toglie la cosa e l'ora: resta la forma della frase
    k = re.match(r'Ricordami di (.+) domani alle (\d+)', q); return re.sub(r'\d+', '#', r.replace(k[1], '@')) if k else r
for n, x in (('impegni 6.9.3', b), ('impegni senza vg', c)):
    r = [modello(p['q'], p['r'][0]) for p in scena(x, 'impegni ripetuti')]; stampa(n, {'i': r}); print('    ', r[:4])
for n, x in (('6.9.3', b), ('senza vg', c)):
    V = [(s['nome'], p) for s in x['R'] for p in s['passi'] if 'ok' in p]; print(n, 'controlli', len(V), 'guasti', [(k, p.get('attesa') or 'mai ' + p['mai']) for k, p in V if not p['ok']], 'errori', len(x['err']), x['err'][:3])
    m = [p['ms'] for s in x['R'] for p in s['passi'] if 'ms' in p]; print('    tempo medio per risposta', round(sum(m) / len(m)), 'ms')
print('6.9.2 errori', len(a['err']), 'tempo medio', round(sum(r['ms'] for r in a['R']) / len(a['R'])), 'ms')
print('\nchiacchierata'); A = [r for r in a['R'] if r['c'] == 2]
for r, p, q in zip(A, scena(b, 'chiacchierata libera'), scena(c, 'chiacchierata libera')): print('>', r['q'], '\n   692  ', r['r'][:200], '\n   vg   ', ' ¶ '.join(p['r'])[:260], '\n   senza', ' ¶ '.join(q['r'])[:260])
