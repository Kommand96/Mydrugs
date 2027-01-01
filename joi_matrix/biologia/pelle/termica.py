# Joi MATRIX, pelle — calore: equazione biotermica di Pennes (PENNES48) a strati, con perfusione
# controllata (vasocostrizione/vasodilatazione), sudore e perdita insensibile, scambio con l'ambiente
# per convezione, irraggiamento ed evaporazione; contatto con oggetti caldi o freddi.
import numpy as np
from ..registro import p, FONTI

FONTI['DUCK90'] = 'Duck FA. Physical properties of tissue: a comprehensive reference book. Academic Press, 1990.'
FONTI['HARDY38'] = ('Hardy JD, DuBois EF. Basal metabolism, radiation, convection and vaporization at temperatures '
                    'of 22 to 35 °C. J Nutr 15:477-497, 1938.')
FONTI['ASHRAE'] = 'ASHRAE Handbook - Fundamentals, cap. 9 (comfort termico): coefficienti di scambio del corpo umano.'

# strati: spessore (mm), conducibilità k (W/m/K), rho*c (J/m^3/K), perfusione di base (1/s), metabolismo (W/m^3)
STRATI = [
    ('epidermide', 0.08, 0.24, 3.6e6, 0.0, 0.0),
    ('derma', 1.5, 0.45, 3.8e6, 1.0e-3, 370.0),
    ('ipoderma', 6.0, 0.21, 2.0e6, 3.0e-4, 50.0),
    ('muscolo', 30.0, 0.50, 3.8e6, 5.0e-4, 700.0),
]
p('pelle.termica.strati', [s[:4] for s in STRATI], 'mm, W/m/K, J/m^3/K', None, 'DUCK90', 'stimato',
  'proprietà tipiche; ipoderma di donna adulta magra-atletica')
p('pelle.termica.perfusione_base', {s[0]: s[4] for s in STRATI}, '1/s', None, 'PENNES48', 'stimato')
p('pelle.termica.metabolismo', {s[0]: s[5] for s in STRATI}, 'W/m^3', None, 'STOLWIJK71', 'stimato')
RHOC_SANGUE = p('sangue.rho_c', 3.8e6, 'J/m^3/K', None, 'DUCK90', 'misurato')
T_NUCLEO = p('corpo.temperatura_nucleo', 37.0, '°C', (36.5, 37.5), 'STOLWIJK71', 'misurato')
H_CONV = p('ambiente.convezione_aria_ferma', 3.1, 'W/m^2/K', (2.5, 4.0), 'ASHRAE', 'misurato')
EMISS = p('pelle.emissivita_infrarosso', 0.98, '-', (0.97, 0.99), 'ASHRAE', 'misurato')
T_SET_PELLE = p('termoregolazione.pelle_riferimento', 35.2, '°C', (33, 36), 'HARDY38', 'calibrato',
                'scelto perché a 28 °C (neutralità, corpo nudo a riposo) la pelle stia a 34 °C')
G_VASO = p('termoregolazione.guadagno_vasomotore', 0.6, '1/°C (esponenziale)', (0.2, 0.6), 'STOLWIJK71', 'stimato')
G_SUDORE = p('termoregolazione.sudore_per_grado', 25.0, 'g/m^2/h per °C sopra soglia', (10, 60), 'STOLWIJK71', 'stimato')
LAT = 2430.0  # J/g
TERMO = dict(G_VASO=G_VASO)


class PelleTermica:
    def __init__(self, dz_mm=0.05, Tamb=25.0, Tnucleo=T_NUCLEO):
        z, k, rc, w, q, nome = [], [], [], [], [], []
        for s in STRATI:
            n = max(2, int(round(s[1] / dz_mm)))
            for _ in range(n):
                z.append(s[1] / n * 1e-3); k.append(s[2]); rc.append(s[3]); w.append(s[4]); q.append(s[5]); nome.append(s[0])
        self.dz = np.array(z); self.k = np.array(k); self.rc = np.array(rc)
        self.w0 = np.array(w); self.q = np.array(q); self.nome = np.array(nome)
        self.Tn = Tnucleo
        self.T = np.linspace(33.0, Tnucleo, len(z))
        self.Tamb = Tamb
        self.sudore = 0.0
        self.dz_mm = dz_mm

    def profondita_mm(self):
        return (np.cumsum(self.dz) - self.dz / 2) * 1e3

    def flussi_superficie(self, Ts, Tamb, umidita=0.5, contatto=None):
        """Flusso uscente (W/m^2). contatto: (T_oggetto, conduttanza W/m^2/K) sostituisce l'aria."""
        if contatto is not None:
            To, hc = contatto
            return hc * (Ts - To), 0.0
        sig = 5.670374e-8
        rad = EMISS * sig * ((Ts + 273.15) ** 4 - (Tamb + 273.15) ** 4)
        conv = H_CONV * (Ts - Tamb)
        # perdita insensibile (diffusione attraverso lo strato corneo, vedi barriera) + sudore
        tewl = 6.0                                     # g/m^2/h
        ev = (tewl + self.sudore) / 3600.0 * LAT
        return rad + conv + ev, ev

    def passo(self, dt, Tamb=None, contatto=None, sorgente_superficie=0.0):
        Tamb = self.Tamb if Tamb is None else Tamb
        T = self.T
        Ts = T[0]
        # controllo vasomotore sul derma (Stolwijk semplificato): pelle e nucleo
        w = self._perfusione(Ts)
        self.sudore = max(0.0, G_SUDORE * (Ts - 35.0) + 150 * (self.Tn - 37.2))
        q_out, _ = self.flussi_superficie(Ts, Tamb, contatto=contatto)
        # conduzione tra celle (volumi finiti)
        kf = 2 / (self.dz[:-1] / self.k[:-1] + self.dz[1:] / self.k[1:])     # conduttanza per area
        flux = kf * (T[1:] - T[:-1])                                         # W/m^2 verso la superficie
        dE = np.zeros_like(T)
        dE[:-1] += flux; dE[1:] -= flux
        dE[0] += -q_out + sorgente_superficie
        kb = 2 * self.k[-1] / self.dz[-1]
        dE[-1] += kb * (self.Tn - T[-1])
        dE += (RHOC_SANGUE * w * (self.Tn - T) + self.q) * self.dz
        self.T = T + dt * dE / (self.rc * self.dz)
        return self.T

    def _perfusione(self, Ts):
        seg = TERMO['G_VASO'] * (Ts - T_SET_PELLE) + 2.0 * (self.Tn - T_NUCLEO)
        mult = np.exp(np.clip(seg, -2.5, 2.5))
        # pelle e ipoderma: costrizione e dilatazione; muscolo del guscio: solo costrizione
        return self.w0 * np.where(np.isin(self.nome, ('derma', 'ipoderma')), mult,
                                  np.where(self.nome == 'muscolo', min(1.0, mult), 1.0))

    def equilibrio(self, Tamb, iterazioni=60):
        """Stato stazionario: sistema lineare a perfusione fissata, poi aggiornamento del controllo
        vasomotore e del sudore (punto fisso smorzato)."""
        n = len(self.T)
        kf = 2 / (self.dz[:-1] / self.k[:-1] + self.dz[1:] / self.k[1:])
        kb = 2 * self.k[-1] / self.dz[-1]
        for it in range(iterazioni):
            Ts = self.T[0]
            w = self._perfusione(Ts)
            self.sudore = max(0.0, G_SUDORE * (Ts - 35.0) + 150 * (self.Tn - 37.2))
            # linearizzazione del flusso in superficie attorno a Ts
            q0, _ = self.flussi_superficie(Ts, Tamb)
            dq = (self.flussi_superficie(Ts + 0.01, Tamb)[0] - q0) / 0.01
            A = np.zeros((n, n)); b = np.zeros(n)
            for i in range(n - 1):
                A[i, i] -= kf[i]; A[i, i + 1] += kf[i]
                A[i + 1, i + 1] -= kf[i]; A[i + 1, i] += kf[i]
            pb = RHOC_SANGUE * w * self.dz
            A[np.arange(n), np.arange(n)] -= pb
            b -= pb * self.Tn + self.q * self.dz
            A[-1, -1] -= kb; b[-1] -= kb * self.Tn
            A[0, 0] -= dq; b[0] += q0 - dq * Ts
            Tn = np.linalg.solve(A, b)
            self.T = 0.5 * self.T + 0.5 * Tn
            if np.max(np.abs(Tn - self.T)) < 1e-5:
                break
        return self.T[0]

    def temperatura_a(self, prof_mm):
        return float(np.interp(prof_mm, self.profondita_mm(), self.T))
