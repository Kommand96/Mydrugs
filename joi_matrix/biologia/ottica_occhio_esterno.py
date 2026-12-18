# Joi MATRIX, biologia — ottica delle superfici visibili dell'occhio: iride e sclera.
# Iride: strato limitante anteriore + stroma (fibrille di collagene che diffondono, melanociti)
# sopra l'epitelio pigmentato posteriore, che assorbe tutto (fondo nero). Niente pigmento blu:
# l'azzurro nasce dalla diffusione nello stroma povero di melanina (PROTA98, STURM08).
# Sclera: collagene denso e molto diffusivo sopra la coroide pigmentata.
import numpy as np
from .registro import p, aggiorna
from . import pigmenti as pg
from . import colore as col
from .luce_mc import simula

L = col.L
N_IRIDE = p('iride.indice_rifrazione', 1.37, '-', (1.36, 1.40), None, 'stimato', 'tessuto connettivo idratato')
N_UMORE = p('occhio.umore_acqueo.indice', 1.3374, '-', None, 'NAVARRO85', 'misurato')
G_IRIDE = p('iride.anisotropia_g', 0.6, '-', (0.3, 0.8), None, 'ipotesi', 'fibrille piccole: diffusione poco in avanti')
SPESS_ABL = p('iride.strato_anteriore.spessore', 30.0, 'µm', (10, 40), None, 'stimato')
SPESS_STROMA = p('iride.stroma.spessore', 330.0, 'µm', (250, 450), None, 'stimato')
ABL_X = p('iride.strato_anteriore.melanina_x_stroma', 8.0, 'x', (1, 10), 'PROTA98', 'ipotesi',
          'negli occhi scuri lo strato anteriore è il più pigmentato')
MUS_STROMA_500 = p('iride.stroma.mus_ridotto_500nm', 30.0, 'cm^-1', (20, 150), None, 'ipotesi',
                   'scelto perché l\'iride senza melanina sia azzurra e chiara (vedi validazione)')
ESP_STROMA = p('iride.stroma.esponente_scattering', 2.8, '-', (2, 4), None, 'ipotesi',
               'tra Rayleigh (4) e fibre più grandi (1-2)')


SANGUE_IRIDE = p('iride.stroma.sangue', 0.015, 'frazione di volume', (0.005, 0.03), None, 'ipotesi',
                  'vasi radiali dello stroma')


MUS_ABL_500 = p('iride.strato_anteriore.mus_ridotto_500nm', 100.0, 'cm^-1', (50, 400), None, 'ipotesi',
                'melanociti e fibroblasti fitti: diffusione quasi neutra')


def spettro_iride(melanina=None, feu=None, fotoni=20000, genotipo=pg.GENOTIPO):
    m = pg.melanina_iride(genotipo) if melanina is None else melanina
    feu = pg.frazione_eumelanina_iride(genotipo) if feu is None else feu
    Rd = []
    for l in L:
        base = pg.mu_fondo(l) * 0.5 + SANGUE_IRIDE * pg.mu_sangue(np.array([l]), 0.85)[0]
        mm = pg.mu_melanina(l, feu)
        mus = MUS_STROMA_500 * (l / 500) ** -ESP_STROMA / (1 - G_IRIDE)
        mus_abl = mus + MUS_ABL_500 * (l / 500) ** -1.0 / (1 - G_IRIDE)
        r = simula([SPESS_ABL * 1e-4, SPESS_STROMA * 1e-4],
                   [min(0.5, ABL_X * m) * mm + base, min(0.5, m) * mm + base], [mus_abl, mus], [G_IRIDE] * 2,
                   n=N_IRIDE, n_fuori=N_UMORE, fotoni=fotoni, nr=10)
        Rd.append(r['Rd'])
    return np.array(Rd)


def spettro_sclera(fotoni=20000):
    spess = p('sclera.spessore', 0.5, 'mm', (0.4, 0.7), None, 'stimato')
    mus500 = p('sclera.mus_ridotto_500nm', 250.0, 'cm^-1', (150, 400), None, 'stimato', 'collagene denso e disordinato')
    sang = p('sclera.sangue_episclera', 0.003, 'frazione di volume', (0.001, 0.01), None, 'ipotesi')
    Rd = []
    for l in L:
        mua = pg.mu_fondo(l) * 0.3 + sang * pg.mu_sangue(np.array([l]), 0.8)[0]
        r = simula([spess * 0.1], [mua], [mus500 * (l / 500) ** -1.0 / 0.1], [0.9], n=1.376,
                   fotoni=fotoni, nr=10)
        Rd.append(r['Rd'])
    return np.array(Rd)


def calibra_iride(fotoni=15000):
    bers = p('bersaglio.iride.L_marrone_scuro', 28.0, 'CIELAB L*', (22, 35), None, 'ipotesi',
             'marrone scuro richiesto; valore indicativo')
    m = pg.melanina_iride()
    for it in range(10):
        lab = col.Lab(L, spettro_iride(melanina=m, fotoni=fotoni))
        print(f'  iride {it}: melanina {m:.4f} -> Lab {lab.round(1)}')
        if abs(lab[0] - bers) < 0.5:
            break
        m = min(0.5, m * np.exp(0.08 * (lab[0] - bers)))
    pg.IRIDE_MARRONE = m
    aggiorna('iride.melanina_stroma_marrone', m, 'calibrato', f'calibrata su L* {bers} (marrone scuro)')
    return m, lab
