# Joi MATRIX, biologia — trasporto della luce Monte Carlo in tessuti a strati (come MCML, WANG95).
# Strati piani con stesso indice di rifrazione all'interno; Fresnel alla superficie con l'aria;
# fondo dell'ultimo strato: semi-infinito (spessore inf) o nero (assorbe tutto, es. epitelio
# pigmentato dell'iride). Restituisce riflettanza diffusa totale, profilo radiale e assorbimento
# per strato.
import numpy as np
import numba as nb


@nb.njit(cache=True)
def _fresnel(n1, n2, ci):
    if n1 == n2:
        return 0.0
    si = np.sqrt(max(0.0, 1 - ci * ci))
    st = n1 / n2 * si
    if st >= 1.0:
        return 1.0
    ct = np.sqrt(1 - st * st)
    rs = (n1 * ci - n2 * ct) / (n1 * ci + n2 * ct)
    rp = (n1 * ct - n2 * ci) / (n1 * ct + n2 * ci)
    return 0.5 * (rs * rs + rp * rp)


@nb.njit(cache=True)
def _fotoni(N, seme, zb, mua, mus, g, n, n_fuori, dr, nr, hist, ass, uscite):
    np.random.seed(seme)
    L = mua.shape[0]
    rsp = ((n_fuori - n) / (n_fuori + n)) ** 2
    for _ in range(N):
        w = 1.0 - rsp
        x = 0.0; y = 0.0; z = 0.0
        ux = 0.0; uy = 0.0; uz = 1.0
        k = 0
        s_res = 0.0
        while True:
            if s_res <= 0.0:
                s_res = -np.log(np.random.random() + 1e-300)
            mt = mua[k] + mus[k]
            if uz > 0:
                db = (zb[k + 1] - z) / uz
            elif uz < 0:
                db = (zb[k] - z) / uz
            else:
                db = 1e30
            s = s_res / mt
            if s > db:
                x += ux * db; y += uy * db; z += uz * db
                s_res -= db * mt
                if uz < 0 and k == 0:
                    R = _fresnel(n, n_fuori, -uz)
                    if np.random.random() <= R:
                        uz = -uz
                    else:
                        r = np.sqrt(x * x + y * y)
                        i = int(r / dr)
                        if i < nr:
                            hist[i] += w
                        else:
                            uscite[2] += w
                        uscite[0] += w
                        break
                elif uz > 0 and k == L - 1:
                    uscite[1] += w          # trasmessa o assorbita dal fondo nero
                    break
                else:
                    k += 1 if uz > 0 else -1
                continue
            x += ux * s; y += uy * s; z += uz * s
            s_res = 0.0
            dw = w * mua[k] / mt
            ass[k] += dw
            w -= dw
            # Henyey-Greenstein
            gg = g[k]
            xi = np.random.random()
            if gg != 0.0:
                t = (1 - gg * gg) / (1 - gg + 2 * gg * xi)
                ct = (1 + gg * gg - t * t) / (2 * gg)
            else:
                ct = 2 * xi - 1
            ct = min(1.0, max(-1.0, ct))
            st = np.sqrt(1 - ct * ct)
            ph = 2 * np.pi * np.random.random()
            cp = np.cos(ph); sp = np.sin(ph)
            if abs(uz) > 0.99999:
                ux = st * cp; uy = st * sp; uz = ct * (1.0 if uz > 0 else -1.0)
            else:
                tmp = np.sqrt(1 - uz * uz)
                nux = st * (ux * uz * cp - uy * sp) / tmp + ux * ct
                nuy = st * (uy * uz * cp + ux * sp) / tmp + uy * ct
                nuz = -st * cp * tmp + uz * ct
                ux = nux; uy = nuy; uz = nuz
            if w < 1e-4:
                if np.random.random() < 0.1:
                    w /= 0.1
                else:
                    break


@nb.njit(parallel=True, cache=True)
def _parallelo(N, blocchi, seme, zb, mua, mus, g, n, n_fuori, dr, nr):
    H = np.zeros((blocchi, nr))
    A = np.zeros((blocchi, mua.shape[0]))
    U = np.zeros((blocchi, 3))
    for b in nb.prange(blocchi):
        _fotoni(N // blocchi, seme + 7919 * b, zb, mua, mus, g, n, n_fuori, dr, nr, H[b], A[b], U[b])
    return H.sum(0), A.sum(0), U.sum(0)


def simula(spessori_cm, mua, mus, g, n=1.4, n_fuori=1.0, fotoni=200000, dr_cm=0.002, nr=500,
           seme=1, blocchi=16):
    """Restituisce dict con Rd (diffusa), Rsp (speculare), T (oltre il fondo), A (per strato),
    r (cm) e Rr (riflettanza per unità di area, cm^-2)."""
    zb = np.concatenate([[0.0], np.cumsum(spessori_cm)])
    zb[-1] = zb[-1] if np.isfinite(zb[-1]) else 1e9
    mua = np.asarray(mua, float); mus = np.asarray(mus, float); g = np.asarray(g, float)
    H, A, U = _parallelo(fotoni, blocchi, seme, zb, mua, mus, g, n, n_fuori, dr_cm, nr)
    Nt = (fotoni // blocchi) * blocchi
    r = (np.arange(nr) + 0.5) * dr_cm
    area = np.pi * ((np.arange(nr) + 1) ** 2 - np.arange(nr) ** 2) * dr_cm ** 2
    return dict(Rd=U[0] / Nt, Rsp=((n_fuori - n) / (n_fuori + n)) ** 2, T=U[1] / Nt, A=A / Nt,
                r=r, Rr=H / Nt / area, oltre=U[2] / Nt)
