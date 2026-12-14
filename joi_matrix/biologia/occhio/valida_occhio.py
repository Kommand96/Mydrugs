# Joi MATRIX, occhio — calibrazione e prove. Uso: python -m biologia.occhio.valida_occhio [cartella]
# Ogni prova è 'validazione' (bersaglio indipendente dai parametri) o 'verifica' (controlla che
# l'implementazione riproduca la fonte da cui viene il modello).
import sys, os, json, time
import numpy as np
from ..registro import p, aggiorna, esporta
from . import ottica as ot, fotorecettori as fr, fototrasduzione as ft, pupilla as pu, retina as rt

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'risultati')
os.makedirs(OUT, exist_ok=True)
prove = []


def prova(nome, valore, atteso, fonte, ok, tipo='validazione', nota=''):
    prove.append(dict(prova=nome, valore=valore, atteso=atteso, fonte=fonte, superata=bool(ok), tipo=tipo, nota=nota))
    print(f'  [{"OK" if ok else "NO"}] ({tipo}) {nome}: {valore} | atteso {atteso} ({fonte})')


t0 = time.time()
print('1. Ottica')
P = ot.potenza_parassiale(589.3)
prova('potenza dell\'occhio a 589 nm (D)', round(P, 2), '60,4 ± 0,5', 'NAVARRO85', abs(P - 60.4) < 0.5, 'verifica')
m = ot.mm_per_grado()
prova('ingrandimento retinico (mm per grado)', round(m, 4), '0,288 ± 0,01', 'DRASDO74', abs(m - 0.288) < 0.01)
Rx = {l: ot.rifrazione(3.0, l)[0] for l in (400, 555, 700)}
lca = Rx[700] - Rx[400]
thibos = lambda l: 1.68524 - 633.46 / (l - 214.102)
lca_t = thibos(700) - thibos(400)
prova('aberrazione cromatica longitudinale 400-700 nm (D), dispersione come l\'acqua', round(lca, 2),
      f'{lca_t:.2f} ± 0,35', 'THIBOS92', abs(lca - lca_t) < 0.35, nota='nessuna calibrazione')
prova('fuoco a 555 nm, pupilla 3 mm (D)', round(Rx[555], 2), '|x| < 0,5', 'NAVARRO85', abs(Rx[555]) < 0.5, 'verifica')
_, z6 = ot.rifrazione(6.0, 555)
prova('aberrazione sferica Z(4,0) a 6 mm (µm)', round(z6['c40'], 3), '0,128 ± 0,19 (2 DS)', 'SALMON06', -0.06 <= z6['c40'] <= 0.32)
Ma, _ = ot.rifrazione(3.0, 555, A=4.0, distanza_oggetto=250.0)
prova('accomodazione 4 D, oggetto a 25 cm (D)', round(Ma, 2), '|x| < 0,5', 'NAVARRO85', abs(Ma) < 0.5, 'verifica')
# dopo la prova: calibrazione della dispersione (dichiarata) per l'uso in MATRIX
if abs(lca - lca_t) >= 0.35:
    s = 1.0
    for _ in range(8):
        for k in ot.SCALA_DISP:
            ot.SCALA_DISP[k] = s
        lc = ot.rifrazione(3.0, 700)[0] - ot.rifrazione(3.0, 400)[0]
        s *= lca_t / lc
    for k in ot.SCALA_DISP:
        ot.SCALA_DISP[k] = s
    aggiorna('occhio.dispersione.scala_su_acqua', dict(ot.SCALA_DISP), 'calibrato',
             f'scala comune {s:.2f} per ottenere l\'aberrazione cromatica di THIBOS92 (la prova sopra resta non superata)')
    print(f'  calibrazione: dispersione x{s:.2f} -> LCA {ot.rifrazione(3.0, 700)[0] - ot.rifrazione(3.0, 400)[0]:.2f} D')

print('2. Sensibilità spettrale')
from colour.colorimetry import SDS_LEFS_SCOTOPIC, SDS_LEFS_PHOTOPIC
l = np.arange(400, 701, 1.0)
s = fr.sensibilita_coni(l)
Vs = np.interp(l, SDS_LEFS_SCOTOPIC['cie_1951'].wavelengths, SDS_LEFS_SCOTOPIC['cie_1951'].values)
rod_e = s['bastoncelli'] * l; rod_e /= rod_e.max()          # da quanti a energia
picco = l[rod_e.argmax()]
sel = (l >= 420) & (l <= 620)
err = np.sqrt(np.mean((np.log10(rod_e[sel]) - np.log10(Vs[sel])) ** 2))
prova('picco della sensibilità dei bastoncelli in energia (nm)', float(picco), '507 ± 4 (CIE V\'(λ))', 'GOV00', abs(picco - 507) <= 4)
prova('scarto log10 dalla curva scotopica CIE 420-620 nm', round(float(err), 3), '< 0,15', 'GOV00', err < 0.15)
Vp = np.interp(l, SDS_LEFS_PHOTOPIC['cie_2_1924'].wavelengths, SDS_LEFS_PHOTOPIC['cie_2_1924'].values)
lum = (2 * s['L'] + s['M']) * l; lum /= lum.max()
prova('picco della luminosità fotopica 2L+M in energia (nm)', float(l[lum.argmax()]), '555 ± 8 (CIE V(λ))', 'DARTNALL83',
      abs(l[lum.argmax()] - 555) <= 8)

print('3. Fototrasduzione (calibrazione: solo ampiezza e tempo al picco della risposta a un fotone)')
rb = ft.calibra('bastoncelli', p('bersaglio.bastoncelli.ampiezza_fotone', 0.7, 'pA', (0.5, 1.0), 'BAYLOR84', 'misurato'),
                p('bersaglio.bastoncelli.tempo_picco', 0.19, 's', (0.15, 0.25), 'BAYLOR84', 'misurato'))
rc = ft.calibra('coni', p('bersaglio.coni.ampiezza_fotone', 0.025, 'pA', (0.01, 0.05), 'SCHNAPF90', 'stimato'),
                p('bersaglio.coni.tempo_picco', 0.05, 's', (0.04, 0.06), 'SCHNAPF90', 'misurato'))
print(f'  bastoncelli: guadagno {rb[0]:.0f}, scambio Ca {rb[1]:.2f} s^-1; coni: guadagno {rc[0]:.0f}, scambio Ca {rc[1]:.2f} s^-1')
f = ft.Fotorecettori('bastoncelli'); J = f.stato_stazionario(1e4)[0]
prova('bastoncelli saturi alla luce del giorno (frazione di canali chiusi a 10^4 R*/s)', round(1 - J / f.P['Jd'], 3), '> 0,9',
      'BAYLOR84', 1 - J / f.P['Jd'] > 0.9)
f = ft.Fotorecettori('coni'); J = f.stato_stazionario(1e6)[0]
prova('coni non saturi a 10^6 R*/s (frazione chiusa)', round(1 - J / f.P['Jd'], 3), '< 0,9', 'ANGUEYRA13', 1 - J / f.P['Jd'] < 0.9)
s0 = ft.risposta_lampo('coni', 1.0, dt=1e-4)[1].max()
s4 = ft.risposta_lampo('coni', 1.0, fondo=1e4, dt=1e-4)[1].max()
I0 = 1e4 / (s0 / s4 - 1)
prova('legge di Weber nei coni: intensità di dimezzamento I0 (R*/s)', round(float(I0)), '1000-10000', 'ANGUEYRA13', 1000 <= I0 <= 10000)
t_, r0 = ft.risposta_lampo('coni', 1.0, dt=1e-4)
t_, r5 = ft.risposta_lampo('coni', 1.0, fondo=1e5, dt=1e-4)
q = t_[r5.argmax()] / t_[r0.argmax()]
prova('coni più rapidi su fondo luminoso (tempo al picco 10^5 / buio)', round(float(q), 2), '< 0,8', 'SCHNAPF90', q < 0.8)
amp = {n: ft.risposta_lampo('bastoncelli', n)[1].max() for n in (1, 3, 10, 30, 100, 300, 1000)}
mx = amp[1000]
ns = np.array(list(amp)); a = np.array(list(amp.values())) / mx
n_half = float(np.exp(np.interp(0.5, a, np.log(ns))))
prova('bastoncelli: lampo che dà metà risposta massima (R*)', round(n_half, 1), '10-100', 'BAYLOR84', 10 <= n_half <= 100)
t_, R = ft.risposta_singolo_fotone(prove=400)
cv = R.max(1).std() / R.max(1).mean()
prova('riproducibilità della risposta a un fotone (CV dell\'ampiezza)', round(float(cv), 3), '0,15-0,35', 'HAMER03+BAYLOR84',
      0.15 <= cv <= 0.35, nota='6 passi di fosforilazione (ipotesi)')

print('4. Adattamento al buio e pupilla')
t = np.arange(0, 45 * 60, 5.0)
_, sr, sc = pu.soglia_adattamento_buio(t)
rottura = t[np.argmax(sr < sc)] / 60
prova('rottura bastoncelli-coni dopo sbiancamento forte (min)', round(float(rottura), 1), '7-15', 'HECHT37', 7 <= rottura <= 15,
      nota='dipende da costanti stimate (tau di rigenerazione, elevazione)')
d_buio, d_luce = pu.diametro_adattato(0.001), pu.diametro_adattato(1e4)
prova('pupilla: buio 0,001 cd/m² e luce 10^4 cd/m² (mm)', [round(d_buio, 2), round(d_luce, 2)], 'buio 6-8,5; luce 2-3,5',
      'WATSON12', 6 <= d_buio <= 8.5 and 2 <= d_luce <= 3.5, 'verifica')
rp = pu.RiflessoPupillare(pu.diametro_adattato(1.0))
dts = 0.01; tt = np.arange(0, 3, dts); D = []
for ti in tt:
    D.append(rp.passo(dts, 1.0 if ti < 0.5 else 1000.0, ti))
D = np.array(D)
inizio = tt[np.argmax(D < D[0] - 0.02)] - 0.5
prova('riflesso pupillare: latenza della costrizione (s)', round(float(inizio), 2), '0,18-0,35', 'ELLIS81', 0.18 <= inizio <= 0.35, 'verifica')

print('5. Retina e sensibilità al contrasto')
fq = np.linspace(0.25, 80, 600)
fm, mt = ot.mtf_radiale(*ot.psf_policromatica(3.0, N=64, pad=6))
mtf_o = np.interp(fq, fm, np.nan_to_num(mt, nan=0))
csf = mtf_o * rt.apertura_coni(fq) * np.abs(rt.trasferimento_midget(fq))
fp = float(fq[csf.argmax()])
prova('frequenza di picco della sensibilità al contrasto (cicli/grado)', round(fp, 2), '2-6', 'CAMPBELL68', 2 <= fp <= 6,
      nota='ottica x apertura dei coni x campo recettivo midget; senza rumore')
ny = float(rt.nyquist_coni(0))
prova('limite di campionamento dei coni in fovea (cicli/grado)', round(ny, 1), '50-75 (acuità massima 50-60)', 'CURCIO90',
      50 <= ny <= 75)
mL = ot.mtf_radiale(*ot.psf_policromatica(3.0, pesi=fr.sensibilita_coni(np.arange(430, 691, 20.0))['L'], N=64, pad=6))
mS = ot.mtf_radiale(*ot.psf_policromatica(3.0, pesi=fr.sensibilita_coni(np.arange(430, 691, 20.0))['S'], N=64, pad=6))
vL = float(np.interp(10, mL[0], np.nan_to_num(mL[1]))); vS = float(np.interp(10, mS[0], np.nan_to_num(mS[1])))
prova('immagine dei coni S più sfocata (MTF a 10 cicli/grado, L vs S)', [round(vL, 3), round(vS, 3)], 'S < L', 'THIBOS92', vS < vL)

json.dump(prove, open(os.path.join(OUT, 'validazione_occhio.json'), 'w'), indent=1, ensure_ascii=False)
conta = esporta(os.path.join(OUT, 'occhio_parametri'))
v = [x for x in prove if x['tipo'] == 'validazione']
print(f'validazioni superate {sum(x["superata"] for x in v)}/{len(v)}, verifiche {sum(x["superata"] for x in prove if x["tipo"] == "verifica")}/'
      f'{len(prove) - len(v)}; parametri {conta}; {time.time() - t0:.0f} s')
