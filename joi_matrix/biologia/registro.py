# Joi MATRIX, biologia — registro dei parametri e delle fonti (Gate 0).
# Ogni numero usato dai modelli passa da p(): valore, unità, intervallo, fonte, tipo.
#   tipo: 'misurato'  valore riportato da misure pubblicate
#         'stimato'   valore dedotto da misure vicine (altra regione, altra specie, media di studi)
#         'ipotesi'   scelta di modello non ancora misurabile
#         'calibrato' scelto dal codice per far coincidere un'uscita con un bersaglio dichiarato
# Le uscite di validazione usano bersagli DIVERSI da quelli di calibrazione.
import json, csv, os

_REG = {}

FONTI = {
    # ---- ottica della pelle -------------------------------------------------------------
    'JACQ98': 'Jacques SL. Skin optics. Oregon Medical Laser Center News, 1998.',
    'JACQ13': 'Jacques SL. Optical properties of biological tissues: a review. Phys Med Biol 58:R37-R61, 2013.',
    'PRAHL99': 'Prahl S. Tabulated molar extinction coefficient for hemoglobin in water. OMLC, 1999 (dati da MNE-Python, BSD-3).',
    'WANG95': 'Wang L, Jacques SL, Zheng L. MCML - Monte Carlo modeling of light transport in multi-layered tissues. Comput Methods Programs Biomed 47:131-146, 1995.',
    'MEGL02': 'Meglinski IV, Matcher SJ. Quantitative assessment of skin layers absorption and skin reflectance spectra simulation in the visible and near-infrared spectral regions. Physiol Meas 23:741-753, 2002.',
    'DONNER06': 'Donner C, Jensen HW. A spectral BSSRDF for shading human skin. Eurographics Symposium on Rendering, 2006.',
    'CHARDON91': 'Chardon A, Cretois I, Hourseau C. Skin colour typology and suntanning pathways. Int J Cosmet Sci 13:191-208, 1991.',
    'DELBINO15': 'Del Bino S et al. Chemical analysis of constitutive pigmentation of human epidermis reveals constant eumelanin to pheomelanin ratio. Pigment Cell Melanoma Res 28:707-717, 2015.',
    'CIE': 'CIE 015:2018 Colorimetry (osservatore 10 gradi, illuminante D65; tabelle da colour-science, BSD-3).',
    # ---- geni dei pigmenti -----------------------------------------------------------------
    'STURM08': 'Sturm RA et al. A single SNP in an evolutionary conserved region within intron 86 of the HERC2 gene determines human blue-brown eye color. Am J Hum Genet 82:424-431, 2008.',
    'LAMASON05': 'Lamason RL et al. SLC24A5, a putative cation exchanger, affects pigmentation in zebrafish and humans. Science 310:1782-1786, 2005.',
    'PROTA98': 'Prota G et al. Characterization of melanins in human irides and cultured uveal melanocytes from eyes of different colors. Exp Eye Res 67:293-299, 1998.',
    'ITO08': 'Ito S, Wakamatsu K. Chemistry of mixed melanogenesis - pivotal roles of dopaquinone. Photochem Photobiol 84:582-592, 2008.',
    # ---- occhio --------------------------------------------------------------------------------
    'NAVARRO85': 'Navarro R, Santamaria J, Bescos J. Accommodation-dependent model of the human eye with aspherics. JOSA A 2:1273-1281, 1985.',
    'THIBOS92': 'Thibos LN et al. The chromatic eye: a new reduced-eye model of ocular chromatic aberration in humans. Appl Opt 31:3594-3600, 1992.',
    'ATCH05': 'Atchison DA, Smith G. Chromatic dispersions of the ocular media of human eyes. JOSA A 22:29-37, 2005.',
    'SALMON06': 'Salmon TO, van de Pol C. Normal-eye Zernike coefficients and root-mean-square wavefront errors. J Cataract Refract Surg 32:2064-2074, 2006.',
    'THIBOS02': 'Thibos LN et al. Statistical variation of aberration structure and image quality in a normal population of healthy eyes. JOSA A 19:2329-2348, 2002.',
    'WATSON12': 'Watson AB, Yellott JI. A unified formula for light-adapted pupil size. J Vis 12(10):12, 2012.',
    'ELLIS81': 'Ellis CJ. The pupillary light reflex in normal subjects. Br J Ophthalmol 65:754-759, 1981.',
    'DRASDO74': 'Drasdo N, Fowler CW. Non-linear projection of the retinal image in a wide-angle schematic eye. Br J Ophthalmol 58:709-714, 1974.',
    'GOV00': 'Govardovskii VI et al. In search of the visual pigment template. Vis Neurosci 17:509-528, 2000.',
    'CURCIO90': 'Curcio CA et al. Human photoreceptor topography. J Comp Neurol 292:497-523, 1990.',
    'BAYLOR84': 'Baylor DA, Nunn BJ, Schnapf JL. The photocurrent, noise and spectral sensitivity of rods of the monkey Macaca fascicularis. J Physiol 357:575-607, 1984.',
    'SCHNAPF90': 'Schnapf JL, Nunn BJ, Meister M, Baylor DA. Visual transduction in cones of the monkey Macaca fascicularis. J Physiol 427:681-713, 1990.',
    'HAMER03': 'Hamer RD et al. Multiple steps of phosphorylation of activated rhodopsin can account for the reproducibility of vertebrate rod single-photon responses. J Gen Physiol 122:419-444, 2003.',
    'LAMB92': 'Lamb TD, Pugh EN. A quantitative account of the activation steps involved in phototransduction in amphibian photoreceptors. J Physiol 449:719-758, 1992.',
    'LAMB04': 'Lamb TD, Pugh EN. Dark adaptation and the retinoid cycle of vision. Prog Retin Eye Res 23:307-380, 2004.',
    'ANGUEYRA13': 'Angueyra JM, Rieke F. Origin and effect of phototransduction noise in primate cone photoreceptors. Nat Neurosci 16:1692-1700, 2013.',
    'EYE-02': 'Mathematical analysis of phototransduction reaction parameters in rods and cones. Sci Rep, 2022 (PMC9663442, CC BY 4.0).',
    'HECHT37': 'Hecht S, Haig C, Chase AM. The influence of light adaptation on subsequent dark adaptation of the eye. J Gen Physiol 20:831-850, 1937.',
    'CAMPBELL68': 'Campbell FW, Robson JG. Application of Fourier analysis to the visibility of gratings. J Physiol 197:551-566, 1968.',
    'CRONER95': 'Croner LJ, Kaplan E. Receptive fields of P and M ganglion cells across the primate retina. Vision Res 35:7-24, 1995.',
    # ---- pelle ----------------------------------------------------------------------------------
    'SANDBY03': 'Sandby-Moller J, Poulsen T, Wulf HC. Epidermal thickness at different body sites: relationship to age, gender, pigmentation, blood content, skin type and smoking habits. Acta Derm Venereol 83:410-413, 2003.',
    'EGAWA07': 'Egawa M, Hirao T, Takahashi M. In vivo estimation of stratum corneum thickness from water concentration profiles obtained with Raman spectroscopy. Acta Derm Venereol 87:4-8, 2007.',
    'SKIN-02': 'A biphasic multilayer computational model of human skin. Biomech Model Mechanobiol, 2021 (doi 10.1007/s10237-021-01424-w).',
    'SKIN-03': 'Anatomy, Skin (Integument), Epidermis. NCBI Bookshelf NBK470464.',
    'SKIN-05': 'Physiology, Integument. NCBI Bookshelf NBK554386.',
    'PENNES48': 'Pennes HH. Analysis of tissue and arterial blood temperatures in the resting human forearm. J Appl Physiol 1:93-122, 1948.',
    'STOLWIJK71': 'Stolwijk JAJ. A mathematical model of physiological temperature regulation in man. NASA CR-1855, 1971.',
    'PINNAGODA90': 'Pinnagoda J et al. Guidelines for transepidermal water loss (TEWL) measurement. Contact Dermatitis 22:164-178, 1990.',
    'BOUWSTRA06': 'Bouwstra JA, Ponec M. The skin barrier in healthy and diseased state. Biochim Biophys Acta 1758:2080-2095, 2006.',
    'RAWLINGS04': 'Rawlings AV, Harding CR. Moisturization and skin barrier function. Dermatol Ther 17:43-48, 2004.',
    'BOLANOWSKI88': 'Bolanowski SJ, Gescheider GA, Verrillo RT, Checkosky CM. Four channels mediate the mechanical aspects of touch. J Acoust Soc Am 84:1680-1694, 1988.',
    'JOHANSSON79': 'Johansson RS, Vallbo AB. Tactile sensibility in the human hand: relative and absolute densities of four types of mechanoreceptive units in glabrous skin. J Physiol 286:283-300, 1979.',
    'WOO14': 'Woo SH et al. Piezo2 is required for Merkel-cell mechanotransduction. Nature 509:622-626, 2014.',
    'CATERINA97': 'Caterina MJ et al. The capsaicin receptor: a heat-activated ion channel in the pain pathway. Nature 389:816-824, 1997.',
    'MCKEMY02': 'McKemy DD, Neuhausser WM, Julius D. Identification of a cold receptor reveals a general role for TRP channels in thermosensation. Nature 416:52-58, 2002.',
    'VOETS04': 'Voets T et al. The principle of temperature-dependent gating in cold- and heat-sensitive TRP channels. Nature 430:748-754, 2004.',
    'WEINSTEIN84': 'Weinstein GD, McCullough JL, Ross P. Cell proliferation in normal epidermis. J Invest Dermatol 82:623-628, 1984.',
    'SEVER79': 'Severinghaus JW. Simple, accurate equations for human blood O2 dissociation computations. J Appl Physiol 46:599-602, 1979.',
    'AGACHE80': 'Agache PG et al. Mechanical properties and Young\'s modulus of human skin in vivo. Arch Dermatol Res 269:221-232, 1980.',
}

TIPI = ('misurato', 'stimato', 'ipotesi', 'calibrato')


def p(nome, valore, unita, intervallo=None, fonte=None, tipo='misurato', nota=''):
    """Registra un parametro e ne restituisce il valore."""
    assert tipo in TIPI, tipo
    if fonte is not None:
        for f in fonte.split('+'):
            assert f in FONTI, f
    _REG[nome] = dict(valore=valore, unita=unita, intervallo=intervallo, fonte=fonte,
                      tipo=tipo, nota=nota)
    return valore


def aggiorna(nome, valore, tipo='calibrato', nota=None):
    _REG[nome]['valore'] = valore
    _REG[nome]['tipo'] = tipo
    if nota:
        _REG[nome]['nota'] = nota
    return valore


def registro():
    return dict(_REG)


def esporta(cartella):
    os.makedirs(cartella, exist_ok=True)
    def js(v):
        try:
            import numpy as np
            if isinstance(v, np.ndarray):
                return v.tolist()
            if isinstance(v, np.generic):
                return v.item()
        except ImportError:
            pass
        return v
    out = {k: {kk: js(vv) for kk, vv in d.items()} for k, d in sorted(_REG.items())}
    json.dump(out, open(os.path.join(cartella, 'parametri.json'), 'w'), indent=1, ensure_ascii=False)
    usate = sorted({f for d in _REG.values() if d['fonte'] for f in d['fonte'].split('+')})
    with open(os.path.join(cartella, 'fonti.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ID', 'Riferimento', 'Parametri'])
        for k in usate:
            w.writerow([k, FONTI[k], len([1 for d in _REG.values() if d['fonte'] and k in d['fonte'].split('+')])])
    conta = {t: sum(1 for d in _REG.values() if d['tipo'] == t) for t in TIPI}
    return conta
