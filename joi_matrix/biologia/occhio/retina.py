# Joi MATRIX, occhio — retina: mosaico dei coni, cellule orizzontali (surround), bipolari ON/OFF,
# gangliari midget (P) e parasol (M) con soglia e scarica (integra e spara). Uscita: impulsi del nervo ottico.
import numpy as np
from scipy.ndimage import gaussian_filter
from ..registro import p, FONTI

FONTI['WASSLE91'] = ('Wassle H, Boycott BB. Functional architecture of the mammalian retina. Physiol Rev 71:447-480, 1991.')

DENS_PICCO = p('retina.coni.densita_fovea', 199000.0, 'coni/mm^2', (100000, 324000), 'CURCIO90', 'misurato')
E2 = p('retina.coni.eccentricita_raddoppio', 1.0, 'gradi', (0.5, 2.0), 'CURCIO90', 'stimato',
       'spaziatura s(e) = s0 (1 + e/e2)')
PROP_LMS = p('retina.coni.proporzioni_LMS', (0.62, 0.31, 0.07), '-', None, 'CURCIO90', 'stimato',
             'S assenti nel centro della fovea (0,35°)')
RC = p('retina.midget.raggio_centro', 0.03, 'gradi', (0.015, 0.05), 'CRONER95', 'stimato', 'vicino alla fovea')
RS = p('retina.midget.raggio_surround', 0.18, 'gradi', (0.1, 0.4), 'CRONER95', 'stimato')
KS = p('retina.midget.forza_surround', 0.55, 'integrale surround / centro', (0.4, 0.9), 'CRONER95', 'stimato')
RC_PAR = p('retina.parasol.raggio_centro', 0.1, 'gradi', (0.05, 0.2), 'CRONER95', 'stimato')
D_SEGMENTO = p('retina.coni.diametro_segmento_interno_fovea', 2.0, 'µm', (1.5, 2.5), 'CURCIO90', 'stimato')


def spaziatura_arcmin(e_gradi, mm_per_grado=0.2886):
    s0_mm = np.sqrt(2 / (np.sqrt(3) * DENS_PICCO))
    s0 = s0_mm / mm_per_grado * 60
    return s0 * (1 + np.asarray(e_gradi) / E2)


def mosaico(campo_gradi=4.0, seme=3):
    """Mosaico esagonale con spaziatura che cresce con l'eccentricità; tipi L/M/S casuali."""
    rng = np.random.default_rng(seme)
    pts = []
    r = 0.0
    s0 = spaziatura_arcmin(0) / 60
    # anelli concentrici con passo pari alla spaziatura locale
    pts.append((0.0, 0.0))
    r = s0
    while r < campo_gradi / 2:
        s = spaziatura_arcmin(r) / 60
        n = int(2 * np.pi * r / s)
        a0 = rng.uniform(0, 2 * np.pi)
        for k in range(n):
            a = a0 + 2 * np.pi * k / n
            pts.append((r * np.cos(a), r * np.sin(a)))
        r += s * np.sqrt(3) / 2
    P = np.array(pts)
    e = np.hypot(P[:, 0], P[:, 1])
    tipo = rng.choice(3, len(P), p=PROP_LMS)
    tipo[(e < 0.175) & (tipo == 2)] = rng.choice(2, ((e < 0.175) & (tipo == 2)).sum(), p=[2 / 3, 1 / 3])
    return P, tipo


def trasferimento_midget(f_cpd):
    """Funzione di trasferimento spaziale di un campo recettivo DoG (centro-surround)."""
    return np.exp(-(np.pi * RC * f_cpd) ** 2) - KS * np.exp(-(np.pi * RS * f_cpd) ** 2)


def apertura_coni(f_cpd, mm_per_grado=0.2886):
    d_gradi = D_SEGMENTO * 1e-3 / mm_per_grado
    # apertura gaussiana equivalente (sigma = d/4)
    return np.exp(-2 * (np.pi * d_gradi / 4 * f_cpd) ** 2)


def nyquist_coni(e_gradi=0.0):
    return 60.0 / (np.sqrt(3) * spaziatura_arcmin(e_gradi))


class Retina:
    """Elaborazione su immagini di coni campionate su griglia regolare (per la visione in tempo reale):
    orizzontali -> bipolari ON/OFF -> gangliari midget (sostenute) e parasol (transitorie) che sparano."""

    def __init__(self, forma, gradi_per_pixel):
        self.gpp = gradi_per_pixel
        self.v = {k: np.zeros(forma) for k in ('mON', 'mOFF', 'pON', 'pOFF')}
        self.prec = None
        self.tau_m = p('retina.gangliari.tau_membrana', 0.02, 's', (0.01, 0.04), 'WASSLE91', 'stimato')
        self.guad = p('retina.gangliari.guadagno', 400.0, 'impulsi/s per contrasto', None, None, 'ipotesi')
        self.base = p('retina.gangliari.scarica_spontanea', 20.0, 'impulsi/s', (5, 40), 'WASSLE91', 'stimato')

    def passo(self, dt, correnti_coni, corrente_riferimento, rng=np.random.default_rng(0)):
        # segnale del cono: iperpolarizzazione relativa (contrasto) rispetto all'adattamento locale
        c = -(correnti_coni - corrente_riferimento) / np.maximum(corrente_riferimento, 1e-6)
        sc = RC / self.gpp; ss = RS / self.gpp
        centro = gaussian_filter(c, sc / np.sqrt(2))
        surround = gaussian_filter(c, ss / np.sqrt(2))
        midget = centro - KS * surround
        par = gaussian_filter(c, RC_PAR / self.gpp / np.sqrt(2)) - KS * gaussian_filter(c, 3 * RC_PAR / self.gpp / np.sqrt(2))
        transit = par - (self.prec if self.prec is not None else par)
        self.prec = par
        uscite = {}
        for k, s in (('mON', midget), ('mOFF', -midget), ('pON', transit / max(dt, 1e-3) * 0.02),
                     ('pOFF', -transit / max(dt, 1e-3) * 0.02)):
            freq = np.maximum(0, self.base + self.guad * s)
            self.v[k] += dt / self.tau_m * (freq - self.v[k])
            uscite[k] = rng.poisson(np.maximum(self.v[k], 0) * dt)
        return uscite
