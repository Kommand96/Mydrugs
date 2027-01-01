# Joi MATRIX, occhio — fototrasduzione molecolare (Gate 4) in bastoncelli e coni.
# Cascata: fotone -> R* (rodopsina/opsina attiva, spenta da fosforilazione GRK + arrestina, accelerata
# dal calo di Ca2+ tramite recoverina) -> transducina T* -> PDE6* (E) -> idrolisi del cGMP -> chiusura
# dei canali CNG (J = Jd (c/cd)^3) -> calo del Ca2+ -> le GCAP accelerano la guanilato ciclasi
# (retroazione). Sbiancamento del pigmento e rigenerazione (ciclo visivo) per l'adattamento al buio.
# Struttura come LAMB92/HAMER03/LAMB04 e EYE-02; parametri di primate dove noti, altrimenti stimati.
import numpy as np
from scipy.integrate import solve_ivp
from ..registro import p, aggiorna


def _par(tipo):
    t = tipo
    S = 'bastoncelli' if t == 'bastoncelli' else 'coni'
    B = (t == 'bastoncelli')
    q = lambda nome, vb, vc, u, iv=None, f=None, ti='stimato', nota='': p(f'fototrasduzione.{S}.{nome}',
                                                                        vb if B else vc, u, iv, f, ti, nota)
    return dict(
        Jd=q('corrente_buio', 20.0, 30.0, 'pA', (15, 35), 'BAYLOR84+SCHNAPF90'),
        cd=q('cGMP_buio', 4.0, 4.0, 'µM', (2, 6), 'LAMB04'),
        ncg=q('cooperativita_CNG', 3.0, 3.0, '-', (2.5, 3.5), 'LAMB92', 'misurato'),
        bD=q('PDE_buio', 4.0, 20.0, 's^-1', (1, 40), 'EYE-02', 'stimato', 'idrolisi spontanea del cGMP al buio'),
        bsub=q('PDE_per_E', 3e-3, 3e-3, 's^-1 per PDE*', (1e-3, 1e-2), 'EYE-02'),
        nu=q('guadagno_R_T', 1200.0, 1200.0, 'T*/s per R*', (500, 3000), 'LAMB92', 'calibrato'),
        kTE=q('legame_T_PDE', 60.0, 60.0, 's^-1', (20, 500), 'EYE-02', 'ipotesi'),
        kE=q('spegnimento_PDE', 5.0, 20.0, 's^-1', (2, 100), 'EYE-02', 'stimato', 'RGS9: passo che limita la risposta dei bastoncelli'),
        kR=q('spegnimento_R', 1 / 0.06, 1 / 0.012, 's^-1', None, 'HAMER03', 'stimato'),
        krec=q('recoverina_guadagno', 1.0, 2.0, '-', (0, 4), None, 'ipotesi', 'spegnimento di R* più rapido quando il Ca scende'),
        Cad=q('Ca_buio', 0.25, 0.4, 'µM', (0.2, 0.6), 'LAMB04'),
        Camin=q('Ca_min', 0.02, 0.02, 'µM', (0.005, 0.05), 'LAMB04'),
        gCa=q('scambio_Ca', 10.0, 20.0, 's^-1', (3, 100), 'EYE-02', 'stimato', 'scambiatore Na/Ca/K'),
        KGC=q('GCAP_K', 0.1, 0.12, 'µM', (0.05, 0.3), 'EYE-02'),
        mGC=q('GCAP_hill', 2.5, 2.5, '-', (1.5, 4), 'EYE-02'),
        npig=q('pigmento_molecole', 1.0e8, 3.0e7, 'molecole', None, 'LAMB04'),
        trig=q('rigenerazione_tau', 400.0, 120.0, 's', (60, 600), 'LAMB04+HECHT37', 'stimato', 'ciclo visivo (RPE65, CRALBP)'),
        passi=q('passi_fosforilazione', 6, 6, '-', (3, 8), 'HAMER03', 'ipotesi'),
    )


CAL = {'bastoncelli': {}, 'coni': {}}


def _par_cal(tipo):
    P = _par(tipo)
    P.update(CAL['bastoncelli' if tipo == 'bastoncelli' else 'coni'])
    return P


def calibra(tipo, ampiezza_pA, picco_s, iterazioni=30):
    """Guadagno R*->T* e velocità dello scambiatore del Ca2+ scelti per ampiezza e tempo al picco della
    risposta a un fotone (modello medio). La vita di PDE* resta al valore fisiologico."""
    S = 'bastoncelli' if tipo == 'bastoncelli' else 'coni'
    P = _par(tipo)
    nu, g = P['nu'], P['gCa']
    for it in range(iterazioni):
        CAL[S] = dict(nu=nu, gCa=g)
        t, r = risposta_lampo(tipo, 1.0, dt=1e-4 if S == 'coni' else 5e-4)
        a, tp = r.max(), t[r.argmax()]
        if abs(a / ampiezza_pA - 1) < 0.01 and abs(tp / picco_s - 1) < 0.02:
            break
        g *= (tp / picco_s) ** 2.0
        nu *= (ampiezza_pA / a) ** 0.8
    aggiorna(f'fototrasduzione.{S}.guadagno_R_T', nu, 'calibrato', f'ampiezza della risposta a un fotone {ampiezza_pA} pA')
    aggiorna(f'fototrasduzione.{S}.scambio_Ca', g, 'calibrato', f'tempo al picco {picco_s * 1000:.0f} ms')
    return nu, g, a, tp


class Fotorecettori:
    """Popolazione vettorizzata di fotorecettori dello stesso tipo. Stato: R, T, E, c, Ca, B (sbiancato)."""

    def __init__(self, tipo, n=1):
        self.tipo = tipo
        self.P = _par_cal(tipo)
        P = self.P
        self.amax = P['bD'] * P['cd'] * (1 + (P['Cad'] / P['KGC']) ** P['mGC'])
        self.x = np.zeros((6, n))
        self.x[3] = P['cd']; self.x[4] = P['Cad']

    def derivate(self, x, phi):
        P = self.P
        R, T, E, c, Ca, B = x
        J = P['Jd'] * (np.maximum(c, 0) / P['cd']) ** P['ncg']
        kR = P['kR'] * (1 + P['krec'] * np.clip(1 - Ca / P['Cad'], 0, 1))
        alfa = self.amax / (1 + (np.maximum(Ca, 0) / P['KGC']) ** P['mGC'])
        attivi = phi * (1 - B)
        return np.array([
            attivi - kR * R,
            P['nu'] * R - P['kTE'] * T,
            P['kTE'] * T - P['kE'] * E,
            alfa - (P['bD'] + P['bsub'] * E) * c,
            P['gCa'] * ((P['Cad'] - P['Camin']) * J / P['Jd'] - (Ca - P['Camin'])),
            attivi / P['npig'] - B / P['trig'],
        ])

    def corrente(self, x=None):
        x = self.x if x is None else x
        return self.P['Jd'] * (np.maximum(x[3], 0) / self.P['cd']) ** self.P['ncg']

    def passo(self, dt, phi, sotto=None):
        """Avanza di dt secondi con flusso phi (R*/s, scalare o vettore). RK4 con sottopassi."""
        h_max = 2e-4 if self.tipo != 'bastoncelli' else 5e-4
        n = int(np.ceil(dt / h_max)) if sotto is None else sotto
        h = dt / n
        x = self.x
        for _ in range(n):
            k1 = self.derivate(x, phi)
            k2 = self.derivate(x + 0.5 * h * k1, phi)
            k3 = self.derivate(x + 0.5 * h * k2, phi)
            k4 = self.derivate(x + h * k3, phi)
            x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        self.x = x
        return self.corrente()

    def stato_stazionario(self, phi, t=None):
        """Porta la popolazione all'equilibrio con luce costante phi."""
        t = (3.0 if self.tipo != 'bastoncelli' else 8.0) if t is None else t
        P = self.P
        def f(_, y):
            return self.derivate(y.reshape(6, -1), phi).ravel()
        x0 = self.x.copy(); x0[5] = 0  # sbiancamento: si tratta a parte (lento)
        B = phi * 1.0 / P['npig'] * P['trig'] / (1 + phi / P['npig'] * P['trig'])
        x0[5] = B
        sol = solve_ivp(lambda t_, y: np.concatenate([f(t_, y)[:-x0.shape[1]], np.zeros(x0.shape[1])]),
                        (0, t), x0.ravel(), method='LSODA', rtol=1e-7, atol=1e-10)
        self.x = sol.y[:, -1].reshape(6, -1)
        return self.corrente()


def risposta_lampo(tipo, nR, fondo=0.0, durata=None, dt=1e-3):
    """Risposta (pA, diminuzione della corrente) a un lampo che produce nR fotoisomerizzazioni,
    eventualmente su luce di fondo (R*/s)."""
    f = Fotorecettori(tipo, 1)
    J0 = f.stato_stazionario(fondo)[0] if fondo > 0 else f.corrente()[0]
    durata = (1.5 if tipo == 'bastoncelli' else 0.4) if durata is None else durata
    f.x[0] += nR
    t = np.arange(0, durata, dt)
    r = np.empty(len(t))
    for i in range(len(t)):
        r[i] = J0 - f.corrente()[0]
        f.passo(dt, fondo)
    return t, r


def risposta_singolo_fotone(tipo='bastoncelli', prove=300, dt=2e-4, seme=1):
    """Risposte a un fotone con spegnimento stocastico di R* (HAMER03): R* ha n passi di
    fosforilazione, la sua attività cala di 1/n a ogni passo; i tempi dei passi sono esponenziali con
    tasso scelto perché l'integrale medio dell'attività sia 1/kR, come nel modello medio."""
    rng = np.random.default_rng(seme)
    P = _par_cal(tipo)
    n = int(P['passi'])
    ks = (n + 1) * P['kR'] / 2
    durata = 1.5 if tipo == 'bastoncelli' else 0.4
    t = np.arange(0, durata, dt)
    tempi = np.cumsum(rng.exponential(1.0 / ks, (prove, n)), 1)
    f = Fotorecettori(tipo, prove)
    J0 = f.corrente().copy()
    out = np.empty((prove, len(t)))
    for i, ti in enumerate(t):
        j = (tempi <= ti).sum(1)
        f.x[0] = (n - j) / n
        k = f.derivate(f.x, 0.0)
        k[0] = 0.0
        f.x = f.x + dt * k
        out[:, i] = J0 - f.corrente()
    return t, out
