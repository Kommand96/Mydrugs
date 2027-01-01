# Joi MATRIX — ricerca dei pesi dei bersagli del viso verso canoni estetici dichiarati.
#
# Obiettivo: somma pesata di log(misura/riferimento)^2 sui rapporti di proporzioni_viso.py
# (rapporto aureo, terzi e quinti), più una penalità che tiene i pesi vicini alle scelte di
# partenza di forma_base.VISO (i tratti richiesti: occhi grandi, labbra piene, zigomi alti...).
# Limiti: i cursori MakeHuman (|peso| <= 1) e intervalli più stretti dove un tratto richiesto
# va mantenuto. I canoni sono ipotesi estetiche: il risultato è «calibrato» su di essi, non
# «validato». Scrive strumenti/viso_joi.json (letto da forma_base.forma).
# Uso: python ottimizza_viso.py MPFB_DATA [valutazioni]
import sys, os, json, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forma_base, proporzioni_viso

DATA = sys.argv[1]
MAXV = int(sys.argv[2]) if len(sys.argv) > 2 else 400

# (bersaglio, minimo, massimo); il punto di partenza è forma_base.VISO (0 se assente)
LIBERI = [
    ('eyes/eye-scale-incr', 0.0, 1.0),
    ('eyes/eye-height2-incr', 0.0, 1.0),
    ('eyes/eye-trans-in', -0.6, 0.0),                     # solo verso l'esterno (distanza interpupillare)
    ('mouth/mouth-scale-horiz-incr', -0.5, 1.0),
    ('mouth/mouth-trans-down', -0.5, 0.5),
    ('nose/nose-scale-horiz-decr', 0.0, 1.0),
    ('mouth/mouth-upperlip-volume-incr', 0.2, 0.8),        # labbra piene: mai sotto 0,2
    ('mouth/mouth-lowerlip-volume-incr', 0.2, 1.0),
    ('head/head-scale-horiz-decr', 0.0, 0.6),
    ('chin/chin-width-decr', -0.6, 0.6),
    ('chin/chin-height-decr', -0.5, 0.5),
    ('cheek/cheek-bones-incr', 0.3, 1.0),                  # zigomi alti: mai sotto 0,3
]
OBIETTIVI = {   # rapporto -> peso nell'obiettivo
    'larghezza occhio/intercantale': 1.0,
    'larghezza bocca/naso': 1.0,
    'larghezza bioculare/bocca': 1.0,
    'labbro inferiore/superiore': 1.0,
    'subnasale-menton/subnasale-stomion': 0.5,
    'terzo medio/terzo inferiore': 0.5,
    'larghezza zigomi/occhio (quinti)': 0.5,
    'zigomi/mandibola': 0.5,
    'lunghezza/larghezza viso (zigomi)': 0.3,
}
LAMBDA = 0.05
# plausibilità anatomica: i canoni non devono spingere fuori dall'intervallo umano
# (distanza interpupillare delle donne adulte: circa 57-68 mm; valore indicativo, tipo «stimato»)
IPD_MIN_MM = 58.0

V0, VT, F = forma_base.carica(DATA)
forma_base.macro(V0, DATA)
n = len(V0)
MASCHERE = (proporzioni_viso.maschera_vertici(VT, F, DATA, 'mpfb_lips.jpg', n),
            proporzioni_viso.maschera_vertici(VT, F, DATA, 'mpfb_ears.jpg', n))
x0 = np.array([forma_base.VISO.get(k, 0.0) for k, _, _ in LIBERI])
lim = [(a, b) for _, a, b in LIBERI]
x0 = np.clip(x0, [a for a, _ in lim], [b for _, b in lim])


def pesi(x):
    w = dict(forma_base.VISO)
    for (k, _, _), v in zip(LIBERI, x):
        w[k] = float(v)
    return w


def valuta(x, passo=0.00025):
    V, _, _, _ = forma_base.forma(DATA, pesi(x), base=(V0, VT, F))
    P = forma_base.converti(V)
    r = proporzioni_viso.misura(P, VT, F, DATA, passo=passo, maschere=MASCHERE)
    r.pop('_mappa')
    return r


storia = []
def obiettivo(x):
    x = np.clip(x, [a for a, _ in lim], [b for _, b in lim])
    try:
        r = valuta(x)
    except Exception:
        return 10.0
    e = sum(w * np.log(r['rapporti'][k]['misura'] / r['rapporti'][k]['riferimento']) ** 2 for k, w in OBIETTIVI.items())
    e += LAMBDA * float(np.sum((x - x0) ** 2))
    e += 1000.0 * min(0.0, np.log(r['distanza_interpupillare_mm'] / IPD_MIN_MM)) ** 2
    storia.append(e)
    if len(storia) % 20 == 0:
        print(len(storia), round(min(storia), 5), flush=True)
    return e


t = time.time()
e0 = obiettivo(x0)
ris = minimize(obiettivo, x0, method='Powell', bounds=lim, options={'maxfev': MAXV, 'xtol': 0.01, 'ftol': 1e-4})
x = np.clip(ris.x, [a for a, _ in lim], [b for _, b in lim])
prima, dopo = valuta(x0, 0.00025), valuta(x, 0.00025)
out = {
    'pesi': {k: round(float(v), 3) for (k, _, _), v in zip(LIBERI, x)},
    'partenza': {k: round(float(v), 3) for (k, _, _), v in zip(LIBERI, x0)},
    'obiettivo': {'prima': round(float(e0), 5), 'dopo': round(float(ris.fun), 5), 'valutazioni': len(storia)},
    'rapporti_prima': {k: v['misura'] for k, v in prima['rapporti'].items()},
    'rapporti_dopo': {k: v['misura'] for k, v in dopo['rapporti'].items()},
    'pesi_obiettivo': OBIETTIVI, 'lambda': LAMBDA, 'ipd_min_mm': IPD_MIN_MM,
    'ipd_mm': {'prima': prima['distanza_interpupillare_mm'], 'dopo': dopo['distanza_interpupillare_mm']},
    'nota': 'pesi «calibrati» verso canoni estetici dichiarati (ipotesi), non validati',
}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'viso_joi.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
print('tempo', round(time.time() - t), 's')
