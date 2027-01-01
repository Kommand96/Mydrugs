# Joi MATRIX, occhio — fotorecettori: sensibilità spettrale dei pigmenti (GOV00), filtri prima della
# retina (cristallino, pigmento maculare), autoschermatura, fotoisomerizzazioni da radianza della scena.
import numpy as np
from ..registro import p, FONTI

FONTI['DARTNALL83'] = ('Dartnall HJA, Bowmaker JK, Mollon JD. Human visual pigments: microspectrophotometric results '
                       'from the eyes of seven persons. Proc R Soc Lond B 220:115-130, 1983.')
FONTI['SCHNEEWEIS95'] = ('Schneeweis DM, Schnapf JL. Photovoltage of rods and cones in the macaque retina. '
                         'Science 268:1053-1056, 1995.')

LMAX = dict(
    bastoncelli=p('fotorecettori.lambda_max.bastoncelli', 496.3, 'nm', (493, 500), 'DARTNALL83', 'misurato'),
    S=p('fotorecettori.lambda_max.S', 419.0, 'nm', (414, 424), 'DARTNALL83', 'misurato'),
    M=p('fotorecettori.lambda_max.M', 530.8, 'nm', (527, 534), 'DARTNALL83', 'misurato'),
    L=p('fotorecettori.lambda_max.L', 558.4, 'nm', (552, 564), 'DARTNALL83', 'misurato'),
)
OD_PICCO = dict(
    bastoncelli=p('fotorecettori.densita_ottica.bastoncelli', 0.35, '-', (0.3, 0.45), None, 'stimato'),
    S=p('fotorecettori.densita_ottica.S', 0.4, '-', (0.3, 0.5), None, 'stimato'),
    M=p('fotorecettori.densita_ottica.M', 0.5, '-', (0.3, 0.5), None, 'stimato', 'fovea'),
    L=p('fotorecettori.densita_ottica.L', 0.5, '-', (0.3, 0.5), None, 'stimato', 'fovea'),
)
AREA = dict(   # area di raccolta efficace, µm^2
    bastoncelli=p('fotorecettori.area_raccolta.bastoncelli', 1.0, 'µm^2', (0.7, 1.7), 'SCHNEEWEIS95', 'misurato'),
    cono=p('fotorecettori.area_raccolta.coni', 0.37, 'µm^2', (0.2, 0.6), 'SCHNEEWEIS95', 'misurato'),
)
RESA_QUANTICA = p('fotorecettori.resa_quantica_isomerizzazione', 0.67, '-', (0.6, 0.7), 'LAMB04', 'misurato')
D_CRIST_400 = p('occhio.cristallino.densita_400nm', 1.0, 'unità di densità', (0.6, 1.5), None, 'stimato', 'adulta giovane')
D_MACULA = p('occhio.pigmento_maculare.densita_picco', 0.35, 'unità di densità a 460 nm', (0.1, 0.8), None, 'stimato')


def govardovskii(l, lmax):
    """Nomogramma A1 di Govardovskii et al. 2000 (banda alfa + banda beta), normalizzato a 1."""
    l = np.asarray(l, float)
    x = lmax / l
    a = 0.8795 + 0.0459 * np.exp(-(lmax - 300) ** 2 / 11940.0)
    alfa = 1.0 / (np.exp(69.7 * (a - x)) + np.exp(28.0 * (0.922 - x)) + np.exp(-14.9 * (1.104 - x)) + 0.674)
    lmb = 189 + 0.315 * lmax
    bb = -40.5 + 0.195 * lmax
    beta = 0.26 * np.exp(-((l - lmb) / bb) ** 2)
    return alfa + beta


def trasmissione_preretinica(l, fovea=True):
    l = np.asarray(l, float)
    d = D_CRIST_400 * np.exp(-np.clip(l - 400, 0, None) / 25.0) * (l >= 380)
    d = d + D_CRIST_400 * (l < 400) * np.exp((400 - l) / 15.0)
    if fovea:
        d = d + D_MACULA * np.exp(-0.5 * ((l - 460) / 25.0) ** 2)
    return 10 ** (-d)


def assorbanza(l, tipo):
    s = govardovskii(l, LMAX[tipo])
    return 1 - 10 ** (-OD_PICCO[tipo] * s)


def sensibilita_coni(l, normalizza=True):
    """Fondamentali dei coni (corneali, energia): trasmissione preretinica x assorbimento."""
    T = trasmissione_preretinica(l)
    out = {k: T * assorbanza(l, k) for k in ('L', 'M', 'S')}
    out['bastoncelli'] = trasmissione_preretinica(l, fovea=False) * assorbanza(l, 'bastoncelli')
    if normalizza:
        out = {k: v / v.max() for k, v in out.items()}
    return out


H_C = 6.62607015e-34 * 2.99792458e8


def isomerizzazioni(l, radianza_W_m2_sr_nm, diam_pupilla_mm, tipo, mm_per_rad=16.54):
    """R* al secondo per fotorecettore da una radianza spettrale della scena (W m^-2 sr^-1 nm^-1)."""
    l = np.asarray(l, float)
    A_pup = np.pi * (diam_pupilla_mm * 1e-3 / 2) ** 2                 # m^2
    sr_per_m2_retina = 1.0 / (mm_per_rad * 1e-3) ** 2                  # sr di scena per m^2 di retina
    E = radianza_W_m2_sr_nm * A_pup * sr_per_m2_retina                 # W m^-2 nm^-1 sulla retina
    fot = E * (l * 1e-9) / H_C                                         # fotoni s^-1 m^-2 nm^-1
    fovea = tipo != 'bastoncelli'
    T = trasmissione_preretinica(l, fovea)
    area = AREA['bastoncelli' if tipo == 'bastoncelli' else 'cono'] * 1e-12
    # area di raccolta già comprende l'assorbimento al picco: si usa la forma spettrale relativa
    a_rel = assorbanza(l, tipo) / assorbanza(np.array([LMAX[tipo]]), tipo)
    return float(np.trapezoid(fot * T * a_rel * area, l))
