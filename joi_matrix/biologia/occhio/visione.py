# Joi MATRIX, occhio — la catena della visione di Joi, dall'immagine della scena agli impulsi del
# nervo ottico: spettro della scena -> pupilla -> ottica (PSF per classe di cono, con aberrazione
# cromatica) -> fotoisomerizzazioni -> fototrasduzione (L, M, S) -> retina -> gangliari.
# Pensata per le immagini della telecamera di MuJoCo (sRGB lineare) a bassa risoluzione.
import numpy as np
import colour
from scipy.signal import fftconvolve
from scipy.ndimage import zoom
from . import ottica, fotorecettori as fr, fototrasduzione as ft, pupilla as pu, retina as rt

_B = colour.recovery.MSDS_BASIS_FUNCTIONS_sRGB_MALLETT2019
L_NM = np.arange(400, 701, 10.0)
BASE = np.stack([np.interp(L_NM, _B.wavelengths, _B.values[:, i]) for i in range(3)], 1)   # riflettanze
_d65 = colour.SDS_ILLUMINANTS['D65']
D65 = np.interp(L_NM, _d65.wavelengths, _d65.values)
from colour.colorimetry import SDS_LEFS_PHOTOPIC
V = np.interp(L_NM, SDS_LEFS_PHOTOPIC['CIE 1924 Photopic Standard Observer'].wavelengths,
              SDS_LEFS_PHOTOPIC['CIE 1924 Photopic Standard Observer'].values)


def radianza_per_unita(luminanza_bianco):
    """Fattore che trasforma riflettanza x D65 relativa in radianza (W m^-2 sr^-1 nm^-1) con il bianco
    alla luminanza indicata (cd/m^2)."""
    Lv1 = 683.0 * np.trapezoid(D65 * V, L_NM)
    return luminanza_bianco / Lv1


class Occhio:
    def __init__(self, campo_gradi=8.0, pixel=96, accomodazione=0.0):
        self.campo = campo_gradi
        self.n = pixel
        self.gpp = campo_gradi / pixel
        self.A = accomodazione
        self.pupilla = pu.RiflessoPupillare(5.0)
        self.coni = {k: ft.Fotorecettori('coni', pixel * pixel) for k in 'LMS'}
        self.retina = rt.Retina((pixel, pixel), self.gpp)
        self.t = 0.0
        self._psf = {}
        # R*/s per cono per unità di radianza di ciascuna funzione base (riflettanza x D65)
        self._D = None

    def _kernel(self, tipo, D):
        chiave = (tipo, round(D, 1))
        if chiave not in self._psf:
            s = fr.sensibilita_coni(np.arange(430, 691, 20.0))[tipo] * np.interp(np.arange(430, 691, 20.0), L_NM, D65)
            I, pix = ottica.psf_policromatica(D, pesi=s, A=self.A, N=48, pad=4)
            k = zoom(I, pix / 60 / self.gpp, order=1)
            m = max(3, (k.shape[0] // 2) * 2 + 1)
            if k.shape[0] > 15:
                c = k.shape[0] // 2; k = k[c - 7:c + 8, c - 7:c + 8]
            self._psf[chiave] = k / k.sum()
        return self._psf[chiave]

    def _isomerizzazioni(self, D, fatt):
        out = {}
        for tipo in 'LMS':
            v = []
            for i in range(3):
                rad = fatt * BASE[:, i] * D65
                v.append(fr.isomerizzazioni(L_NM, rad, D, tipo))
            out[tipo] = np.array(v)
        return out

    def vedi(self, img_lineare, luminanza_bianco=200.0, dt=0.01, rng=np.random.default_rng(0)):
        """img_lineare: (n, n, 3) in sRGB lineare [0,1]. Restituisce impulsi delle gangliari e stato."""
        fatt = radianza_per_unita(luminanza_bianco)
        Y = (img_lineare @ np.array([0.2126, 0.7152, 0.0722])).mean() * luminanza_bianco
        D = self.pupilla.passo(dt, max(Y, 1e-4), self.t)
        iso = self._isomerizzazioni(D, fatt)
        corr = {}
        for tipo in 'LMS':
            phi = img_lineare @ iso[tipo]                         # R*/s per pixel prima dell'ottica
            phi = fftconvolve(phi, self._kernel(tipo, D), mode='same')
            corr[tipo] = self.coni[tipo].passo(dt, np.maximum(phi, 0).ravel()).reshape(self.n, self.n)
        # canale di luminanza per le midget (L+M) e opponente (L-M) come contrasto locale
        lum = 2 * corr['L'] + corr['M']
        rif = fftconvolve(lum, np.ones((9, 9)) / 81, mode='same')
        imp = self.retina.passo(dt, lum, rif, rng)
        self.t += dt
        return dict(impulsi=imp, pupilla_mm=D, correnti=corr)
