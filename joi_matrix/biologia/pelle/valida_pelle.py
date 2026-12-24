# Joi MATRIX, pelle — prove. Uso: python -m biologia.pelle.valida_pelle [cartella]
import sys, os, json, time
import numpy as np
from ..registro import esporta
from . import meccanica as mc, termica as tm, barriera as ba, recettori as rc, ricambio as rb, molecole as mo

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'risultati')
os.makedirs(OUT, exist_ok=True)
prove = []


def prova(nome, valore, atteso, fonte, ok, tipo='validazione', nota=''):
    prove.append(dict(prova=nome, valore=valore, atteso=atteso, fonte=fonte, superata=bool(ok), tipo=tipo, nota=nota))
    print(f'  [{"OK" if ok else "NO"}] ({tipo}) {nome}: {valore} | atteso {atteso} ({fonte})')


t0 = time.time()
print('1. Meccanica')
r = mc.indentazione(1.0, 0.01, omogeneo_kPa=50.0)
prova('elementi finiti contro il punzone piatto su semispazio (modulo ricostruito, kPa)', round(r['E_efficace_kPa'], 1),
      '50 ± 3', 'JOHNSON85', abs(r['E_efficace_kPa'] - 50) < 3, 'verifica')
Ee = {a: mc.indentazione(a, 0.01)['E_efficace_kPa'] for a in (0.25, 1.0, 4.0)}
prova('modulo efficace che cala con la dimensione del punzone (strati più morbidi in profondità)',
      {k: round(v, 1) for k, v in Ee.items()}, 'decrescente', 'SKIN-02', Ee[0.25] > Ee[1.0] > Ee[4.0])
prova('modulo efficace con punzoni di 1-4 mm (kPa)', [round(Ee[1.0], 1), round(Ee[4.0], 1)], '5-60 (indentazione in vivo, indicativo)',
      'SKIN-02', 5 <= Ee[4.0] and Ee[1.0] <= 60)
s_secco = mc.indentazione(0.25, 0.005, idratazione=0.1)['E_efficace_kPa']
s_umido = mc.indentazione(0.25, 0.005, idratazione=0.9)['E_efficace_kPa']
prova('strato corneo idratato più morbido (punzone 0,25 mm, kPa)', [round(s_secco, 1), round(s_umido, 1)], 'secco > idratato',
      'SKIN-02', s_secco > s_umido, 'verifica')

print('2. Calore')
T = {}
for Ta in (20, 25, 28, 34):
    pt = tm.PelleTermica(dz_mm=0.1); T[Ta] = float(pt.equilibrio(Ta)); T[f's{Ta}'] = pt.sudore
print('  pelle a regime:', {k: round(v, 2) for k, v in T.items()})
prova('neutralità: pelle a 28 °C di ambiente (calibrazione)', round(T[28], 2), '34,0 ± 0,3', 'HARDY38', abs(T[28] - 34) < 0.3, 'verifica')
prova('pelle a 20 °C di ambiente, nuda a riposo (°C)', round(T[20], 2), '28,5-31,5', 'HARDY38', 28.5 <= T[20] <= 31.5)
prova('pelle a 25 °C di ambiente (°C)', round(T[25], 2), '31-33,5', 'HARDY38', 31 <= T[25] <= 33.5)
prova('sudore assente a 25 °C, presente a 34 °C (g/m²/h)', [round(T['s25'], 1), round(T['s34'], 1)], '0 e > 0', 'STOLWIJK71',
      T['s25'] == 0 and T['s34'] > 0)
# contatto con un oggetto caldo: temperatura alla giunzione dermo-epidermica e nocicettori
def contatto(Tobj, durata=3.0):
    pt = tm.PelleTermica(dz_mm=0.02); pt.equilibrio(25.0)
    tc = rc.Termocettori(); dt = 1e-3; tsup = None; imp = 0
    for i in range(int(durata / dt)):
        pt.passo(dt, contatto=(Tobj, 1500.0))
        Tj = pt.temperatura_a(0.08)
        if tsup is None and Tj > 43.0:
            tsup = i * dt
        imp += tc.passo(dt, Tj)['calore_nocivo']
    return tsup, imp
ts50, n50 = contatto(50.0); ts40, n40 = contatto(40.0)
prova('oggetto a 50 °C: giunzione sopra 43 °C (s) e impulsi nocicettivi', [None if ts50 is None else round(ts50, 2), int(n50)],
      'sotto 2 s, impulsi > 0', 'CATERINA97', ts50 is not None and ts50 < 2 and n50 > 0, 'verifica')
prova('oggetto a 40 °C: nessun impulso nocicettivo', int(n40), '0', 'CATERINA97', n40 == 0, 'verifica')
tc = rc.Termocettori(); f32 = sum(tc.passo(1e-3, 32.0)['freddo'] for _ in range(2000))
tc = rc.Termocettori(); f38 = sum(tc.passo(1e-3, 38.0)['freddo'] for _ in range(2000))
prova('fibre del freddo attive a 32 °C e silenti a 38 °C (impulsi in 2 s)', [f32, f38], '>0 e 0', 'MCKEMY02', f32 > 0 and f38 == 0, 'verifica')
po = [float(rc.p_aperto('TRPV1', 37)), float(rc.p_aperto('TRPV1', 48))]
prova('TRPV1: probabilità di apertura a 37 e 48 °C', [round(x, 3) for x in po], '< 0,2 e > 0,5', 'CATERINA97+VOETS04',
      po[0] < 0.2 and po[1] > 0.5, 'verifica')

print('3. Tatto')
fr = [1, 2, 5, 10, 20, 40, 80, 150, 250, 400, 700]
mig = {}
for tipo in ('SA1', 'RA1', 'PC'):
    th = [rc.soglia_sinusoide(tipo, f) for f in fr]
    mig[tipo] = (fr[int(np.argmin(th))], round(min(th), 3))
prova('frequenze migliori SA1 / RA1 / PC (Hz) e soglie (µm)', mig, 'SA1 ≤ 10; RA1 10-60; PC 150-350, soglia PC < 0,5 µm',
      'BOLANOWSKI88+JOHANSSON79', mig['SA1'][0] <= 10 and 10 <= mig['RA1'][0] <= 60 and 150 <= mig['PC'][0] <= 350 and mig['PC'][1] < 0.5,
      'verifica', 'filtri stimati conoscendo le curve: coerenza, non prova indipendente')

print('4. Barriera')
t0w = ba.tewl(); t_het = ba.tewl(genotipo={'FLG': 'null/wt'}); t_ad = ba.tewl(ceramidi_rel=0.6, genotipo={'FLG': 'null/wt'})
prova('TEWL di base (calibrazione, g/m²/h)', round(t0w, 2), '6', 'PINNAGODA90', abs(t0w - 6) < 0.01, 'verifica')
prova('portatrice di un allele FLG nullo: TEWL un po\' più alta', round(t_het / t0w, 2), '1,0-1,6 x', 'PALMER06+KEZIC08', 1.0 < t_het / t0w <= 1.6)
prova('barriera di tipo atopico (ceramidi -40% + FLG nullo): TEWL', round(t_ad, 1), '1,5-4 x normale (circa 9-25)', 'BOUWSTRA06',
      1.5 <= t_ad / t0w <= 4)

print('5. Ricambio e molecole')
tt, rr = rb.tempo_transito()
prova('tempo di ricambio dell\'epidermide (giorni)', round(tt, 1), '28-60', 'WEINSTEIN84', 28 <= tt <= 60,
      nota='solo la desquamazione è calibrata (16 strati di corneo)')
mol = mo.registro_molecole()
prova('strutture delle molecole: massa calcolata = massa di riferimento', f'{sum(m["valida"] for m in mol)}/{len(mol)}', 'tutte',
      'PUBCHEM', all(m['valida'] for m in mol), 'verifica')
mo.calibra_cisteina()
fe = [mo.melanogenesi(a)['frazione_eu'] for a in (1.0, 0.5, 0.2)]
prova('MC1R meno attivo -> più feomelanina (frazione di eumelanina)', [round(x, 3) for x in fe], 'decrescente', 'ITO08',
      fe[0] > fe[1] > fe[2])

json.dump(prove, open(os.path.join(OUT, 'validazione_pelle.json'), 'w'), indent=1, ensure_ascii=False)
json.dump(mol, open(os.path.join(OUT, 'molecole.json'), 'w'), indent=1, ensure_ascii=False)
conta = esporta(os.path.join(OUT, 'pelle_parametri'))
v = [x for x in prove if x['tipo'] == 'validazione']
print(f'validazioni superate {sum(x["superata"] for x in v)}/{len(v)}, verifiche {sum(x["superata"] for x in prove if x["tipo"] == "verifica")}/'
      f'{len(prove) - len(v)}; parametri {conta}; {time.time() - t0:.0f} s')
