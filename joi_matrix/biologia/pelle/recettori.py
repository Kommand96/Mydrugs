# Joi MATRIX, pelle — recettori sensoriali (Gate 3) con i canali molecolari (Gate 4):
#   meccanocettori: Merkel/SA1 (Piezo2, WOO14), Meissner/RA1, Pacini/PC, Ruffini/SA2 (JOHANSSON79);
#   termocettori: TRPM8 freddo (MCKEMY02), TRPV3/TRPV4 caldo, TRPV1 calore nocivo (CATERINA97);
#   gating termico a due stati (VOETS04); fibre che integrano e sparano.
import numpy as np
from scipy.signal import butter, lfilter
from ..registro import p

R_GAS = 8.314

CANALI = {   # temperatura di mezza attivazione (°C), entalpia di attivazione (kJ/mol)
    'TRPM8': (p('canali.TRPM8.T_mezza', 22.0, '°C', (18, 26), 'MCKEMY02', 'misurato', 'attivo sotto circa 25-28 °C'),
              p('canali.TRPM8.dH', -150.0, 'kJ/mol', (-250, -100), 'VOETS04', 'stimato')),
    'TRPV3': (p('canali.TRPV3.T_mezza', 36.0, '°C', (33, 39), None, 'stimato', 'caldo innocuo'),
              p('canali.TRPV3.dH', 150.0, 'kJ/mol', (100, 250), 'VOETS04', 'stimato')),
    'TRPV1': (p('canali.TRPV1.T_mezza', 45.0, '°C', (43, 48), 'CATERINA97', 'misurato', 'soglia circa 43 °C'),
              p('canali.TRPV1.dH', 200.0, 'kJ/mol', (150, 350), 'VOETS04', 'stimato')),
}


def p_aperto(canale, T_c):
    """Probabilità di apertura con gating termico a due stati (VOETS04)."""
    Tm, dH = CANALI[canale]
    T = np.asarray(T_c) + 273.15
    Tm = Tm + 273.15
    return 1.0 / (1.0 + np.exp(-dH * 1e3 / R_GAS * (1.0 / Tm - 1.0 / T)))


class Fibra:
    """Integra e spara con adattamento lento: v' = (-v + I)/tau_m; scarica quando v > soglia."""

    def __init__(self, tau_m=0.01, soglia=1.0, refrattario=0.002, n=1):
        self.v = np.zeros(n); self.tau = tau_m; self.soglia = soglia; self.refr = refrattario
        self.ultimo = np.full(n, -1.0); self.t = 0.0

    def passo(self, dt, I):
        self.v += dt / self.tau * (-self.v + I)
        spara = (self.v >= self.soglia) & (self.t - self.ultimo >= self.refr)
        self.v[spara] = 0.0
        self.ultimo[spara] = self.t
        self.t += dt
        return spara


def filtri_meccanocettori(fs):
    """Filtri meccanici e di membrana di ciascun tipo (frequenze in Hz)."""
    f = dict(
        SA1=p('recettori.SA1.passa_basso', 15.0, 'Hz', (5, 30), 'JOHANSSON79', 'stimato', 'complesso di Merkel, adattamento lento'),
        RA1=(p('recettori.RA1.passa_alto', 8.0, 'Hz', (3, 15), 'JOHANSSON79', 'stimato'),
             p('recettori.RA1.passa_basso', 60.0, 'Hz', (30, 100), 'JOHANSSON79', 'stimato')),
        PC=(p('recettori.PC.passa_alto_capsula', 150.0, 'Hz', (80, 250), 'BOLANOWSKI88', 'stimato',
              'la capsula lamellare filtra le componenti lente'),
            p('recettori.PC.passa_basso_membrana', 400.0, 'Hz', (250, 800), 'BOLANOWSKI88', 'stimato')),
        SA2=p('recettori.SA2.passa_basso', 2.0, 'Hz', (0.5, 5), 'JOHANSSON79', 'stimato'),
    )
    ny = fs / 2
    return dict(
        SA1=butter(2, f['SA1'] / ny, 'low'),
        RA1=(butter(2, f['RA1'][0] / ny, 'high'), butter(1, f['RA1'][1] / ny, 'low')),
        PC=(butter(2, f['PC'][0] / ny, 'high'), butter(2, f['PC'][1] / ny, 'low')),
        SA2=butter(1, f['SA2'] / ny, 'low'),
    )


GUAD = dict(  # sensibilità (1/µm) di ciascuna fibra: soglie in µm
    SA1=p('recettori.SA1.sensibilita', 1 / 30.0, '1/µm', None, 'JOHANSSON79', 'stimato', 'soglia statica circa 30 µm'),
    RA1=p('recettori.RA1.sensibilita', 1 / 4.0, '1/µm', None, 'JOHANSSON79', 'stimato'),
    PC=p('recettori.PC.sensibilita', 1 / 0.3, '1/µm', None, 'BOLANOWSKI88', 'stimato'),
    SA2=p('recettori.SA2.sensibilita', 1 / 100.0, '1/µm', None, 'JOHANSSON79', 'stimato'),
)


def risposta_meccanica(spost_um, fs, tipo):
    """Impulsi di una fibra del tipo dato per uno spostamento della pelle (µm) campionato a fs Hz."""
    F = filtri_meccanocettori(fs)
    x = np.asarray(spost_um, float)
    if tipo == 'SA1':
        b, a = F['SA1']
        # componente statica + di velocità, entrambe dietro il filtro lento del complesso di Merkel
        s = lfilter(b, a, np.maximum(x, 0) + 0.005 * np.maximum(np.gradient(x) * fs, 0))
    elif tipo == 'RA1':
        (b1, a1), (b2, a2) = F['RA1']
        s = np.abs(lfilter(b2, a2, lfilter(b1, a1, x))) * 3
    elif tipo == 'PC':
        (b1, a1), (b2, a2) = F['PC']
        s = np.abs(lfilter(b2, a2, lfilter(b1, a1, x))) * 2
    else:
        b, a = F['SA2']
        s = lfilter(b, a, x)
    fib = Fibra(tau_m=0.002 if tipo == 'PC' else 0.005)
    out = np.zeros(len(x), bool)
    for i in range(len(x)):
        out[i] = fib.passo(1 / fs, np.array([GUAD[tipo] * s[i] * 1.5]))[0]
    return out


def segnale_filtrato(spost_um, fs, tipo):
    """Segnale di generatore (prima della fibra) per uno spostamento: filtri meccanici e di membrana."""
    F = filtri_meccanocettori(fs)
    x = np.asarray(spost_um, float)
    if tipo == 'SA1':
        b, a = F['SA1']
        return lfilter(b, a, x + 0.005 * np.gradient(x) * fs)
    if tipo == 'RA1':
        (b1, a1), (b2, a2) = F['RA1']
        return lfilter(b2, a2, lfilter(b1, a1, x)) * 3
    if tipo == 'PC':
        (b1, a1), (b2, a2) = F['PC']
        return lfilter(b2, a2, lfilter(b1, a1, x)) * 2
    b, a = F['SA2']
    return lfilter(b, a, x)


def soglia_sinusoide(tipo, freq, fs=8000, durata=0.5):
    """Ampiezza (µm) di una vibrazione sinusoidale il cui segnale di generatore, a regime, raggiunge la
    soglia di scarica della fibra (sintonizzazione lineare dei filtri meccanici e di membrana)."""
    t = np.arange(0, durata, 1 / fs)
    s = segnale_filtrato(np.sin(2 * np.pi * freq * t), fs, tipo)
    picco = np.abs(s[len(t) // 2:]).max()
    return float(1.0 / (GUAD[tipo] * 1.5 * picco))


G_FIBRE = dict(
    freddo=p('recettori.freddo.guadagno', 10.0, 'soglie per canale aperto', None, None, 'ipotesi',
             'le fibre del freddo scaricano già alla temperatura normale della pelle (30-34 °C)'),
    caldo=p('recettori.caldo.guadagno', 3.0, 'soglie per canale aperto', None, None, 'ipotesi'),
    calore_nocivo=p('recettori.calore_nocivo.guadagno', 1 / float(p_aperto('TRPV1', 43.0)), 'soglie per canale aperto',
                    None, 'CATERINA97', 'calibrato', 'la fibra scarica sopra 43 °C, soglia del dolore da calore'),
)


class Termocettori:
    """Fibre del freddo (TRPM8, Aδ), del caldo (TRPV3, C) e nocicettori del calore (TRPV1, C) alla
    profondità della giunzione dermo-epidermica; risposta statica + dinamica (variazione di T)."""

    def __init__(self):
        self.T_prec = None
        self.fibre = {k: Fibra(tau_m=0.02) for k in ('freddo', 'caldo', 'calore_nocivo')}

    def passo(self, dt, T_giunzione):
        dT = 0.0 if self.T_prec is None else (T_giunzione - self.T_prec) / dt
        self.T_prec = T_giunzione
        I = {
            'freddo': G_FIBRE['freddo'] * p_aperto('TRPM8', T_giunzione) + max(0.0, -dT) * 1.5,
            'caldo': G_FIBRE['caldo'] * p_aperto('TRPV3', T_giunzione) + max(0.0, dT) * 1.5,
            'calore_nocivo': G_FIBRE['calore_nocivo'] * p_aperto('TRPV1', T_giunzione),
        }
        return {k: bool(self.fibre[k].passo(dt, np.array([v]))[0]) for k, v in I.items()}
