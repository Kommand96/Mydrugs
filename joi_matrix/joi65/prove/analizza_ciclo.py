"""Riassunto delle prove del ciclo del sé predittore (prova_ciclo_previsione65.js).

Per ogni ripetizione confronta «reattivo» (stile acceso) con «senza_stile» (stesso utente simulato, stesso seme, stile spento):
quota di risposte recuperate brevi e lunghe nella seconda metà della conversazione (quando lo stile ha già dei dati),
accoglienza media, abilità del sé predittore misurata da gnomon. La prova «casuale» controlla l'abilità.
Uso: python3 analizza_ciclo.py cartella uscita.json
"""
import glob
import json
import os
import sys

cart, out = sys.argv[1], sys.argv[2]


def carica(f):
    d = json.load(open(f))
    t = d['dettaglio']
    n = len(t)
    sec = [x for x in t[n // 2:] if x['ramo'] == 'retrieved']
    oss = [x['osservato'] for x in t[n // 2:] if x['osservato']]
    q = lambda c: sum(1 for x in sec if x['lunghezza'] == c) / max(1, len(sec))
    return {
        'file': os.path.basename(f), 'conf': d['conf'], 'ripetizione': d.get('ripetizione', 0),
        'recuperate_seconda_meta': len(sec), 'brevi': round(q('breve'), 3), 'lunghe': round(q('lunga'), 3),
        'accoglienza_seconda_meta': round(sum(o['accoglienza'] for o in oss) / max(1, len(oss)), 3),
        'abilita_gnomon': {k: round(v['abilita'], 3) for k, v in d['gnomon']['serie'].items()},
        'stile_finale': d['stile_finale'], 'errori': d['errori'],
    }


righe = [carica(f) for f in sorted(glob.glob(os.path.join(cart, '**', '*.json'), recursive=True))
         if not f.endswith('riassunto.json')]
coppie = []
for k in sorted({r['ripetizione'] for r in righe}):
    a = [r for r in righe if r['ripetizione'] == k and r['conf'] == 'reattivo']
    b = [r for r in righe if r['ripetizione'] == k and r['conf'] == 'senza_stile']
    if a and b:
        a, b = a[0], b[0]
        coppie.append({'ripetizione': k, 'delta_brevi': round(a['brevi'] - b['brevi'], 3), 'delta_lunghe': round(a['lunghe'] - b['lunghe'], 3),
                       'delta_accoglienza': round(a['accoglienza_seconda_meta'] - b['accoglienza_seconda_meta'], 3)})
media = lambda L: round(sum(L) / len(L), 3) if L else None
ris = {'prove': righe, 'coppie': coppie,
       'media_delta': {k: media([c[k] for c in coppie]) for k in ('delta_brevi', 'delta_lunghe', 'delta_accoglienza')},
       'abilita_esito': {c: [r['abilita_gnomon'].get('esito') for r in righe if r['conf'] == c] for c in ('reattivo', 'senza_stile', 'casuale')}}
json.dump(ris, open(out, 'w'), indent=1, ensure_ascii=False)
for r in righe:
    print(r['conf'], r['ripetizione'], 'recuperate', r['recuperate_seconda_meta'], 'brevi', r['brevi'], 'lunghe', r['lunghe'],
          'accoglienza', r['accoglienza_seconda_meta'], 'abilità', r['abilita_gnomon'], 'errori', len(r['errori']))
print('coppie', coppie)
print('media', ris['media_delta'])
print('abilità esito', ris['abilita_esito'])
