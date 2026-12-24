# Joi MATRIX, biologia — ottica della pelle a strati.
# Strati (dall'alto): strato corneo, epidermide viva (melanina), derma papillare, plesso vascolare
# superficiale, derma reticolare, ipoderma (semi-infinito).
# Uscite: spettro di riflettanza diffusa, colore CIELAB/ITA, albedo sRGB lineare e distanza media di
# diffusione per canale (per il renderer), assorbimento per strato (per la termica e i fotorecettori
# della pelle non servono, ma l'energia assorbita dal sole sì).
import numpy as np
from .registro import p, aggiorna
from . import pigmenti as pg
from . import colore as col
from .luce_mc import simula

L = col.L          # 400..700 nm, passo 10

N_TESSUTO = p('pelle.indice_rifrazione', 1.40, '-', (1.37, 1.45), 'JACQ13', 'misurato')
G = p('pelle.anisotropia_g', 0.80, '-', (0.75, 0.9), 'JACQ13', 'misurato')

# spessori (µm) per regione: strato corneo, epidermide viva, derma papillare, plesso, reticolare
REGIONI = {
    #          SC    epid  papill plesso retic   sangue_rel  melanina_rel  nota
    'viso':   (10,   45,   100,   80,   1100,   1.25,       1.0),
    'corpo':  (15,   60,   100,   80,   1500,   1.0,        1.0),
    'labbra': (2,    40,   60,    120,  800,    4.0,        0.35),
    'palmo':  (300,  120,  120,   80,   1400,   1.1,        0.2),
    'orecchio': (10, 45,   80,    60,   600,    1.5,        1.0),
}
p('pelle.spessori_per_regione', {k: v[:5] for k, v in REGIONI.items()}, 'µm',
  'SC 10-20 (viso, avambraccio), 300-600 (palmo); epidermide viva 40-120; derma 0,6-2,5 mm',
  'SANDBY03+EGAWA07+SKIN-03', 'stimato', 'valori tipici per regione, non misure su una persona')
p('pelle.sangue_relativo_per_regione', {k: v[5] for k, v in REGIONI.items()}, 'x corpo', None, None, 'ipotesi',
  'labbra molto vascolarizzate e senza strato corneo spesso')
p('pelle.melanina_relativa_per_regione', {k: v[6] for k, v in REGIONI.items()}, 'x corpo', None, None, 'ipotesi',
  'palmi e labbra con meno melanina')

SANGUE = {  # frazione di volume di sangue per strato (corpo)
    'papillare': p('pelle.sangue.papillare', 0.02, 'frazione di volume', (0.01, 0.05), 'MEGL02', 'stimato'),
    'plesso': p('pelle.sangue.plesso', 0.08, 'frazione di volume', (0.03, 0.3), 'MEGL02', 'stimato'),
    'reticolare': p('pelle.sangue.reticolare', 0.01, 'frazione di volume', (0.005, 0.04), 'MEGL02', 'stimato'),
    'ipoderma': p('pelle.sangue.ipoderma', 0.005, 'frazione di volume', (0.002, 0.02), 'MEGL02', 'stimato'),
}
SCALA_SANGUE = p('pelle.sangue.scala', 1.0, 'x', (0.5, 2.0), None, 'calibrato', 'calibrato sul bersaglio a*')
SAT = p('pelle.saturazione_O2_capillare', 0.75, '-', (0.6, 0.9), 'MEGL02', 'stimato',
        'miscela di sangue arterioso e venoso nei plessi')


MUS500 = p('pelle.derma.mus_ridotto_500nm', 46.0, 'cm^-1', (30, 60), 'JACQ13', 'misurato', 'media delle misure di pelle')
B_MUS = p('pelle.derma.esponente_scattering', 1.421, '-', (1.0, 1.6), 'JACQ13', 'misurato')


def mus_ridotto_derma(l):
    """Scattering ridotto del derma: legge di potenza media della pelle (JACQ13, tabella delle
    misure in vitro); la forma Mie+Rayleigh di JACQ98 dà valori più bassi nel rosso."""
    return MUS500 * (l / 500.0) ** -B_MUS


def mus_ridotto_epidermide(l):
    return p('pelle.epidermide.scattering_x_derma', 2.0, 'x derma', (1.0, 2.0), 'JACQ13', 'calibrato',
                                          'estremo alto: con valori più bassi il modello non raggiunge la pelle chiara') * mus_ridotto_derma(l)


def mus_ridotto_ipoderma(l):
    return p('pelle.ipoderma.scattering_x_derma', 0.5, 'x derma', (0.3, 0.8), 'JACQ13', 'stimato') * mus_ridotto_derma(l)


def strati(regione='viso', l=550.0, genotipo=pg.GENOTIPO, sangue_extra=1.0, sat=None, fmel=None):
    sc, ep, pa, pl, re, srel, mrel = REGIONI[regione]
    sat = SAT if sat is None else sat
    fm = (pg.melanina_epidermica(genotipo) if fmel is None else fmel) * mrel
    feu = pg.frazione_eumelanina_pelle(genotipo)
    base = pg.mu_fondo(l)
    sang = pg.mu_sangue(np.array([l]), sat)[0]
    s = SCALA_SANGUE * srel * sangue_extra
    mua = [base,                                                    # strato corneo
           fm * pg.mu_melanina(l, feu) + (1 - fm) * base,           # epidermide viva
           SANGUE['papillare'] * s * sang + (1 - SANGUE['papillare'] * s) * base,
           SANGUE['plesso'] * s * sang + (1 - SANGUE['plesso'] * s) * base,
           SANGUE['reticolare'] * s * sang + (1 - SANGUE['reticolare'] * s) * base,
           SANGUE['ipoderma'] * s * sang + (1 - SANGUE['ipoderma'] * s) * base]
    mr_e, mr_d, mr_h = mus_ridotto_epidermide(l), mus_ridotto_derma(l), mus_ridotto_ipoderma(l)
    mus = np.array([mr_e, mr_e, mr_d, mr_d, mr_d, mr_h]) / (1 - G)
    spess = np.array([sc, ep, pa, pl, re, np.inf]) * 1e-4
    return spess, np.array(mua), mus


def spettro(regione='viso', fotoni=60000, **kw):
    Rd, prof, A = [], [], []
    for l in L:
        sp, mua, mus = strati(regione, l, **kw)
        r = simula(sp, mua, mus, [G] * 6, n=N_TESSUTO, fotoni=fotoni, dr_cm=0.002, nr=400)
        Rd.append(r['Rd']); prof.append(r['Rr']); A.append(r['A'])
    return dict(L=L, Rd=np.array(Rd), Rr=np.array(prof), r=r['r'], A=np.array(A))


def descrivi(s):
    lab = col.Lab(s['L'], s['Rd'])
    rgb = col.srgb_lineare(s['L'], s['Rd'])
    # distanza media di riemissione per lunghezza d'onda, poi media per canale
    r, Rr = s['r'], s['Rr']
    w = Rr * 2 * np.pi * r * (r[1] - r[0])
    rmedio = (w * r).sum(1) / np.maximum(w.sum(1), 1e-12)          # cm
    W = col.pesi_canali(s['L'])
    r_canali = (W * rmedio[:, None]).sum(0) * 10                  # mm
    return dict(Lab=lab, ITA=col.ITA(lab), albedo_srgb_lineare=rgb, srgb8=col.srgb8(rgb),
                r_medio_mm_canali=r_canali, Rd=s['Rd'])


def calibra(bersaglio_ITA=None, bersaglio_a=None, fotoni=30000, iterazioni=8):
    """Calibra melanina ancestrale (entro l'intervallo pubblicato) e scala del sangue sul viso."""
    global SCALA_SANGUE
    bersaglio_ITA = p('bersaglio.pelle.ITA_viso', 45.0, 'gradi', (41, 55), 'CHARDON91', 'ipotesi',
                      'classe "chiara" (41-55°): carnagione chiara e luminosa richiesta')
    bersaglio_a = p('bersaglio.pelle.a_viso', 10.0, 'CIELAB a*', (8, 14), 'CHARDON91', 'stimato',
                    'guancia di pelle chiara: rossore sano')
    k = pg.FORZA_ALLELI; s0 = SCALA_SANGUE
    for it in range(iterazioni):
        pg.FORZA_ALLELI = k
        SCALA_SANGUE = s0
        d = descrivi(spettro('viso', fotoni=fotoni))
        dITA = d['ITA'] - bersaglio_ITA
        da = d['Lab'][1] - bersaglio_a
        print(f'  calibrazione {it}: forza alleli {k:.3f} (melanina {pg.melanina_epidermica():.4f}) '
              f'sangue {s0:.3f} -> ITA {d["ITA"]:.1f} a* {d["Lab"][1]:.2f}')
        if abs(dITA) < 0.6 and abs(da) < 0.3:
            break
        # melanina = base * prodotto_fattori^k: si aggiorna il logaritmo della melanina
        m = pg.melanina_epidermica() * np.exp(0.04 * dITA)
        k = np.log(m / pg.MELANINA_ANCESTRALE) / np.log(pg.melanina_epidermica() / pg.MELANINA_ANCESTRALE) * k
        s0 *= np.exp(-0.08 * da)
    aggiorna('gene.pigmentazione.forza_alleli', k, 'calibrato', f'calibrata su ITA {bersaglio_ITA}° del viso')
    aggiorna('pelle.sangue.scala', s0, 'calibrato', f'calibrato su a* {bersaglio_a} del viso')
    p('pelle.melanina_epidermica_risultante', pg.melanina_epidermica(), 'frazione di volume', (0.013, 0.063),
      'JACQ98', 'calibrato', 'Jacques 1998 stima 1,3-6,3% per la pelle chiara: vedi limiti')
    m0 = k
    return m0, s0, d


def carica_calibrazione(file=None):
    """riprende i parametri calibrati da calibra_ottica.py (risultati/parametri.json)."""
    global SCALA_SANGUE
    import json, os
    f = file or os.path.join(os.path.dirname(__file__), 'risultati', 'parametri.json')
    d = json.load(open(f))
    pg.FORZA_ALLELI = d['gene.pigmentazione.forza_alleli']['valore']
    pg.IRIDE_MARRONE = d['iride.melanina_stroma_marrone']['valore']
    SCALA_SANGUE = d['pelle.sangue.scala']['valore']
