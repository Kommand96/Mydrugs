# Confronta due uscite di sft/prove/pagina_joi.js: mondo identico? quali turni cambiano? Uso: python3 confronta_pagine.py <prima.json> <dopo.json>
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3]); print('errori', a.get('errori'), b.get('errori')); print('caricata', a.get('caricata'), b.get('caricata'), 'pronta', a.get('prontaDopo'), b.get('prontaDopo'))
print('mondo identico', sum(x == y for x, y in zip(a['mondo'], b['mondo'])), '/', len(b['mondo']))
for x, y in zip(a['chat'], b['chat']):
    if x['f'] == y['f'] and x['risposta'] != y['risposta']: print('\n»', x['f'], f"[{x['secondi']:.1f}s -> {y['secondi']:.1f}s] {x['ramo']} -> {y['ramo']}\n  PRIMA:", x['risposta'][:230], '\n  DOPO: ', y['risposta'][:330])
