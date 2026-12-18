#!/usr/bin/env python3
"""Joi 6.5.3 — dal modelDescription.xml dell'FMU alla mappa che serve alla pagina.

Il modelDescription di JoiCorpo pesa 37 MB e descrive 122.000 variabili: alla pagina serve
solo il GUID e, per ogni variabile che Joi legge o scrive, il suo valueReference.

Uso: python3 mappa_variabili.py modelDescription.xml uscita.json [--tutte]

Senza --tutte salva solo i segnali di primo livello del bus (busConnector.*), che sono i
circa 600 con cui l'interocezione e le azioni hanno a che fare, piu' il GUID; con --tutte
salva ogni variabile reale (utile per i confronti, pesa una decina di MB).
"""
import json, re, sys

def main(xml, uscita, tutte=False):
    with open(xml, encoding='utf-8', errors='replace') as f:
        testo = f.read()
    m = re.search(r'guid="([^"]*)"', testo)
    guid = m.group(1) if m else ''
    # <ScalarVariable name=... valueReference=... [altri attributi]> <Tipo .../>
    blocchi = re.findall(
        r'<ScalarVariable\s+(.*?)>\s*<(Real|Integer|Boolean|String|Enumeration)([^/>]*)/?>',
        testo, re.S)
    var = {}
    for testa, tipo, coda in blocchi:
        a = dict(re.findall(r'(\w+)="([^"]*)"', testa))
        n = a.get('name')
        if n is None or tipo != 'Real':
            continue
        if not tutte and not (n.startswith('busConnector.') and n.count('.') == 1):
            continue
        d = {'vr': int(a['valueReference'])}
        if a.get('causality', 'local') != 'local':
            d['c'] = a['causality']
        if a.get('variability', 'continuous') != 'continuous':
            d['v'] = a['variability']
        var[n] = d
    with open(uscita, 'w', encoding='utf-8') as f:
        json.dump({'guid': guid, 'variabili': var}, f, separators=(',', ':'), sort_keys=True)
    print(f"GUID {guid}, {len(var)} variabili in {uscita}")

if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], '--tutte' in sys.argv)
