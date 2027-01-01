# Joi MATRIX, pelle — ricambio dell'epidermide (Gate 3): compartimenti di cheratinociti
# staminali -> amplificanti -> spinosi -> granulosi -> corneociti -> desquamazione.
import numpy as np
from scipy.integrate import solve_ivp
from ..registro import p

PAR = dict(
    div_staminali=p('ricambio.divisione_staminali', 1 / 300.0, '1/h', (1 / 600, 1 / 150), 'WEINSTEIN84', 'stimato'),
    div_amplificanti=p('ricambio.divisione_amplificanti', 1 / 60.0, '1/h', (1 / 120, 1 / 40), 'WEINSTEIN84', 'stimato',
                       'ciclo cellulare di circa 2-3 giorni'),
    divisioni_amplificanti=p('ricambio.generazioni_amplificanti', 3, '-', (2, 5), 'WEINSTEIN84', 'ipotesi'),
    uscita_basale=p('ricambio.tempo_basale_spinoso', 1 / 120.0, '1/h', None, None, 'stimato'),
    spinoso_granuloso=p('ricambio.tempo_spinoso', 1 / 250.0, '1/h', None, 'SKIN-03', 'stimato'),
    granuloso_corneo=p('ricambio.tempo_granuloso', 1 / 70.0, '1/h', None, 'SKIN-03', 'stimato'),
    desquamazione=p('ricambio.desquamazione_per_strato', None, '1/h', None, 'SKIN-03', 'calibrato',
                    'scelta perché a regime lo strato corneo dell\'avambraccio abbia 16 strati di cellule'),
)
STRATI_CORNEO = p('bersaglio.strati_corneo_avambraccio', 16, 'strati di cellule', (12, 20), 'SKIN-03', 'stimato')
CELLULE_PER_STRATO = 1.0     # normalizzazione: una unità = uno strato di cellule su un'area di riferimento


def derivate(t, y, P):
    S, A, Sp, G, C = y
    # le staminali si autorinnovano (asimmetria): producono amplificanti al tasso di divisione
    dA_in = P['div_staminali'] * S * 2 ** P['divisioni_amplificanti']
    return [0.0,
            dA_in - P['uscita_basale'] * A,
            P['uscita_basale'] * A - P['spinoso_granuloso'] * Sp,
            P['spinoso_granuloso'] * Sp - P['granuloso_corneo'] * G,
            P['granuloso_corneo'] * G - P['desquamazione'] * C]


def regime(P=None):
    P = dict(PAR) if P is None else P
    S = 1.0
    flusso = P['div_staminali'] * S * 2 ** P['divisioni_amplificanti']
    A = flusso / P['uscita_basale']; Sp = flusso / P['spinoso_granuloso']; G = flusso / P['granuloso_corneo']
    if P['desquamazione'] is None:
        # strati di corneo: normalizzati sullo strato basale (una unità di S + A = uno strato basale)
        scala = STRATI_CORNEO / 1.0
        P['desquamazione'] = flusso / (scala * (S + A) / (S + A))
    C = flusso / P['desquamazione']
    return dict(S=S, A=A, spinosi=Sp, granulosi=G, corneo=C, flusso=flusso, P=P)


def tempo_transito(P=None):
    """Tempo medio (giorni) dalla nascita di una cellula amplificante alla desquamazione."""
    r = regime(P); P = r['P']
    ore = 1 / P['uscita_basale'] + 1 / P['spinoso_granuloso'] + 1 / P['granuloso_corneo'] + 1 / P['desquamazione']
    return ore / 24.0, r


def dopo_danno(frazione_corneo_rimasta=0.2, giorni=40):
    """Recupero dello strato corneo dopo un danno (stripping): ritorno a regime."""
    r = regime(); P = r['P']
    y0 = [r['S'], r['A'], r['spinosi'], r['granulosi'], r['corneo'] * frazione_corneo_rimasta]
    sol = solve_ivp(derivate, (0, giorni * 24), y0, args=(P,), max_step=2.0, dense_output=True)
    return sol
