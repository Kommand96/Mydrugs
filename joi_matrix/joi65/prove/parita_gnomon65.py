"""Prova di parità, lato Python: passa i passi di parita_gnomon65.js al gnomon vero (wheel 1.4.0) tramite previsione65.py.
Uso: python3 parita_gnomon65.py passi.json uscita.json  (con la wheel di gnomon in sys.path) — GPL-3.0"""
import json, math, os, statistics, sys, tempfile, zipfile
QUI = os.path.dirname(os.path.abspath(__file__))
WHL = tempfile.mkdtemp()      # gnomon legge file propri dal disco: la wheel va estratta, non importata come zip
zipfile.ZipFile(os.path.join(QUI, '..', 'vendor', 'gnomon_forecast-1.4.0-py3-none-any.whl')).extractall(WHL)
sys.path.insert(0, WHL)
sys.path.insert(0, os.path.join(QUI, '..'))
import gnomon
from gnomon.forecast_adapter import point_error_metrics
from previsione65 import Previsore

passi = json.load(open(sys.argv[1]))
uscita = {'gnomon': gnomon.__file__, 'aritmetica': [], 'passi': []}
for xs in passi['aritmetica']:
    xs = [float(x) for x in xs]   # JSON scrive 1e21 come intero: in JS è un double, quindi anche qui
    uscita['aritmetica'].append({'fsum': math.fsum(xs), 'media': statistics.mean(xs),
                                 'metriche': point_error_metrics(list(zip(xs, xs[::-1])))})
cartella = tempfile.mkdtemp()
P = Previsore(os.path.join(cartella, 'a'))
n_salv = 0
for p in passi['passi']:
    if p['op'] == 'prevedi':
        uscita['passi'].append(json.loads(P.prevedi(json.dumps(p['arg']))))
    elif p['op'] == 'osserva':
        uscita['passi'].append(json.loads(P.osserva(json.dumps(p['arg']))))
    elif p['op'] == 'riassunto':
        r = json.loads(P.riassunto()); uscita['passi'].append({'serie': r['serie'], 'orologio': r['orologio']})
    elif p['op'] == 'salva':      # salva e riapri in una cartella nuova, come un ricaricamento della pagina
        stato, db = P.esporta(); n_salv += 1
        P = Previsore(os.path.join(cartella, 's%d' % n_salv)); P.importa(stato, db)
        uscita['passi'].append({'salvato': True})
json.dump(uscita, open(sys.argv[2], 'w'))
