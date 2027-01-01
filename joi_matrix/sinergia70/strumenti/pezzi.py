# Joi 7.0 — una risposta divisa nei suoi pezzi (frasi intere): sono i nodi del grafo quando scrive. Stesse regole in js/sinergia700.js. GPL-3.0.
import re
FINE = re.compile(r'(?<=[.!?…])["»”\')]*\s+(?=\S)'); SENZA = re.compile(r'[^\W\d_]', re.U)
ABB = re.compile(r'(?:^|\s)(?:sig|sigg|dott|dr|mr|mrs|ms|sr|sra|st|ecc|es|prof|bzw|z|b|d|h|u|a|p|m|etc|vs|no|nr|bijv|enz|\w)\.$', re.I)
def pezzi(t):
    out = []
    for x in FINE.split(' '.join(t.split())):
        x = x.strip()
        if not x: continue
        if out and (not SENZA.search(x) or ABB.search(out[-1])): out[-1] += ' ' + x      # emoji o segni da soli restano con la frase prima; «Mr.» non chiude
        else: out.append(x)
    return out
