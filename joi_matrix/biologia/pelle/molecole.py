# Joi MATRIX, pelle e occhio — molecole (Gate 4).
# 1. Registro delle molecole con RDKit (BSD): struttura (SMILES), formula, massa, ruolo, compartimento.
# 2. Melanogenesi (ITO08): tirosinasi -> dopachinone; con cisteina -> feomelanina, altrimenti
#    -> dopacromo -> eumelanina. MC1R (cAMP) -> MITF -> tirosinasi; il genotipo cambia il rapporto.
import numpy as np
from scipy.integrate import solve_ivp
from ..registro import p, aggiorna, FONTI

FONTI['PUBCHEM'] = 'PubChem (NCBI), masse molecolari di riferimento dei composti (dominio pubblico).'

MOLECOLE = [
    # nome, SMILES, massa di riferimento (g/mol), ruolo, compartimento
    ('L-tirosina', 'N[C@@H](Cc1ccc(O)cc1)C(=O)O', 181.19, 'substrato della tirosinasi', 'melanosoma'),
    ('L-DOPA', 'N[C@@H](Cc1ccc(O)c(O)c1)C(=O)O', 197.19, 'intermedio della melanogenesi', 'melanosoma'),
    ('dopachinone', 'N[C@@H](CC1=CC(=O)C(=O)C=C1)C(=O)O', 195.17, 'bivio eu/feo', 'melanosoma'),
    ('L-cisteina', 'N[C@@H](CS)C(=O)O', 121.16, 'devia verso la feomelanina', 'melanosoma'),
    ('5-S-cisteinildopa', 'N[C@@H](Cc1cc(O)c(O)c(SC[C@H](N)C(=O)O)c1)C(=O)O', 316.33, 'precursore della feomelanina', 'melanosoma'),
    ('DHI (5,6-diidrossiindolo)', 'Oc1cc2cc[nH]c2cc1O', 149.15, 'unità dell\'eumelanina', 'melanosoma'),
    ('DHICA', 'OC(=O)c1cc2cc(O)c(O)cc2[nH]1', 193.16, 'unità dell\'eumelanina', 'melanosoma'),
    ('11-cis-retinale', 'CC1=C(C(C)(C)CCC1)/C=C/C(C)=C/C=C\\C(C)=C/C=O', 284.44, 'cromoforo dei pigmenti visivi', 'segmento esterno'),
    ('tutto-trans-retinale', 'CC1=C(C(C)(C)CCC1)/C=C/C(C)=C/C=C/C(C)=C/C=O', 284.44, 'prodotto della fotoisomerizzazione', 'segmento esterno'),
    ('cGMP', 'Nc1nc2n(cnc2c(=O)[nH]1)[C@@H]1O[C@@H]2COP(=O)(O)O[C@H]2[C@H]1O', 345.21, 'secondo messaggero, apre i canali CNG', 'segmento esterno'),
    ('GTP', 'Nc1nc2n(cnc2c(=O)[nH]1)[C@@H]1O[C@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)[C@@H](O)[C@H]1O', 523.18, 'substrato della guanilato ciclasi', 'segmento esterno'),
    ('colesterolo', 'C[C@H](CCCC(C)C)[C@H]1CC[C@H]2[C@@H]3CC=C4C[C@@H](O)CC[C@]4(C)[C@H]3CC[C@]12C', 386.65, 'lipide della barriera', 'strato corneo'),
    ('acido palmitico', 'CCCCCCCCCCCCCCCC(=O)O', 256.42, 'acido grasso libero della barriera', 'strato corneo'),
    ('ceramide NS (C24:0)', 'CCCCCCCCCCCCC/C=C/[C@@H](O)[C@H](CO)NC(=O)CCCCCCCCCCCCCCCCCCCCCCC', 650.1, 'lipide della barriera', 'strato corneo'),
    ('acido pirrolidoncarbossilico', 'OC(=O)[C@@H]1CCC(=O)N1', 129.11, 'NMF dalla filaggrina', 'strato corneo'),
    ('acido urocanico', 'OC(=O)/C=C/c1c[nH]cn1', 138.12, 'NMF dalla filaggrina (istidina)', 'strato corneo'),
    ('acido ialuronico (disaccaride)', 'CC(=O)N[C@H]1[C@H](O)O[C@H](CO)[C@@H](O)[C@@H]1O[C@@H]1O[C@H](C(=O)O)[C@@H](O)[C@H](O)[C@H]1O', 397.33, 'matrice del derma, lega acqua', 'derma'),
    ('idrossiprolina', 'OC(=O)[C@@H]1C[C@@H](O)CN1', 131.13, 'stabilità del collagene', 'derma'),
]


def registro_molecole():
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors
    out = []
    for nome, smi, mref, ruolo, comp in MOLECOLE:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            out.append(dict(nome=nome, valida=False)); continue
        mw = Descriptors.MolWt(m)
        out.append(dict(nome=nome, smiles=Chem.MolToSmiles(m), formula=rdMolDescriptors.CalcMolFormula(m),
                        massa=round(mw, 2), massa_riferimento=mref, scarto=round(mw - mref, 2),
                        ruolo=ruolo, compartimento=comp, valida=abs(mw - mref) < 0.6))
    return out


# ---- melanogenesi ------------------------------------------------------------------------------------
MEL = dict(
    Vmax_tyr=p('melanogenesi.tirosinasi.Vmax', 1.0, 'µM/s (relativo)', None, 'ITO08', 'ipotesi'),
    Km_tyr=p('melanogenesi.tirosinasi.Km', 300.0, 'µM', (150, 500), 'ITO08', 'stimato'),
    tirosina=p('melanogenesi.tirosina', 100.0, 'µM', (50, 200), 'ITO08', 'stimato'),
    cisteina=p('melanogenesi.cisteina_melanosoma', 2.0, 'µM', (0.5, 10), 'ITO08', 'calibrato',
               'scelta per avere 74% di eumelanina con MC1R attivo (DELBINO15)'),
    k_cis=p('melanogenesi.k_cisteina', 0.3, '1/(µM s)', None, 'ITO08', 'stimato', 'addizione rapida della cisteina al dopachinone'),
    k_ciclizzazione=p('melanogenesi.k_ciclizzazione', 1.0, '1/s', None, 'ITO08', 'stimato', 'ciclizzazione intramolecolare del dopachinone'),
    k_eu=p('melanogenesi.k_polimerizzazione_eu', 0.05, '1/s', None, 'ITO08', 'ipotesi'),
    k_feo=p('melanogenesi.k_polimerizzazione_feo', 0.05, '1/s', None, 'ITO08', 'ipotesi'),
)


def melanogenesi(mc1r_attivita=1.0, cisteina=None, ore=6.0):
    """Restituisce eumelanina e feomelanina prodotte (unità relative) e frazione di eumelanina.
    MC1R attivo -> cAMP -> MITF -> più tirosinasi; con meno tirosinasi il dopachinone si forma
    lentamente e la cisteina (fissa) ne cattura una parte maggiore (ITO08: 'feomelanina prima')."""
    P = MEL
    cis0 = P['cisteina'] if cisteina is None else cisteina
    V = P['Vmax_tyr'] * (0.15 + 0.85 * mc1r_attivita)
    # [tirosina, dopachinone, cisteina, cisteinildopa, dopacromo/DHI, eumelanina, feomelanina]
    def f(t, y):
        tyr, dq, cis, cd, dc, eu, feo = y
        v1 = V * tyr / (P['Km_tyr'] + tyr)
        vc = P['k_cis'] * dq * cis
        vz = P['k_ciclizzazione'] * dq
        rif_cis = 0.02 * (cis0 - cis)         # trasporto della cisteina nel melanosoma
        return [P['tirosina'] * 0.0005 - v1 * 0.5 - 0.0005 * tyr + v1 * 0.5,
                v1 - vc - vz, -vc + rif_cis, vc - P['k_feo'] * cd, vz - P['k_eu'] * dc,
                P['k_eu'] * dc, P['k_feo'] * cd]
    y0 = [P['tirosina'], 0, cis0, 0, 0, 0, 0]
    s = solve_ivp(f, (0, ore * 3600), y0, method='LSODA', rtol=1e-6, atol=1e-9)
    eu, feo = s.y[5, -1], s.y[6, -1]
    return dict(eumelanina=eu, feomelanina=feo, frazione_eu=eu / (eu + feo))


def calibra_cisteina(bersaglio=0.74):
    lo, hi = 0.01, 50.0
    for _ in range(40):
        m = np.sqrt(lo * hi)
        if melanogenesi(1.0, m)['frazione_eu'] > bersaglio:
            lo = m
        else:
            hi = m
    MEL['cisteina'] = m
    aggiorna('melanogenesi.cisteina_melanosoma', m, 'calibrato', f'frazione di eumelanina {bersaglio} con MC1R attivo')
    return m
