# Joi MATRIX, pelle — barriera dello strato corneo (Gate 3-4): diffusione dell'acqua attraverso le
# lamelle lipidiche (ceramidi : colesterolo : acidi grassi, BOUWSTRA06), idratazione dai fattori
# idratanti naturali (NMF) prodotti dalla filaggrina (RAWLINGS04), perdita d'acqua transepidermica (TEWL).
import numpy as np
from ..registro import p, aggiorna, FONTI

FONTI['PALMER06'] = ('Palmer CNA et al. Common loss-of-function variants of the epidermal barrier protein filaggrin are '
                     'a major predisposing factor for atopic dermatitis. Nat Genet 38:441-446, 2006.')
FONTI['KEZIC08'] = ('Kezic S et al. Loss-of-function mutations in the filaggrin gene lead to reduced level of natural '
                    'moisturizing factor in the stratum corneum. J Invest Dermatol 128:2117-2119, 2008.')

GENOTIPO_BARRIERA = {'FLG': 'wt/wt'}     # R501X, 2282del4: alleli nulli (PALMER06)
NMF_PER_ALLELE_NULLO = p('barriera.FLG.NMF_per_allele_nullo', 0.55, 'x NMF', (0.4, 0.7), 'KEZIC08', 'stimato',
                         'eterozigoti circa metà, omozigoti molto meno')
RAPPORTO_LIPIDI = p('barriera.lipidi.rapporto_molare', (1.0, 1.0, 1.0), 'CER:CHOL:FFA', None, 'BOUWSTRA06', 'misurato',
                    'rapporto circa equimolare nella pelle sana')
D_ORTO = p('barriera.diffusivita_lamelle_ortorombiche', 1.0, 'relativa', None, 'BOUWSTRA06', 'ipotesi')
D_ESAG = p('barriera.diffusivita_lamelle_esagonali', 8.0, 'relativa', (3, 20), 'BOUWSTRA06', 'ipotesi',
           'impaccamento meno denso: acqua più mobile')
D_EFF0 = p('barriera.diffusivita_efficace', 1.0, 'scala', None, 'PINNAGODA90', 'calibrato', 'TEWL 6 g/m^2/h sull\'avambraccio')
SC_SPESS = p('barriera.spessore_corneo_avambraccio', 15.0, 'µm', (10, 20), 'EGAWA07', 'misurato')
TEWL_RIF = p('bersaglio.TEWL_avambraccio', 6.0, 'g/m^2/h', (4, 10), 'PINNAGODA90', 'misurato')


def nmf_relativo(genotipo=GENOTIPO_BARRIERA):
    nulli = genotipo['FLG'].split('/').count('null')
    return NMF_PER_ALLELE_NULLO ** nulli if nulli < 2 else 0.15


def frazione_ortorombica(ceramidi_rel=1.0, ffa_rel=1.0):
    """Le lamelle sono impaccate densamente (ortorombiche) quando ceramidi e acidi grassi lunghi sono
    abbondanti; con meno ceramidi aumenta la fase esagonale (più permeabile)."""
    x = 0.5 * (ceramidi_rel + ffa_rel)
    return 1 / (1 + np.exp(-(x - 0.7) / 0.08))


def idratazione_corneo(umidita_rel=0.5, nmf_rel=1.0):
    """Contenuto d'acqua relativo dello strato corneo (0-1): legato dagli NMF (isoterma di assorbimento)."""
    a = umidita_rel
    w = 0.08 + 0.45 * nmf_rel * a / (1 - 0.6 * a)
    return float(np.clip(w, 0, 1))


def tewl(umidita_rel=0.5, T_pelle=32.0, ceramidi_rel=1.0, ffa_rel=1.0, genotipo=GENOTIPO_BARRIERA, spessore_um=None):
    """Perdita d'acqua transepidermica (g/m^2/h) con la legge di Fick attraverso lo strato corneo."""
    L = SC_SPESS if spessore_um is None else spessore_um
    f = frazione_ortorombica(ceramidi_rel, ffa_rel)
    f0 = frazione_ortorombica(1, 1)
    D = (f * D_ORTO + (1 - f) * D_ESAG) / (f0 * D_ORTO + (1 - f0) * D_ESAG)
    # gli NMF trattengono l'acqua: meno NMF = strato corneo più secco, più rigido e più fessurato
    nmf = nmf_relativo(genotipo)
    D *= 1 + 0.6 * (1 - nmf)
    Q10 = 2.0 ** ((T_pelle - 32.0) / 10.0)
    gradiente = 1.0 - 0.3 * umidita_rel
    gradiente0 = 1.0 - 0.3 * 0.5
    return TEWL_RIF * D_EFF0 * D * Q10 * (gradiente / gradiente0) * (SC_SPESS / L)
