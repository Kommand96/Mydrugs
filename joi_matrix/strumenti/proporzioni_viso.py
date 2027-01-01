# Joi MATRIX — misura delle proporzioni del viso sulla mesh (metri, z in alto, davanti = -y).
#
# La superficie si rasterizza in una mappa di profondità frontale ortografica (passo 0,25 mm):
# per ogni pixel (x, z) la y del punto più avanzato, l'oggetto visibile (pelle o bulbo oculare)
# e i valori delle maschere MakeHuman (labbra, orecchie; CC0) interpolati sui triangoli.
# I punti antropometrici si cercano su questa mappa, non con indici di vertici scritti a mano:
#   rima palpebrale  pixel in cui il bulbo oculare è visibile (apertura tra le palpebre)
#   pupille          punto più avanzato di ciascun bulbo
#   labbra           maschera delle labbra: cheilion, bordi delle labbra
#   profilo mediano  colonna x = 0: pronasale, subnasale (massima concavità tra punta del naso e
#                    labbro superiore), stomion, pogonion, menton, glabella
#   ali del naso     salto di profondità più ripido tra ala e guancia
#   zigomi, mandibola  silhouette frontale davanti all'orecchio (orecchie escluse)
# Il rapporto aureo (1,618) e i canoni neoclassici (terzi e quinti uguali) sono ipotesi
# estetiche, non misure validate di attrattività: qui fanno solo da riferimento dichiarato.
import os
import numpy as np
from PIL import Image

PHI = (1 + 5 ** 0.5) / 2
PASSO = 0.00025


def maschera_vertici(VT, F, data, file, n):
    im = np.asarray(Image.open(os.path.join(data, 'textures', file)).convert('L'), float) / 255
    H, W = im.shape
    val = np.zeros(n)
    for g, f in F:
        if g != 'body':
            continue
        for iv, ivt in f:
            u, v = VT[ivt]
            val[iv] = max(val[iv], im[int((1 - v) * (H - 1)), int(u * (W - 1))])
    return val


def mappa_profondita(P, tri, etichetta, valori, x0, x1, z0, z1, passo=PASSO):
    """rasterizzazione ortografica frontale. tri: (m,3) indici; etichetta: (m,) intero;
    valori: (n,k) attributi per vertice interpolati. Restituisce Y, etichette, attributi, assi."""
    nx = int((x1 - x0) / passo) + 1; nz = int((z1 - z0) / passo) + 1
    Y = np.full((nz, nx), np.inf); E = np.full((nz, nx), -1, int); A = np.zeros((nz, nx, valori.shape[1]))
    for t, e in zip(tri, etichetta):
        p = P[t]
        u = (p[:, 0] - x0) / passo; w = (p[:, 2] - z0) / passo
        i0, i1 = int(np.floor(u.min())), int(np.ceil(u.max())); j0, j1 = int(np.floor(w.min())), int(np.ceil(w.max()))
        if i1 < 0 or j1 < 0 or i0 >= nx or j0 >= nz:
            continue
        i0, j0 = max(i0, 0), max(j0, 0); i1, j1 = min(i1, nx - 1), min(j1, nz - 1)
        uu, ww = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1))
        den = (w[1] - w[2]) * (u[0] - u[2]) + (u[2] - u[1]) * (w[0] - w[2])
        if abs(den) < 1e-12:
            continue
        l1 = ((w[1] - w[2]) * (uu - u[2]) + (u[2] - u[1]) * (ww - w[2])) / den
        l2 = ((w[2] - w[0]) * (uu - u[2]) + (u[0] - u[2]) * (ww - w[2])) / den
        l3 = 1 - l1 - l2
        dentro = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        if not dentro.any():
            continue
        y = l1 * p[0, 1] + l2 * p[1, 1] + l3 * p[2, 1]
        jj, ii = ww[dentro], uu[dentro]
        meglio = y[dentro] < Y[jj, ii]
        jj, ii = jj[meglio], ii[meglio]
        Y[jj, ii] = y[dentro][meglio]; E[jj, ii] = e
        L = np.stack([l1[dentro][meglio], l2[dentro][meglio], l3[dentro][meglio]], 1)
        A[jj, ii] = L @ valori[t]
    xs = x0 + passo * np.arange(nx); zs = z0 + passo * np.arange(nz)
    return Y, E, A, xs, zs


def _triangoli(F, gruppi):
    tri, et = [], []
    for g, f in F:
        if g in gruppi:
            idx = [c[0] for c in f]
            for k in range(1, len(idx) - 1):
                tri.append((idx[0], idx[k], idx[k + 1])); et.append(gruppi[g])
    return np.array(tri), np.array(et)


def misura(P, VT, F, data, attaccatura=None, passo=PASSO, maschere=None):
    """P: vertici della base mesh (n,3) in metri, z in alto, davanti = -y; F: facce (gruppo, [(v, vt)]).
    attaccatura: z dell'attaccatura dei capelli sulla fronte (None: terzo superiore = terzo medio)."""
    n = len(P)
    if maschere is None:
        maschere = (maschera_vertici(VT, F, data, 'mpfb_lips.jpg', n), maschera_vertici(VT, F, data, 'mpfb_ears.jpg', n))
    lab, orec = maschere
    occhi = {k: np.array(sorted({c[0] for g, f in F if g == f'helper-{k}-eye' for c in f})) for k in 'lr'}
    pup = {k: P[v][np.argmin(P[v][:, 1])] for k, v in occhi.items()}
    z_p = (pup['l'][2] + pup['r'][2]) / 2
    tri, et = _triangoli(F, {'body': 0, 'helper-l-eye': 1, 'helper-r-eye': 2})
    # solo la testa (riduce il lavoro): triangoli sopra il collo
    tieni = P[tri][:, :, 2].min(1) > z_p - 0.20
    tri, et = tri[tieni], et[tieni]
    Y, E, A, xs, zs = mappa_profondita(P, tri, et, np.stack([lab, orec], 1), -0.10, 0.10, z_p - 0.16, z_p + 0.12, passo)
    pelle = E == 0
    i0 = int(np.argmin(np.abs(xs)))
    # --- rima palpebrale: dove il bulbo è visibile
    rima = {}
    for k, e in (('l', 1), ('r', 2)):
        jj, ii = np.nonzero(E == e)
        rima[k] = dict(x=(xs[ii].min(), xs[ii].max()), z=(zs[jj].min(), zs[jj].max()))
    larg_occhio = np.mean([r['x'][1] - r['x'][0] for r in rima.values()])
    alt_occhio = np.mean([r['z'][1] - r['z'][0] for r in rima.values()])
    intercantale = rima['l']['x'][0] - rima['r']['x'][1]
    biocular = rima['l']['x'][1] - rima['r']['x'][0]
    # --- labbra
    ml = pelle & (A[..., 0] > 0.5) & (zs[:, None] < z_p - 0.03)
    jj, ii = np.nonzero(ml)
    larg_bocca = xs[ii].max() - xs[ii].min()
    col = ml[:, i0]
    z_lab_giu, z_lab_su = zs[col].min(), zs[col].max()
    prof = np.where(pelle[:, i0], Y[:, i0], np.nan)          # profilo mediano y(z)
    def tra(a, b):
        return (zs > a) & (zs < b) & ~np.isnan(prof)
    def estremo(c, f):
        k = np.nonzero(c)[0][f(prof[c])]
        return zs[k], prof[k]
    h = z_lab_su - z_lab_giu
    z_sto, _ = estremo(tra(z_lab_giu + 0.2 * h, z_lab_su - 0.2 * h), np.argmax)
    z_ls, y_ls = estremo(tra(z_sto, z_lab_su + 0.003), np.argmin)                 # labrale superius
    z_li, y_li = estremo(tra(z_lab_giu - 0.003, z_sto), np.argmin)                # labrale inferius
    z_prn, y_prn = estremo(tra(z_lab_su, z_p - 0.01), np.argmin)                 # pronasale
    # subnasale: massima distanza (verso dietro) dalla corda pronasale–labrale superius
    c = tra(z_ls, z_prn)
    zz, yy = zs[c], prof[c]
    d = (zz - z_ls) * (y_prn - y_ls) - (yy - y_ls) * (z_prn - z_ls)
    d /= np.hypot(y_prn - y_ls, z_prn - z_ls)
    z_sn, y_sn = zz[np.argmin(d)], yy[np.argmin(d)]
    if abs(d.min()) < abs(d.max()):
        z_sn, y_sn = zz[np.argmax(d)], yy[np.argmax(d)]
    z_pg, y_pg = estremo(tra(z_lab_giu - 0.05, z_lab_giu - 0.004), np.argmin)     # pogonion
    # menton: punto più basso del mento, dove il profilo smette di scendere davanti
    # (sotto il pogonion, entro 15 mm dietro di esso)
    sotto = tra(z_pg - 0.04, z_pg) & (prof < y_pg + 0.015)
    k_sotto = np.nonzero(sotto)[0]
    # parte contigua al pogonion
    k_pg = int(np.argmin(np.abs(zs - z_pg)))
    k = k_pg
    while k - 1 in set(k_sotto):
        k -= 1
    z_me = zs[k]
    z_gl, y_gl = estremo(tra(z_p, z_p + 0.03), np.argmin)                        # glabella
    # --- ali del naso: in ogni riga tra subnasale e +8 mm, il salto di profondità più ripido
    x_ala = 0.0
    for j in np.nonzero((zs > z_sn + 0.001) & (zs < z_sn + 0.008))[0]:
        riga = np.where(pelle[j], Y[j], np.nan)
        ii = np.nonzero((xs > 0.006) & (xs < 0.026))[0]
        g = np.gradient(riga)[ii]
        if np.all(np.isnan(g)):
            continue
        x_ala = max(x_ala, xs[ii][np.nanargmax(g)])
    larg_naso = 2 * x_ala
    # --- zigomi e mandibola: silhouette frontale senza orecchie e davanti all'orecchio
    orecchio = pelle & (A[..., 1] > 0.2)
    y_orecchio = Y[orecchio].min() if orecchio.any() else pup['l'][1] + 0.05
    viso = pelle & ~orecchio & (Y < y_orecchio)
    def larghezza(a, b):
        jj, ii = np.nonzero(viso & ((zs > a) & (zs < b))[:, None])
        return xs[ii].max() - xs[ii].min()
    larg_zig = larghezza(z_p - 0.035, z_p - 0.005)
    larg_mand = larghezza(z_me + 0.012, z_me + 0.022)
    larg_fronte = larghezza(z_gl + 0.02, z_gl + 0.03)
    # --- attaccatura dei capelli (trichion)
    if attaccatura is None:
        z_tr = z_gl + (z_gl - z_sn)
        fonte_tr = 'scelta del modello: terzo superiore = terzo medio'
    else:
        z_tr = attaccatura
        fonte_tr = 'attaccatura del modello'
    ipd = pup['l'][0] - pup['r'][0]
    lungh = z_tr - z_me
    terzi = (z_tr - z_gl, z_gl - z_sn, z_sn - z_me)
    r = {
        'distanza_interpupillare_mm': ipd * 1000,
        'rima_palpebrale_larghezza_mm': larg_occhio * 1000,
        'rima_palpebrale_altezza_mm': alt_occhio * 1000,
        'distanza_intercantale_mm': intercantale * 1000,
        'larghezza_bioculare_mm': biocular * 1000,
        'larghezza_bocca_mm': larg_bocca * 1000,
        'larghezza_naso_mm': larg_naso * 1000,
        'larghezza_fronte_mm': larg_fronte * 1000,
        'larghezza_zigomi_mm': larg_zig * 1000,
        'larghezza_mandibola_mm': larg_mand * 1000,
        'lunghezza_viso_mm': lungh * 1000,
        'terzi_mm': [round(float(t * 1000), 2) for t in terzi],
        'labbro_superiore_mm': (z_lab_su - z_sto) * 1000,
        'labbro_inferiore_mm': (z_sto - z_lab_giu) * 1000,
        'sporgenza_naso_mm': (y_sn - y_prn) * 1000,
        'trichion': fonte_tr,
        'z': {k: round(float(v), 5) for k, v in dict(
            trichion=z_tr, glabella=z_gl, pupille=z_p, pronasale=z_prn, subnasale=z_sn, labrale_superius=z_ls,
            stomion=z_sto, labrale_inferius=z_li, pogonion=z_pg, menton=z_me).items()},
    }
    rapporti = {
        'lunghezza/larghezza viso (zigomi)': (lungh / larg_zig, PHI),
        'larghezza bocca/naso': (larg_bocca / larg_naso, PHI),
        'larghezza bioculare/bocca': (biocular / larg_bocca, PHI),
        'labbro inferiore/superiore': ((z_sto - z_lab_giu) / max(z_lab_su - z_sto, 1e-6), PHI),
        'subnasale-menton/subnasale-stomion': ((z_sn - z_me) / max(z_sn - z_sto, 1e-6), 3.0),
        'terzo medio/terzo inferiore': (terzi[1] / terzi[2], 1.0),
        'larghezza occhio/intercantale': (larg_occhio / intercantale, 1.0),
        'larghezza zigomi/occhio (quinti)': (larg_zig / larg_occhio, 5.0),
        'zigomi/mandibola': (larg_zig / larg_mand, 1.25),
    }
    r['rapporti'] = {k: {'misura': round(float(a), 3), 'riferimento': round(float(b), 3),
                         'scarto_%': round(float(100 * (a - b) / b), 1)} for k, (a, b) in rapporti.items()}
    r['riferimenti'] = ('1,618 = rapporto aureo; 3,0 = labbro superiore 1/3 del terzo inferiore; 1,0 = terzi uguali e '
                        'occhio = distanza intercantale; 5,0 = viso largo cinque occhi (canoni neoclassici); '
                        '1,25 = zigomi più larghi della mandibola (viso ovale). Ipotesi estetiche, non criteri validati.')
    r = {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()}
    r['_mappa'] = (Y, E, xs, zs)
    return r
