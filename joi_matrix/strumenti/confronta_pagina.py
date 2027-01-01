# Joi MATRIX — confronto tra la versione nella pagina (WebGL2) e la resa di Cycles, stessa camera.
#
# Misure: ΔE2000 pixel per pixel sulla pelle visibile (maschera prodotta dalla pagina con
# ?modo=maschera, erosa di 3 pixel), colore Lab medio della pelle nelle due rese, SSIM della
# luminanza (finestra gaussiana σ 1,5, Wang et al. 2004) sull'immagine intera e sulla pelle.
# Uso: python confronta_pagina.py cycles.png pagina.png maschera.png risultato.json
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage
import colour

cy = np.asarray(Image.open(sys.argv[1]).convert('RGB'), float) / 255
pg = np.asarray(Image.open(sys.argv[2]).convert('RGB'), float) / 255
mk = np.asarray(Image.open(sys.argv[3]).convert('L'), float) / 255 > 0.5
assert cy.shape == pg.shape, (cy.shape, pg.shape)
mk = ndimage.binary_erosion(mk, iterations=3)


def lab(rgb):
    return colour.XYZ_to_Lab(colour.sRGB_to_XYZ(rgb))


Lc, Lp = lab(cy), lab(pg)
dE = colour.delta_E(Lc, Lp, method='CIE 2000')


def ssim(a, b, s=1.5):
    C1, C2 = 0.01 ** 2, 0.03 ** 2
    f = lambda x: ndimage.gaussian_filter(x, s)
    ma, mb = f(a), f(b)
    va, vb, cab = f(a * a) - ma ** 2, f(b * b) - mb ** 2, f(a * b) - ma * mb
    return ((2 * ma * mb + C1) * (2 * cab + C2)) / ((ma ** 2 + mb ** 2 + C1) * (va + vb + C2))


Y = lambda rgb: rgb @ np.array([0.2126, 0.7152, 0.0722])
S = ssim(Y(cy), Y(pg))
ris = dict(
    pixel_pelle=int(mk.sum()),
    dE2000_pelle=dict(media=float(dE[mk].mean()), mediana=float(np.median(dE[mk])), p95=float(np.percentile(dE[mk], 95))),
    Lab_medio_pelle=dict(cycles=Lc[mk].mean(0).tolist(), pagina=Lp[mk].mean(0).tolist(),
                         dE2000_delle_medie=float(colour.delta_E(Lc[mk].mean(0), Lp[mk].mean(0), method='CIE 2000'))),
    ssim_luminanza=dict(immagine=float(S.mean()), pelle=float(S[mk].mean())),
    dE2000_immagine=dict(media=float(dE.mean()), mediana=float(np.median(dE))),
)
json.dump(ris, open(sys.argv[4], 'w'), indent=1)
print(json.dumps(ris, indent=1))
# mappa dell'errore per l'ispezione
Image.fromarray((np.clip(dE / 20, 0, 1) * 255).astype(np.uint8)).save(sys.argv[4].replace('.json', '_dE.png'))
