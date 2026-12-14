# Joi MATRIX, occhio — pupilla: diametro adattato alla luce (WATSON12) e riflesso pupillare dinamico
# (latenza, costrizione rapida, dilatazione lenta: ELLIS81). Adattamento al buio dal ciclo visivo.
import numpy as np
from ..registro import p

ETA = p('joi.eta', 25.0, 'anni', None, None, 'ipotesi', 'età dichiarata del corpo di Joi')


def diametro_adattato(luminanza_cd_m2, campo_gradi2=2827.0, occhi=2, eta=ETA):
    """Formula unificata di Watson e Yellott (2012): diametro della pupilla d'entrata in mm."""
    M = {1: 0.1, 2: 1.0}[occhi]
    F = luminanza_cd_m2 * campo_gradi2 * M
    x = (F / 846.0) ** 0.41
    D = 7.75 - 5.75 * x / (x + 2)
    return D + (eta - 28.58) * (0.02132 - 0.009562 * D)


class RiflessoPupillare:
    """Diametro che insegue quello adattato con ritardo e costanti di tempo diverse per costrizione e
    dilatazione (muscolo sfintere parasimpatico rapido, dilatatore simpatico lento)."""

    def __init__(self, D0=5.0):
        self.latenza = p('pupilla.latenza', 0.24, 's', (0.18, 0.35), 'ELLIS81', 'misurato')
        self.tau_c = p('pupilla.tau_costrizione', 0.3, 's', (0.2, 0.5), 'ELLIS81', 'stimato')
        self.tau_d = p('pupilla.tau_dilatazione', 1.5, 's', (0.8, 3.0), 'ELLIS81', 'stimato')
        self.D = D0
        self.coda = []

    def passo(self, dt, luminanza, t):
        self.coda.append((t, diametro_adattato(luminanza)))
        bersaglio = self.D
        while self.coda and self.coda[0][0] <= t - self.latenza:
            bersaglio = self.coda.pop(0)[1]
            self._b = bersaglio
        bersaglio = getattr(self, '_b', self.D)
        tau = self.tau_c if bersaglio < self.D else self.tau_d
        self.D += (bersaglio - self.D) * (1 - np.exp(-dt / tau))
        return self.D


# ---- adattamento al buio dopo uno sbiancamento (ciclo visivo) ----------------------------------
def soglia_adattamento_buio(t_s, sbiancato=0.98):
    """Soglia (log10, relativa alla soglia assoluta dei bastoncelli) dopo uno sbiancamento.
    Ogni ramo: log soglia = soglia di riposo + k * frazione ancora sbiancata (fondo equivalente)."""
    tau_r = p('fototrasduzione.bastoncelli.rigenerazione_tau', 400.0, 's', (300, 600), 'LAMB04+HECHT37', 'stimato')
    tau_c = p('fototrasduzione.coni.rigenerazione_tau', 120.0, 's', (60, 200), 'LAMB04+HECHT37', 'stimato')
    k_r = p('adattamento.bastoncelli.elevazione_per_sbiancamento', 20.0, 'log10 per frazione', (10, 30), 'LAMB04', 'stimato')
    k_c = p('adattamento.coni.elevazione_per_sbiancamento', 3.0, 'log10 per frazione', (2, 5), 'LAMB04', 'stimato')
    dc = p('adattamento.coni.soglia_assoluta_sopra_bastoncelli', 3.0, 'log10', (2.5, 3.5), 'HECHT37', 'misurato')
    Br = sbiancato * np.exp(-np.asarray(t_s) / tau_r)
    Bc = sbiancato * np.exp(-np.asarray(t_s) / tau_c)
    sr = k_r * Br
    sc = dc + k_c * Bc
    return np.minimum(sr, sc), sr, sc
