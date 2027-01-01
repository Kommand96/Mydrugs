# Joi MATRIX, biologia — pigmenti: dal genotipo alle molecole che assorbono la luce.
#   genotipo (SNP dei geni della pigmentazione) -> melanina di pelle, iride e capelli
#   spettri di assorbimento: eumelanina, feomelanina, emoglobina ossigenata e ridotta, fondo del tessuto
import os
import numpy as np
from scipy.io import loadmat
from .registro import p

QUI = os.path.dirname(__file__)

# --------------------------------------------------------------------------------------------
# 1. Genotipo di Joi (scelto per il fenotipo richiesto: occhi marrone scuro, pelle chiara e
#    luminosa, capelli castani). Ogni allele ha un effetto DIREZIONALE noto in letteratura;
#    l'entità numerica è un'ipotesi di lavoro, come per i geni muscolari C5.
# --------------------------------------------------------------------------------------------
GENOTIPO = {
    'HERC2 rs12913832': 'A/A',   # A/A: OCA2 espresso nei melanociti dell'iride -> occhi marroni (STURM08)
    'OCA2 rs1800407':   'C/C',   # nessuna variante che schiarisce l'iride
    'SLC24A5 rs1426654': 'A/A',  # Thr111: pelle chiara (LAMASON05)
    'SLC45A2 rs16891982': 'G/G', # Phe374: pelle chiara
    'TYR rs1393350':    'G/G',   # nessuna riduzione della tirosinasi
    'MC1R':             'wt/wt', # recettore attivo: eumelanina dominante, niente rosso, poche efelidi
    'IRF4 rs12203592':  'C/C',   # capelli non schiariti
    'KITLG rs12821256': 'T/T',   # niente biondo
}

# fattori sul contenuto di melanina (1 = allele ancestrale), effetto per allele derivato
EFFETTI_PELLE = {
    'SLC24A5 rs1426654': ('A', p('gene.SLC24A5.fattore_per_allele', 0.62, 'x melanina epidermica',
                                 (0.5, 0.75), 'LAMASON05', 'ipotesi',
                                 'A111T spiega circa 25-38% della differenza di indice di melanina tra Europei e Africani occidentali')),
    'SLC45A2 rs16891982': ('G', p('gene.SLC45A2.fattore_per_allele', 0.75, 'x melanina epidermica',
                                  (0.6, 0.9), None, 'ipotesi', 'L374F, effetto minore di SLC24A5')),
    'TYR rs1393350': ('A', p('gene.TYR.fattore_per_allele', 0.9, 'x melanina epidermica', (0.8, 1.0), None, 'ipotesi')),
}


def conta_alleli(gt, allele):
    return gt.split('/').count(allele)


MELANINA_ANCESTRALE = p('pelle.melanina_ancestrale', 0.20, 'frazione di volume', (0.18, 0.43), 'JACQ98', 'stimato',
                        'pelle scura 18-43% (Jacques 1998); genotipo con soli alleli ancestrali')


FORZA_ALLELI = p('gene.pigmentazione.forza_alleli', 1.0, 'esponente sugli effetti degli alleli', (0.5, 6.0), None,
                 'calibrato', 'scala comune degli effetti; calibrata sul colore del viso')


def melanina_epidermica(genotipo=GENOTIPO):
    """Frazione di volume di melanosomi nell'epidermide viva (0-1)."""
    f = MELANINA_ANCESTRALE
    for gene, (allele, fatt) in EFFETTI_PELLE.items():
        f *= fatt ** (FORZA_ALLELI * conta_alleli(genotipo[gene], allele))
    return f


def frazione_eumelanina_pelle(genotipo=GENOTIPO):
    f = p('pelle.frazione_eumelanina', 0.74, 'eu/(eu+feo)', (0.70, 0.78), 'DELBINO15', 'misurato',
          'rapporto costante tra i fototipi nell\'epidermide umana')
    if genotipo['MC1R'] != 'wt/wt':
        f *= 0.6     # varianti R: più feomelanina (ipotesi)
    return f


IRIDE_BLU = p('iride.melanina_stroma_blu', 0.002, 'frazione di volume', (0.0, 0.005), 'PROTA98', 'stimato',
              'occhi azzurri: quasi niente melanina nello stroma')
IRIDE_MARRONE = p('iride.melanina_stroma_marrone', 0.06, 'frazione di volume', (0.03, 0.2), 'PROTA98', 'calibrato',
                  'scelta perché lo stroma dia un marrone scuro (bersaglio L* 22-35)')


def melanina_iride(genotipo=GENOTIPO):
    """Concentrazione relativa di melanina nello stroma dell'iride (frazione di volume equivalente)."""
    a = conta_alleli(genotipo['HERC2 rs12913832'], 'A')     # 2 = marrone
    return IRIDE_BLU + (IRIDE_MARRONE - IRIDE_BLU) * {0: 0.0, 1: 0.35, 2: 1.0}[a]


def frazione_eumelanina_iride(genotipo=GENOTIPO):
    return p('iride.frazione_eumelanina', 0.6, 'eu/(eu+feo)', (0.3, 0.9), 'PROTA98', 'ipotesi',
             'irides marroni: eumelanina prevalente')


def melanina_capelli(genotipo=GENOTIPO):
    """Parametri per il modello di capello (Chiang 2016 in Cycles): melanina 0-1 e rossore."""
    m = p('capelli.melanina', 0.62, 'scala 0-1 di Cycles', (0.5, 0.8), None, 'ipotesi', 'castano medio')
    if conta_alleli(genotipo['KITLG rs12821256'], 'C'):
        m *= 0.7
    if conta_alleli(genotipo['IRF4 rs12203592'], 'T'):
        m *= 0.85
    r = p('capelli.rossore', 0.28, 'frazione feomelanina', (0.15, 0.4), None, 'ipotesi')
    if genotipo['MC1R'] != 'wt/wt':
        r = 0.8
    return m, r


# --------------------------------------------------------------------------------------------
# 2. Spettri di assorbimento (cm^-1, lunghezza d'onda in nm)
# --------------------------------------------------------------------------------------------
def mu_eumelanina(l):
    return p('spettro.eumelanina.A', 6.6e11, 'cm^-1 nm^3.33', None, 'JACQ98+DONNER06', 'misurato') * l ** -3.33


def mu_feomelanina(l):
    return p('spettro.feomelanina.A', 2.9e15, 'cm^-1 nm^4.75', None, 'DONNER06', 'misurato') * l ** -4.75


def mu_fondo(l):
    """Assorbimento di fondo del tessuto senza sangue né melanina."""
    return 0.244 + 85.3 * np.exp(-(l - 154) / 66.2)


_HB = None


def _hb():
    global _HB
    if _HB is None:
        d = loadmat(os.path.join(QUI, 'dati', 'emoglobina_prahl.mat'))['extinct_coef']
        _HB = d
    return _HB


def mu_sangue(l, sat):
    """Assorbimento del sangue intero (150 g/L di Hb) con saturazione sat (0-1)."""
    d = _hb()
    eo = np.interp(l, d[:, 0], d[:, 1])
    ed = np.interp(l, d[:, 0], d[:, 2])
    hb = p('sangue.emoglobina', 150.0, 'g/L', (120, 160), 'PRAHL99', 'misurato', 'donna adulta 120-155 g/L')
    return np.log(10) * (sat * eo + (1 - sat) * ed) * hb / 64500.0


def saturazione_O2(pO2_mmHg, T=37.0, pH=7.4):
    """Curva di dissociazione dell'ossigeno (Severinghaus 1979) con correzioni di T e pH."""
    x = pO2_mmHg * 10 ** (0.024 * (37 - T) + 0.40 * (pH - 7.4))
    return 1.0 / (23400.0 / (x ** 3 + 150 * x) + 1.0)


def mu_melanina(l, frazione_eu):
    return frazione_eu * mu_eumelanina(l) + (1 - frazione_eu) * mu_feomelanina(l)
