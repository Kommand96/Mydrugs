# Joi MATRIX — capelli: caschetto (bob) ondulato con taglio netto e frangia, castani.
#
# Costruzione geometrica, metri, z in alto, davanti = -y:
#   1. ciocche guida: dalla radice (sulla cute) seguono un campo di pettinatura tangente al cranio
#      (dal vortice in alto dietro verso il basso e verso fuori; davanti al centro in avanti per la
#      frangia, ai lati davanti spostate verso le tempie), a una distanza dalla cute che cresce con
#      lo strato (volume della chioma);
#   2. dove la cute diventa verticale la ciocca cade per gravità, sempre fuori dalla pelle;
#   3. taglio netto: la ciocca finisce alla quota del taglio (mento) o della frangia (sopra le
#      sopracciglia), con una piccola variazione e le punte appena rivolte all'interno;
#   4. onde a S nella parte che cade, con fase coerente tra ciocche vicine (ciocche ondulate);
#   5. capelli figli attorno a ogni guida, che si raccolgono verso la punta (ciocche), con un po'
#      di crespo; ogni punto viene spinto fuori dalla pelle se ci entra.
# Il colore è nel materiale (Principled Hair, melanina 0,62, rossore 0,28 da biologia/pigmenti).
import math
import numpy as np


def liscio(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Chioma:
    def __init__(self, vicino, centro, semiassi, z_frangia, z_taglio, x_frangia=0.058, rng=None):
        """vicino(p) -> (punto, normale) sulla pelle più vicino a p."""
        self.vicino = vicino
        self.c = np.asarray(centro, float); self.ab = np.asarray(semiassi, float)
        self.z_frangia, self.z_taglio, self.x_frangia = z_frangia, z_taglio, x_frangia
        self.vortice = self.c + np.array([0.0, 0.45 * self.ab[1], 0.92 * self.ab[2]])
        self.rng = rng or np.random.default_rng(3)

    def e_frangia(self, r0):
        return abs(r0[0]) < self.x_frangia and r0[1] < self.vortice[1] - 0.035

    def campo(self, p, nor, frangia):
        """direzione di pettinatura tangente alla cute."""
        if frangia:
            d = np.array([0.35 * np.sign(p[0]) * min(1, abs(p[0]) / self.x_frangia) ** 2, -1.0, -0.35])
        else:
            dv = p - self.vortice; dv[2] = 0
            d = dv / (np.linalg.norm(dv) + 1e-9) + np.array([0, 0, -0.8])
            if p[1] < self.c[1] and abs(p[0]) >= self.x_frangia:     # davanti ai lati: verso le tempie
                d = d + np.array([1.4 * np.sign(p[0]), 0.25, -0.4])
            oriz = np.array([nor[0], nor[1], 0.0]); oriz /= np.linalg.norm(oriz) + 1e-9
            if oriz[1] < -0.55 and p[2] < self.z_frangia + 0.02:
                # sulla fronte o sul viso: solo di lato, mai in giù davanti al viso
                d = np.array([np.sign(p[0]) if p[0] != 0 else 1.0, 0.3, 0.05])
        return self._proietta(d, nor)

    def _proietta(self, d, nor):
        d = d - nor * np.dot(d, nor)
        n = np.linalg.norm(d)
        return d / n if n > 1e-9 else np.array([0, 0, -1.0])

    def taglio(self, p, frangia):
        if frangia:
            # frangia dritta al centro, che ai lati scende in tendina verso gli zigomi
            return self.z_frangia - 0.030 * liscio(0.70 * self.x_frangia, 1.25 * self.x_frangia, abs(p[0]))
        dav = -(p[1] - self.c[1]) / (np.hypot(p[0], p[1] - self.c[1]) + 1e-9)
        return self.z_taglio - 0.006 * max(0.0, dav)               # appena più lungo davanti

    def guida(self, r0, n0, strato, fase, passo=0.004, max_passi=90):
        frangia = self.e_frangia(r0)
        off = (0.0012 + (0.0035 if frangia else 0.010) * strato)
        P = [r0 + n0 * 0.0003]
        p = r0.copy(); cade = False; s = 0.0; s_caduta = None
        z_fine = self.taglio(r0, frangia) + self.rng.normal(0, 0.0012)
        for _ in range(max_passi):
            loc, nor = self.vicino(p)
            loc = np.asarray(loc); nor = np.asarray(nor)
            if not cade:
                oriz = np.array([nor[0], nor[1], 0.0]); oriz /= np.linalg.norm(oriz) + 1e-9
                if (not frangia) and oriz[1] < -0.6 and p[2] < self.z_frangia + 0.06 and s > 0.01:
                    break                     # una ciocca laterale sulla fronte finisce sotto la frangia
                d = self.campo(p, nor, frangia)
                # la ciocca cade quando la cute è quasi verticale e il campo punta in basso
                oriz = np.array([nor[0], nor[1], 0.0]); oriz /= np.linalg.norm(oriz) + 1e-9
                di_lato = oriz[1] > -0.55                       # la cute non guarda in avanti
                if (not frangia) and di_lato and nor[2] < 0.25 and d[2] < -0.5 and p[2] < self.c[2] + 0.3 * self.ab[2]:
                    cade = True; s_caduta = s
            if cade:
                d = np.array([0, 0, -1.0])
            q = p + d * passo
            l2, n2 = self.vicino(q); l2 = np.asarray(l2); n2 = np.asarray(n2)
            h = np.dot(q - l2, n2)
            voluto = off * liscio(0.0, 0.03, s + passo)
            if h < voluto:
                q = q + n2 * (voluto - h)
            s += np.linalg.norm(q - p); p = q
            P.append(p.copy())
            if p[2] <= z_fine:
                break
        P = np.array(P)
        if s_caduta is None:
            s_caduta = s
        # onde a S nella parte che cade (e appena accennate nella frangia)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        fuori = P[:, :2] - self.c[:2]; fuori = fuori / (np.linalg.norm(fuori, axis=1, keepdims=True) + 1e-9)
        e1 = np.c_[fuori, np.zeros(len(P))]; e2 = np.c_[-fuori[:, 1], fuori[:, 0], np.zeros(len(P))]
        if frangia:
            A = 0.0015 * liscio(0.03, 0.06, L)
            lam = 0.05
        else:
            A = 0.0075 * liscio(s_caduta - 0.01, s_caduta + 0.05, L)
            lam = 0.068
        ph = 2 * np.pi * (L - s_caduta) / lam + fase
        P = P + A[:, None] * (0.9 * np.sin(ph)[:, None] * e1 + 0.45 * np.cos(ph)[:, None] * e2)
        # punte del taglio netto appena rivolte all'interno (ultimo 1,5 cm)
        if not frangia:
            k = liscio(L[-1] - 0.015, L[-1], L)
            P = P - (0.004 * k)[:, None] * e1
        return P, frangia

    def collisione(self, P, margine=0.0007):
        for i in range(1, len(P)):
            loc, nor = self.vicino(P[i]); loc = np.asarray(loc); nor = np.asarray(nor)
            h = np.dot(P[i] - loc, nor)
            if h < margine:
                P[i] = P[i] + nor * (margine - h)
        return P


def ricampiona(P, n):
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t = np.linspace(0, L[-1], n)
    return np.stack([np.interp(t, L, P[:, k]) for k in range(3)], 1)


def genera(chioma, radici, normali, n_guide, figli, punti=28, rng=None):
    """restituisce (curve (N, punti, 3), raggi (N, punti), guide (G, punti, 3), frangia_guida (G,))."""
    rng = rng or np.random.default_rng(5)
    # guide: sottoinsieme ben distribuito delle radici (campionamento a distanza minima)
    idx = rng.permutation(len(radici))
    scelte = []
    occupato = []
    dmin = math.sqrt(0.03 / n_guide) * 0.8               # area con radici ~0,03 m²
    for i in idx:
        if len(scelte) >= n_guide:
            break
        if occupato and np.min(np.linalg.norm(np.array(occupato) - radici[i], axis=1)) < dmin:
            continue
        scelte.append(i); occupato.append(radici[i])
    scelte = np.array(scelte)
    # fase delle onde: funzione liscia della posizione (ciocche vicine ondulano insieme)
    def fase(p):
        th = math.atan2(p[0], -(p[1] - chioma.c[1]))
        return 3.0 * th + 1.2 * math.sin(5 * th + 1.0) + 25 * (p[2] - chioma.c[2])
    guide, fr, strati = [], [], []
    for i in scelte:
        st = rng.random()
        P, f = chioma.guida(radici[i], normali[i], st, fase(radici[i]))
        guide.append(chioma.collisione(ricampiona(P, punti))); fr.append(f); strati.append(st)
    guide = np.array(guide); fr = np.array(fr)
    G0 = guide[:, 0]
    # figli: radici restanti, ciascuna legata alla guida più vicina
    sel = np.setdiff1d(np.arange(len(radici)), scelte)
    if figli is not None and figli * len(scelte) < len(sel):
        sel = rng.choice(sel, figli * len(scelte), replace=False)
    curve, raggi = [g.copy() for g in guide], []
    s = np.linspace(0, 1, punti)
    for i in sel:
        j = int(np.argmin(np.linalg.norm(G0 - radici[i], axis=1)))
        o = radici[i] - G0[j]
        if np.linalg.norm(o) > 0.02:
            continue
        racc = 1 - (0.25 if fr[j] else 0.55) * liscio(0.2, 1.0, s)   # si raccolgono verso la punta
        crespo = rng.normal(0, 0.0004, (punti, 3)) * liscio(0.3, 1.0, s)[:, None]
        crespo = np.cumsum(crespo, 0) * 0.25
        C = guide[j] + o[None, :] * racc[:, None] + crespo
        # lunghezza: taglio netto anche per i figli (una radice più bassa della guida la porterebbe
        # oltre la linea: ciuffi della frangia sulle sopracciglia), ±1,5 mm
        # guardia del viso: davanti alla fronte nessun filo scende sotto la linea della frangia
        rum = abs(rng.normal(0, 0.0015))
        fr_i = bool(fr[j]) or chioma.e_frangia(radici[i])
        lim = np.full(punti, chioma.taglio(radici[i], fr_i) - rum)
        davanti = (np.abs(C[:, 0]) < 1.25 * chioma.x_frangia) & (C[:, 1] < chioma.c[1] - 0.5 * chioma.ab[1])
        for k_ in np.nonzero(davanti)[0]:
            lim[k_] = max(lim[k_], chioma.taglio(C[k_], True) - rum)
        sotto = np.nonzero(C[:, 2] < lim)[0]
        if len(sotto) and sotto[0] >= 3:
            k = sotto[0]; a_, b_ = C[k - 1], C[k]
            t_ = np.clip((a_[2] - lim[k]) / (a_[2] - b_[2] + 1e-12), 0, 1)
            C = ricampiona(np.vstack([C[:k], a_ + t_ * (b_ - a_)]), punti)
        elif len(sotto):
            continue
        C = chioma.collisione(C)
        curve.append(C)
    curve = np.array(curve)
    raggi = np.tile(0.000055 * (1 - 0.5 * s ** 3), (len(curve), 1))
    return curve, raggi, guide, fr
