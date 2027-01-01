#!/usr/bin/env python3
"""Joi 6.5.3 — dal modelDescription.xml dell'FMU alla mappa che serve alla pagina.

Il modelDescription di JoiCorpo pesa 37 MB e descrive 122.000 variabili: alla pagina serve
solo il GUID e, per ogni variabile che Joi legge o scrive, il suo valueReference.

Uso: python3 mappa_variabili.py modelDescription.xml uscita.json [--tutte]

Senza --tutte salva il GUID e tre gruppi:
  * i segnali di primo livello del bus (busConnector.*): i circa 600 con cui ha a che fare
    l'interocezione del se';
  * i 65 ingressi dell'ambiente (setup.az_*) e le due costanti di JoiCorpo (az_*): le leve
    dei comportamenti di CTCS-HRRL;
  * ogni parametro dell'FMU (causality="parameter"), circa 15.700, di cui 6.300 «tunable»,
    cioe' scrivibili fra un passo e l'altro: sono le leve dell'allostasi del se'.
Con --tutte salva ogni variabile reale (utile per i confronti, pesa una decina di MB).
"""
import json, re, sys

def main(xml, uscita, tutte=False):
    with open(xml, encoding='utf-8', errors='replace') as f:
        testo = f.read()
    m = re.search(r'guid="([^"]*)"', testo)
    guid = m.group(1) if m else ''
    # Un blocco <ScalarVariable ...> ... </ScalarVariable> per volta. Niente espressione regolare
    # sola: le unita' contengono barre ("mol/s", "m3/s") e una regex che chiuda su / salta
    # proprio le variabili piu' interessanti.
    var = {}
    for pezzo in testo.split('<ScalarVariable')[1:]:
        fine = pezzo.find('</ScalarVariable>')
        blocco = pezzo[:fine] if fine >= 0 else pezzo
        testa = blocco.split('>', 1)[0]
        corpo = blocco.split('>', 1)[1] if '>' in blocco else ''
        m2 = re.search(r'<(Real|Integer|Boolean|String|Enumeration)\b', corpo)
        tipo = m2.group(1) if m2 else None
        a = dict(re.findall(r'(\w+)="([^"]*)"', testa))
        n = a.get('name')
        if n is None or tipo != 'Real':
            continue
        if not tutte:
            bus = n.startswith('busConnector.') and n.count('.') == 1
            azione = n.startswith('az_') or n.startswith('setup.az_')
            parametro = a.get('causality') == 'parameter'
            respiro = n.endswith('.afferentPath.TotalDrive')   # Joi 6.9.5: l'anello del respiro si chiude da fuori
            if not (bus or azione or parametro or respiro):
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
