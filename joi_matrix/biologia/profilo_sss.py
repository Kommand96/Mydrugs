# Joi MATRIX, biologia — profili di riemissione per canale (sRGB lineare) dal Monte Carlo,
# per confrontare il subsurface di Cycles con il trasporto della luce misurato (verifica_sss_cycles.py).
#
# Per ogni regione: profilo radiale R_c(r) per canale (combinazione lineare esatta dei profili
# spettrali, la stessa mappa di colore.srgb_lineare), profilo lungo una retta (LSF, ciò che si vede
# al bordo di un'ombra netta) e distanza media |x| della LSF entro 5 mm.
# Uso: python -m biologia.profilo_sss
import os, json
import numpy as np
from . import ottica_pelle as op, colore as col

OUT = os.path.join(os.path.dirname(__file__), 'risultati')
X_MAX_MM = 5.0


def mappa_canali(L):
    """K (3, nλ): rgb_lineare = K @ R(λ), per linearità di colore.srgb_lineare."""
    return np.stack([col.srgb_lineare(L, np.eye(len(L))[j]) for j in range(len(L))], 1)


def lsf(r_mm, R, x_mm):
    """proiezione su una retta di un profilo radiale (per unità di area): LSF(x) = ∫ R(√(x²+y²)) dy."""
    y = np.linspace(0, r_mm[-1], 1200)
    out = []
    for x in x_mm:
        rr = np.sqrt(x * x + y * y)
        out.append(2 * np.trapezoid(np.interp(rr, r_mm, R, right=0.0), y))
    return np.array(out)


def profili(regione, fotoni=60000):
    s = op.spettro(regione, fotoni=fotoni)
    K = mappa_canali(s['L'])
    r_mm = s['r'] * 10                                      # centro dei gusci, mm
    Rr = s['Rr'] / 100.0                                    # per cm² -> per mm²
    Rc = K @ Rr                                             # (3, nr), per mm²
    x = np.linspace(0, X_MAX_MM, 251)
    L_ = np.stack([lsf(r_mm, Rc[c], x) for c in range(3)])
    em = [float(np.trapezoid(L_[c] * x, x) / np.trapezoid(L_[c], x)) for c in range(3)]
    tot = [float(np.trapezoid(Rc[c] * 2 * np.pi * r_mm, r_mm)) for c in range(3)]
    return dict(albedo_srgb_lineare=(K @ s['Rd']).tolist(), integrale_profilo=tot,
                media_x_lsf_mm=em, x_mm=x.tolist(), lsf=L_.tolist(), r_mm=r_mm.tolist(), R_canali=Rc.tolist())


if __name__ == '__main__':
    op.carica_calibrazione()
    d = {reg: profili(reg) for reg in ('viso', 'labbra')}
    for reg, v in d.items():
        print(reg, 'albedo', np.round(v['albedo_srgb_lineare'], 4), 'E|x| mm', np.round(v['media_x_lsf_mm'], 4))
    json.dump(d, open(os.path.join(OUT, 'profilo_sss.json'), 'w'))
