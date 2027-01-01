# Joi MATRIX, occhio — ottica: occhio schematico di Navarro (NAVARRO85) con superfici asferiche,
# accomodazione, dispersione cromatica, tracciamento esatto dei raggi, fronte d'onda, PSF e MTF.
# Coordinate in mm, asse z lungo l'asse ottico, origine all'apice della cornea.
import numpy as np
from ..registro import p

# ---- indici a 589,3 nm (NAVARRO85) e dispersione ------------------------------------------------
N589 = dict(
    cornea=p('occhio.cornea.indice_589', 1.3771, '-', None, 'NAVARRO85', 'misurato'),
    acqueo=p('occhio.umore_acqueo.indice_589', 1.3374, '-', None, 'NAVARRO85', 'misurato'),
    cristallino=p('occhio.cristallino.indice_589', 1.4200, '-', None, 'NAVARRO85', 'misurato',
                  'indice equivalente omogeneo, non a gradiente'),
    vitreo=p('occhio.vitreo.indice_589', 1.3360, '-', None, 'NAVARRO85', 'misurato'),
)
SCALA_DISP = p('occhio.dispersione.scala_su_acqua', dict(cornea=1.0, acqueo=1.0, cristallino=1.0, vitreo=1.0), 'x',
               None, 'THIBOS92+ATCH05', 'ipotesi',
               'tutti i mezzi con la dispersione dell\'acqua (occhio cromatico di Thibos); NON calibrata sull\'aberrazione cromatica')


def n_acqua(l_nm):
    """Indice dell'acqua secondo l'occhio cromatico (THIBOS92): n = a + b/(λ - c), λ in µm."""
    lu = np.asarray(l_nm) / 1000.0
    return 1.320535 + 0.004685 / (lu - 0.214102)


def indice(mezzo, l_nm, A=0.0):
    n = N589[mezzo] + SCALA_DISP[mezzo] * (n_acqua(l_nm) - n_acqua(589.3))
    if mezzo == 'cristallino':
        n = n + 9e-5 * (10 * A + A * A)
    return n


LUNGHEZZA_ASSIALE = p('occhio.lunghezza_assiale', 24.0, 'mm', (22.0, 25.5), 'NAVARRO85', 'misurato',
                      'occhio emmetrope medio; donne in media un po\' più corte (~23,3)')


def superfici(A=0.0, l_nm=555.0):
    """Superfici dell'occhio con accomodazione A (diottrie), formule di NAVARRO85."""
    la = np.log(A + 1.0)
    d_cor = 0.55
    d_aq = 3.05 - 0.05 * la
    d_len = 4.0 + 0.1 * la
    S = [  # z vertice, raggio, Q, indice dopo
        dict(nome='cornea anteriore', z=0.0, R=7.72, Q=-0.26, n=indice('cornea', l_nm)),
        dict(nome='cornea posteriore', z=d_cor, R=6.50, Q=0.0, n=indice('acqueo', l_nm)),
        dict(nome='cristallino anteriore', z=d_cor + d_aq, R=10.2 - 1.75 * la, Q=-3.1316 - 0.34 * la,
             n=indice('cristallino', l_nm, A)),
        dict(nome='cristallino posteriore', z=d_cor + d_aq + d_len, R=-6.0 + 0.2294 * la, Q=-1.0 - 0.125 * la,
             n=indice('vitreo', l_nm)),
    ]
    return S


def _sag(r2, R, Q):
    c = 1.0 / R
    return c * r2 / (1 + np.sqrt(np.maximum(1e-12, 1 - (1 + Q) * c * c * r2)))


def _interseca(P, d, s):
    # Newton su f(t) = z(t) - z0 - sag(r(t))
    t = (s['z'] - P[:, 2]) / d[:, 2]
    c = 1.0 / s['R']; Q = s['Q']
    for _ in range(30):
        X = P + t[:, None] * d
        r2 = X[:, 0] ** 2 + X[:, 1] ** 2
        f = X[:, 2] - s['z'] - _sag(r2, s['R'], Q)
        den = np.sqrt(np.maximum(1e-12, 1 - (1 + Q) * c * c * r2))
        # d sag/dr = c r / den  ->  d sag/dt = (c/den) (x dx + y dy)
        df = d[:, 2] - (c / den) * (X[:, 0] * d[:, 0] + X[:, 1] * d[:, 1])
        dt = f / df
        t = t - dt
        if np.max(np.abs(dt)) < 1e-12:
            break
    X = P + t[:, None] * d
    r2 = X[:, 0] ** 2 + X[:, 1] ** 2
    den = np.sqrt(np.maximum(1e-12, 1 - (1 + Q) * c * c * r2))
    N = np.stack([-c * X[:, 0] / den, -c * X[:, 1] / den, np.ones(len(X))], 1)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    return X, t, N


def _rifrai(d, N, n1, n2):
    cosi = -(N * d).sum(1)
    N = np.where(cosi[:, None] < 0, -N, N)
    cosi = np.abs(cosi)
    eta = n1 / n2
    k = 1 - eta ** 2 * (1 - cosi ** 2)
    ok = k >= 0
    dn = eta * d + (eta * cosi - np.sqrt(np.maximum(k, 0)))[:, None] * N
    return dn / np.linalg.norm(dn, axis=1, keepdims=True), ok


def traccia(xy, l_nm=555.0, A=0.0, distanza_oggetto=np.inf, campo_gradi=(0.0, 0.0)):
    """Traccia raggi che passano per i punti xy (mm) del piano della pupilla d'entrata (z=0).
    Restituisce punto e direzione nel vitreo, cammino ottico, validità."""
    xy = np.atleast_2d(xy).astype(float)
    n = len(xy)
    z0 = -2.0
    if np.isinf(distanza_oggetto):
        ax, ay = np.radians(campo_gradi)
        d = np.tile([np.tan(ax), np.tan(ay), 1.0], (n, 1))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        P = np.column_stack([xy[:, 0] + d[:, 0] / d[:, 2] * z0, xy[:, 1] + d[:, 1] / d[:, 2] * z0, np.full(n, z0)])
        opl = np.zeros(n)
    else:
        O = np.array([0.0, 0.0, -distanza_oggetto])
        T = np.column_stack([xy, np.zeros(n)])
        d = T - O; d /= np.linalg.norm(d, axis=1, keepdims=True)
        tt = (z0 - O[2]) / d[:, 2]
        P = O + tt[:, None] * d
        opl = tt.copy()          # in aria (n=1), dall'oggetto
    n_cur = 1.0
    ok = np.ones(n, bool)
    for s in superfici(A, l_nm):
        X, t, N = _interseca(P, d, s)
        opl += n_cur * t
        d, ok2 = _rifrai(d, N, n_cur, s['n'])
        ok &= ok2
        P = X
        n_cur = s['n']
    return P, d, opl, n_cur, ok


def potenza_parassiale(l_nm=555.0, A=0.0):
    h = 0.01
    P, d, _, n_v, _ = traccia(np.array([[0.0, h]]), l_nm, A)
    u = d[0, 1] / d[0, 2]
    return -n_v * u / h * 1000.0


def mm_per_grado(l_nm=555.0, A=0.0):
    """Ingrandimento retinico: spostamento dell'immagine sulla retina per 1 grado di campo."""
    P, d, _, _, _ = traccia(np.array([[0.0, 0.0]]), l_nm, A, campo_gradi=(0.0, 1.0))
    t = (LUNGHEZZA_ASSIALE - P[0, 2]) / d[0, 2]
    return P[0, 1] + t * d[0, 1]


def fronte_onda(diam_mm, l_nm=555.0, A=0.0, distanza_oggetto=np.inf, N=64, z_retina=None):
    """Fronte d'onda (µm) sulla pupilla d'entrata, rispetto alla sfera centrata sul punto della retina
    in asse. Restituisce griglia x,y (mm), W (µm), maschera."""
    z_ret = LUNGHEZZA_ASSIALE if z_retina is None else z_retina
    r = diam_mm / 2
    g = (np.arange(N) + 0.5) / N * 2 - 1
    X, Y = np.meshgrid(g * r, g * r)
    M = X ** 2 + Y ** 2 <= r * r
    xy = np.column_stack([X[M], Y[M]])
    P, d, opl, n_v, ok = traccia(xy, l_nm, A, distanza_oggetto)
    C = np.array([0.0, 0.0, z_ret])
    Pc, dc, oplc, _, _ = traccia(np.array([[0.0, 0.0]]), l_nm, A, distanza_oggetto)
    Rref = z_ret - Pc[0, 2]
    def alla_sfera(P, d):
        Qm = P - C
        b = (d * Qm).sum(1); c = (Qm * Qm).sum(1) - Rref ** 2
        disc = np.sqrt(np.maximum(b * b - c, 0))
        t1, t2 = -b - disc, -b + disc
        return np.where(np.abs(t1) < np.abs(t2), t1, t2)
    tot = opl + n_v * alla_sfera(P, d)
    totc = oplc + n_v * alla_sfera(Pc, dc)
    W = np.full(X.shape, np.nan)
    W[M] = -(tot - totc[0]) * 1000.0        # µm; positivo = fronte d'onda in anticipo
    return X, Y, W, M & ~np.isnan(W)


def zernike_simmetrici(X, Y, W, M, r):
    rho2 = (X ** 2 + Y ** 2)[M] / r ** 2
    B = np.column_stack([np.ones(M.sum()), np.sqrt(3) * (2 * rho2 - 1), np.sqrt(5) * (6 * rho2 ** 2 - 6 * rho2 + 1)])
    c, *_ = np.linalg.lstsq(B, W[M], rcond=None)
    return dict(piston=c[0], c20=c[1], c40=c[2])


def rifrazione(diam_mm, l_nm=555.0, A=0.0, distanza_oggetto=np.inf):
    """Errore sferico equivalente (D) dal coefficiente di defocus; positivo = ipermetropia."""
    r = diam_mm / 2
    X, Y, W, M = fronte_onda(diam_mm, l_nm, A, distanza_oggetto)
    z = zernike_simmetrici(X, Y, W, M, r)
    return -4 * np.sqrt(3) * z['c20'] / r ** 2, z


def psf(diam_mm, l_nm=555.0, A=0.0, N=96, pad=6, distanza_oggetto=np.inf, defocus_D=0.0, stiles_crawford=True):
    """PSF monocromatica; restituisce immagine normalizzata (somma 1) e lato pixel in arcmin."""
    X, Y, W, M = fronte_onda(diam_mm, l_nm, A, distanza_oggetto, N=N)
    W = np.nan_to_num(W)
    r = diam_mm / 2
    if defocus_D:
        W = W + defocus_D * (X ** 2 + Y ** 2) / 2 * 1e-3 * 1e3   # D * mm^2 / 2 = µm
    amp = M.astype(float)
    if stiles_crawford:
        rho_sc = p('occhio.stiles_crawford.rho', 0.05, 'mm^-2 (log10)', (0.04, 0.07), None, 'stimato',
                   'effetto Stiles-Crawford dei coni: apodizzazione della pupilla')
        amp = amp * 10 ** (-rho_sc * (X ** 2 + Y ** 2) / 2)
    lam_mm = l_nm * 1e-6
    campo = amp * np.exp(2j * np.pi * W * 1e-3 / lam_mm)
    Np = N * pad
    F = np.fft.fftshift(np.fft.fft2(campo, (Np, Np)))
    I = np.abs(F) ** 2
    I /= I.sum()
    dx = 2 * r / N
    pix_arcmin = np.degrees(lam_mm / (Np * dx)) * 60
    return I, pix_arcmin


def mtf_radiale(I, pix_arcmin, nbin=120):
    O = np.abs(np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(I))))
    O /= O.max()
    n = I.shape[0]
    f = np.fft.fftshift(np.fft.fftfreq(n, d=pix_arcmin / 60.0))  # cicli/grado
    FX, FY = np.meshgrid(f, f)
    FR = np.hypot(FX, FY)
    bins = np.linspace(0, 80, nbin + 1)
    idx = np.digitize(FR.ravel(), bins) - 1
    m = np.array([O.ravel()[idx == i].mean() if np.any(idx == i) else np.nan for i in range(nbin)])
    return 0.5 * (bins[1:] + bins[:-1]), m


def psf_policromatica(diam_mm, pesi=None, A=0.0, L=None, **kw):
    """PSF media sulle lunghezze d'onda, pesata (default: efficienza luminosa fotopica approssimata
    dalla somma dei coni L+M, vedi fotorecettori)."""
    from .fotorecettori import sensibilita_coni
    L = np.arange(430, 691, 20.0) if L is None else L
    if pesi is None:
        s = sensibilita_coni(L)
        pesi = 2 * s['L'] + s['M']
    pesi = pesi / pesi.sum()
    tot = None
    for l, w in zip(L, pesi):
        I, pix = psf(diam_mm, l, A, **kw)
        # tutte allo stesso passo angolare: si ricampiona sulla griglia di 555 nm
        if tot is None:
            pix0 = pix; tot = np.zeros_like(I)
        if abs(pix - pix0) > 1e-9:
            from scipy.ndimage import zoom
            Z = zoom(I, pix / pix0, order=1)
            n = I.shape[0]; m = Z.shape[0]
            if m >= n:
                o = (m - n) // 2; Z = Z[o:o + n, o:o + n]
            else:
                o = (n - m) // 2; Z2 = np.zeros_like(I); Z2[o:o + m, o:o + m] = Z; Z = Z2
            I = Z / Z.sum()
        tot += w * I
    return tot, pix0
