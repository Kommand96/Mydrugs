# Joi MATRIX, biologia — colorimetria: spettro di riflettanza -> XYZ (D65, osservatore 10°),
# CIELAB, ITA (angolo tipologico individuale, CHARDON91), sRGB lineare per il renderer.
import numpy as np
import colour

_cmf = colour.MSDS_CMFS['CIE 1964 10 Degree Standard Observer']
_d65 = colour.SDS_ILLUMINANTS['D65']
L = np.arange(400, 701, 10.0)


def tabelle(l):
    x = np.interp(l, _cmf.wavelengths, _cmf.values[:, 0])
    y = np.interp(l, _cmf.wavelengths, _cmf.values[:, 1])
    z = np.interp(l, _cmf.wavelengths, _cmf.values[:, 2])
    s = np.interp(l, _d65.wavelengths, _d65.values)
    return np.stack([x, y, z], 1), s


def XYZ(l, R):
    cmf, s = tabelle(l)
    k = 1.0 / np.trapezoid(s * cmf[:, 1], l)
    return k * np.trapezoid((s * R)[:, None] * cmf, l, axis=0)


def bianco(l):
    return XYZ(l, np.ones_like(l))


def Lab(l, R):
    xyz = XYZ(l, R); xn = bianco(l)
    f = lambda t: np.where(t > (6 / 29) ** 3, np.cbrt(t), t / (3 * (6 / 29) ** 2) + 4 / 29)
    fx, fy, fz = f(xyz / xn)
    return np.array([116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)])


def ITA(lab):
    return float(np.degrees(np.arctan2(lab[0] - 50, lab[2])))


M_SRGB = np.array([[3.2404542, -1.5371385, -0.4985314],
                   [-0.9692660, 1.8760108, 0.0415560],
                   [0.0556434, -0.2040259, 1.0572252]])


def srgb_lineare(l, R):
    """Albedo in sRGB lineare (bianco D65 -> 1,1,1)."""
    xyz = XYZ(l, R) / bianco(l)[1]
    xn = bianco(l) / bianco(l)[1]
    rgb = M_SRGB @ xyz
    return rgb / (M_SRGB @ xn)


def pesi_canali(l):
    """Peso di ogni lunghezza d'onda in ciascun canale R, G, B lineare (per mediare grandezze
    spettrali come la distanza di diffusione)."""
    cmf, s = tabelle(l)
    W = (M_SRGB @ cmf.T).T * s[:, None]
    W = np.clip(W, 0, None)
    return W / W.sum(0, keepdims=True)


def srgb8(rgb_lin):
    c = np.clip(rgb_lin, 0, 1)
    c = np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
    return (c * 255 + 0.5).astype(int)
