# Joi MATRIX, biologia — calibrazione e validazione dell'ottica di pelle, iride e sclera.
# Uso: python -m biologia.calibra_ottica [cartella_uscita]
# Scrive ottica.json (colori e diffusione per il renderer, per regione e per stato fisiologico)
# e validazione_ottica.json (prove con bersagli diversi da quelli di calibrazione).
import sys, os, json, time
import numpy as np
from . import registro as rg
from .registro import p
from . import pigmenti as pg, colore as col, ottica_pelle as op, ottica_occhio_esterno as oe
from .luce_mc import simula

rg.FONTI['ANDERSON81'] = 'Anderson RR, Parrish JA. The optics of human skin. J Invest Dermatol 77:13-19, 1981.'
rg.FONTI['VANDEHULST80'] = 'van de Hulst HC. Multiple light scattering, vol. 2. Academic Press, 1980 (valori tabulati usati da WANG95).'

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'risultati')
os.makedirs(OUT, exist_ok=True)
FOT = 40000
prove = []


def prova(nome, valore, intervallo, fonte, ok=None, nota=''):
    if ok is None:
        ok = intervallo[0] <= valore <= intervallo[1]
    prove.append(dict(prova=nome, valore=valore, atteso=intervallo, fonte=fonte, superata=bool(ok), nota=nota))
    print(f'  [{"OK" if ok else "NO"}] {nome}: {valore} atteso {intervallo} ({fonte})')


def js(d):
    return {k: (v.tolist() if hasattr(v, 'tolist') else v) for k, v in d.items()}


t0 = time.time()
print('1. Monte Carlo contro il caso esatto (lastra, spessore ottico 2, a=0,9, g=0,75)')
r = simula([0.02], [10.], [90.], [0.75], n=1.0, fotoni=1000000)
prova('MC: riflettanza diffusa', round(r['Rd'], 5), (0.09739 - 0.0007, 0.09739 + 0.0007), 'VANDEHULST80')
prova('MC: trasmissione totale', round(r['T'], 5), (0.66096 - 0.002, 0.66096 + 0.002), 'VANDEHULST80')

print('2. Calibrazione del colore della pelle (viso)')
op.calibra(fotoni=25000, iterazioni=10)

print('3. Pelle per regione e per stato')
pelle = {}
for reg in op.REGIONI:
    s = op.spettro(reg, fotoni=FOT)
    d = op.descrivi(s)
    pelle[reg] = js(d)
    print(f'  {reg}: Lab {d["Lab"].round(1)} ITA {d["ITA"]:.1f} sRGB {d["srgb8"]} r_mm {d["r_medio_mm_canali"].round(3)}')
    if reg == 'viso':
        sv = s
stati = {}
for nome, kw in [('rossore', dict(sangue_extra=2.0)), ('pallore', dict(sangue_extra=0.5)),
                 ('cianosi', dict(sat=0.35)), ('freddo', dict(sangue_extra=0.6, sat=0.6))]:
    d = op.descrivi(op.spettro('viso', fotoni=FOT, **kw))
    stati[nome] = js(d)
    print(f'  viso {nome}: Lab {d["Lab"].round(1)} sRGB {d["srgb8"]}')

print('4. Prove indipendenti sulla pelle')
Rd = np.array(pelle['viso']['Rd'])
Lw = col.L
prova('riflettanza a 700 nm (pelle chiara)', round(float(Rd[Lw == 700][0]), 3), (0.45, 0.70), 'ANDERSON81')
prova('riflettanza a 450 nm (pelle chiara)', round(float(Rd[Lw == 450][0]), 3), (0.15, 0.40), 'ANDERSON81')
w = Rd[Lw == 560][0] > Rd[Lw == 540][0] and Rd[Lw == 560][0] > Rd[Lw == 580][0]
prova('bande Q dell\'ossiemoglobina (W tra 540 e 580 nm)', [round(float(Rd[Lw == x][0]), 3) for x in (540, 560, 580)],
      'R(560) > R(540) e R(580)', 'PRAHL99', ok=w)
rc = pelle['viso']['r_medio_mm_canali']
prova('diffusione sotto la pelle: rosso > verde > blu (mm)', [round(x, 3) for x in rc], 'decrescente', 'JACQ13',
      ok=rc[0] > rc[1] > rc[2])
ga = {k: v for k, v in pg.GENOTIPO.items()}
for g in ('SLC24A5 rs1426654', 'SLC45A2 rs16891982'):
    ga[g] = {'SLC24A5 rs1426654': 'G/G', 'SLC45A2 rs16891982': 'C/C'}[g]
da = op.descrivi(op.spettro('viso', fotoni=FOT // 2, genotipo=ga))
prova('genotipo ancestrale SLC24A5/SLC45A2: pelle scura (ITA)', round(da['ITA'], 1), (-60, 28), 'LAMASON05+CHARDON91',
      nota='direzione dell\'effetto, non entità')
prova('rossore (sangue x2): aumento di a*', round(stati['rossore']['Lab'][1] - pelle['viso']['Lab'][1], 2), (2, 15), 'PRAHL99')
prova('cianosi (saturazione 35%): calo di a*', round(stati['cianosi']['Lab'][1] - pelle['viso']['Lab'][1], 2), (-15, -0.5), 'PRAHL99')
sp, mua, mus = op.strati('viso', 450.0)
a450 = simula(sp, mua, mus, [op.G] * 6, n=op.N_TESSUTO, fotoni=FOT)['A']
sp, mua, mus = op.strati('viso', 650.0)
a650 = simula(sp, mua, mus, [op.G] * 6, n=op.N_TESSUTO, fotoni=FOT)['A']
f650 = a650[3:].sum() / a650.sum(); f450 = a450[3:].sum() / a450.sum()
prova('il rosso arriva più in profondità (frazione dell\'assorbimento oltre il derma papillare, 650 vs 450 nm)',
      [round(float(f650), 3), round(float(f450), 3)], '650 > 450', 'JACQ13', ok=f650 > f450,
      nota='prima formulazione (assorbimento assoluto) sbagliata: il blu è assorbito di più ovunque')

print('5. Iride e sclera')
oe.calibra_iride(fotoni=15000)
Ri = oe.spettro_iride(fotoni=FOT)
iride = dict(Lab=col.Lab(Lw, Ri), albedo_srgb_lineare=col.srgb_lineare(Lw, Ri), srgb8=col.srgb8(col.srgb_lineare(Lw, Ri)), Rd=Ri)
gb = dict(pg.GENOTIPO); gb['HERC2 rs12913832'] = 'G/G'
Rb = oe.spettro_iride(fotoni=FOT, genotipo=gb)
iride_blu = dict(Lab=col.Lab(Lw, Rb), srgb8=col.srgb8(col.srgb_lineare(Lw, Rb)), Rd=Rb)
gm = dict(pg.GENOTIPO); gm['HERC2 rs12913832'] = 'A/G'
Rm = oe.spettro_iride(fotoni=FOT, genotipo=gm)
iride_ag = dict(Lab=col.Lab(Lw, Rm), srgb8=col.srgb8(col.srgb_lineare(Lw, Rm)), Rd=Rm)
Rs = oe.spettro_sclera(fotoni=FOT)
sclera = dict(Lab=col.Lab(Lw, Rs), albedo_srgb_lineare=col.srgb_lineare(Lw, Rs), srgb8=col.srgb8(col.srgb_lineare(Lw, Rs)), Rd=Rs)
for k, v in [('iride A/A', iride), ('iride A/G', iride_ag), ('iride G/G', iride_blu), ('sclera', sclera)]:
    print(f'  {k}: Lab {np.round(v["Lab"], 1)} sRGB {v["srgb8"]}')
prova('HERC2 G/G: iride azzurra (b* < 0) senza pigmento blu', round(float(iride_blu['Lab'][2]), 1), (-40, 0), 'STURM08')
prova('HERC2 A/A: iride marrone (b* > 0, L* < 40)', [round(float(x), 1) for x in iride['Lab']], 'b*>0, L*<40', 'STURM08',
      ok=iride['Lab'][2] > 0 and iride['Lab'][0] < 40)
prova('eterozigote A/G: intermedio per luminosità', [round(float(iride_blu['Lab'][0]), 1), round(float(iride_ag['Lab'][0]), 1),
      round(float(iride['Lab'][0]), 1)], 'G/G > A/G > A/A', 'STURM08',
      ok=iride_blu['Lab'][0] > iride_ag['Lab'][0] > iride['Lab'][0])
prova('sclera bianca (L* > 80, |a*|,|b*| < 8)', [round(float(x), 1) for x in sclera['Lab']], 'bianca', None,
      ok=sclera['Lab'][0] > 80 and abs(sclera['Lab'][1]) < 8 and abs(sclera['Lab'][2]) < 8)

m, rr = pg.melanina_capelli()
uscita = dict(lunghezze_onda_nm=Lw.tolist(), genotipo=pg.GENOTIPO, pelle=pelle, stati_viso=stati,
              iride=js(iride), iride_AG=js(iride_ag), iride_GG=js(iride_blu), sclera=js(sclera),
              capelli=dict(melanina=m, rossore=rr),
              melanina_epidermica=pg.melanina_epidermica(), saturazione=op.SAT, scala_sangue=op.SCALA_SANGUE)
json.dump(uscita, open(os.path.join(OUT, 'ottica.json'), 'w'), indent=1)
json.dump(prove, open(os.path.join(OUT, 'validazione_ottica.json'), 'w'), indent=1, ensure_ascii=False)
conta = rg.esporta(OUT)
print(f'prove superate {sum(x["superata"] for x in prove)}/{len(prove)}; parametri {conta}; {time.time() - t0:.0f} s')
