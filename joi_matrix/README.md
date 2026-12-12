# Joi MATRIX — il mondo cognitivo e il corpo di Joi (passo 1)

MATRIX unisce le proposte C (corpo e mondo), B (immaginazione fisica), D (causalità) e J
(stato interno) del piano di Joi.

Motore scelto: **MuJoCo** (Apache-2.0) al posto di NVIDIA Isaac Sim, per tre ragioni:
- gira senza GPU e senza il PC dell'utente;
- ha una versione WebAssembly, quindi potrà vivere dentro la pagina HTML di Joi;
- la licenza è compatibile con GPL-3.0.

Isaac Sim e Omniverse sono proprietari e richiedono una GPU RTX.

## Cosa c'è

| Percorso | Contenuto |
|---|---|
| `corpo/joi_corpo.xml` | il corpo di Joi per MuJoCo (scheletro, 416 muscoli, pelle, capelli) |
| `corpo/mesh/` | ossa (MyoSuite) e texture |
| `corpo/pelle_joi.*`, `corpo/capelli_joi.*` | pelle e capelli da soli, apribili in Blender |
| `corpo/joi_corpo_info.json` | misure del corpo, fattori, posa in piedi, tendini calibrati |
| `strumenti/costruisci_pelle.py` | forma del corpo da MakeHuman/MPFB2 (anatomia esterna) |
| `strumenti/aspetto_blender.py` | aspetto esterno rifatto in Blender: materiali, trucco, occhi, capelli, sopracciglia, ciglia, abiti; cottura delle texture; render Cycles |
| `strumenti/costruisci_corpo.py` | riscala lo scheletro, applica i geni C5, calibra i tendini, lega pelle e capelli alle ossa |
| `strumenti/foto_corpo.py` | foto del corpo con il rendering software di MuJoCo |
| `matrix/cmc.py` | **Computed Muscle Control** (come in OpenSim) per MuJoCo |
| `matrix/movimenti.py` | movimenti di riferimento con cinematica inversa (piedi fermi, baricentro sull'appoggio) |
| `matrix/dati_cmc.py`, `matrix/addestra.py` | dati del maestro CMC, rete motoria, DAgger, test cieco |
| `risultati/` | rete motoria addestrata (`rete_motoria_joi.npz`) e rapporto con tutte le misure |
| `immagini/` | render Blender e viste MuJoCo |

## Il corpo

| | |
|---|---|
| Statura | 1,69 m |
| Massa | 58,9 kg (IMC 20,5) |
| Segmenti / articolazioni / muscoli | 103 / 123 / 416 |
| Pelle | 14.677 vertici + capelli (calotta e coda, 824 vertici) come seconda pelle legata alla testa |

**Anatomia interna** (invariata rispetto alla versione precedente, approvata):
- scheletro e muscoli MyoSuite `myofullbody` (Apache-2.0), riscalati da uomo (84 kg, 1,75 m) a donna: geometria × 0,943, massa ≈ × s³, inerzie × s⁵;
- forza × s² con fattore femminile (Miller et al. 1993): 0,59 parte superiore, 0,74 inferiore;
- geni C5 (MYOD1, ACTN3, MYH7, DMD) come ipotesi di lavoro dichiarate.

**Due correzioni numeriche, non anatomiche** (fatte per il controllo motorio):
1. *Posa in piedi in equilibrio*: il baricentro ora cade a metà del piede (prima era dietro i talloni). Il corpo si inclina di 5,3° sulle caviglie, compensati da 6° di dorsiflessione.
2. *Calibrazione dei tendini* (come lo scaling dei tendini in OpenSim): nel modello MyoSuite composto 44 muscoli sono già tesi in piedi. L'obliquo esterno arriva al 226% della forza massima solo di tensione passiva, il retto dell'addome tira il busto in avanti con 46 N·m e gli erettori devono lavorare al 70% per stare dritti. Si allunga il tendine finché la fibra è a lunghezza ottimale in piedi; ossa, percorsi, inserzioni, forze massime e fibre non cambiano. Risultato: in piedi l'attivazione media scende dal 13% al 2,7%, un valore realistico.

**Aspetto esterno, rifatto in Blender** (`aspetto_blender.py`, Blender 5.3 come modulo Python). La forma resta quella MakeHuman: stessi vertici, stesse UV, stesso legame con lo scheletro. Gli elementi rifatti:
- pelle fisica: subsurface scattering, pori, variazioni di tono;
- trucco naturale "clean girl": incarnato luminoso, blush leggero, labbra nude rosate lucide, palpebre appena ombreggiate, unghie nude;
- occhi: iride nocciola procedurale con anello limbare e cornea lucida;
- sopracciglia folte pettinate verso l'alto (≈ 1.500 fibre) e ciglia (≈ 210 fibre);
- capelli: coda di cavallo alta e liscia, castano scuro, ≈ 24.000 ciocche aderenti al cranio, attaccatura irregolare come quella vera;
- abbigliamento sportivo coordinato verde salvia: top con scollo a U e leggings a vita alta.

Per MuJoCo tutto viene cotto in una texture 4096² della pelle e in una mesh dei capelli con texture a ciocche. Nella pagina le fibre vere non si possono usare: i capelli diventano calotta più coda.

## Il controllo motorio: Computed Muscle Control

`matrix/cmc.py` riproduce il CMC di OpenSim (Thelen, Anderson & Delp 2003; Thelen & Anderson 2006). Ogni 10 ms:
1. calcola le accelerazioni desiderate: q̈* = q̈_rif + kv (q̇_rif − q̇) + kp (q_rif − q), con kp = 100 e kv = 20;
2. linearizza in modo esatto la dinamica diretta, con i vincoli attivi di MuJoCo: S = M⁻¹ − M⁻¹Jᵀ(JM⁻¹Jᵀ+R)⁻¹JM⁻¹. La verifica sulle derivate numeriche dà errore relativo 0,000 su tre ordini di grandezza;
3. risolve l'ottimizzazione statica con OSQP: minimo sforzo Σa², errori di accelerazione pesati con l'inerzia, attuatori residui sulla base libera e di riserva sulle articolazioni (come OpenSim); contatti e finecorsa devono restare in compressione, con un vincolo morbido;
4. impone i **limiti di attivazione raggiungibile** nell'intervallo, dati dalla dinamica di attivazione (come OpenSim), e inverte la dinamica per ottenere le eccitazioni.

I punti 3 e 4 sono stati decisivi. Senza i limiti di attivazione, l'ottimo chiedeva a qualche muscolo di passare da 0 a 1 in 5 ms e il corpo divergeva. Con un vincolo di contatto rigido, il problema a volte non aveva soluzione e il risolutore restituiva valori senza senso.

**Qualità del maestro CMC** (residuo in % del peso corporeo; linee guida OpenSim, Hicks et al. 2015: forze residue sotto il 5% del peso):

| Movimento | Errore RMS | Residuo F medio | Momento residuo medio | Attivazione media |
|---|---|---|---|---|
| in piedi | 0,03° | 2,8% | 1,7 N·m | 3% |
| squat (46° di ginocchio) | 0,16° | 3,9% | 1,1 N·m | 5% |
| inchino | 0,09° | 2,3% | 1,1 N·m | 9% |
| braccia avanti, curl, saluto | 0,29–0,35° | 2,0–2,3% | 1,4–1,8 N·m | 4–6% |
| torsione del busto | 0,46° | 2,0% | 9,0 N·m | 8% |
| dondolo laterale | 0,12° | **7,1%** | 3,4 N·m | 5% |

Il dondolo laterale supera la soglia: lo spostamento laterale del peso richiede forze di attrito che il modello di contatto linearizzato non attribuisce bene ai piedi. È il punto debole dichiarato. OpenSim lo correggerebbe prima con l'RRA (riduzione dei residui), che qui non è ancora implementata.

@@ADDESTRAMENTO@@

## Ricostruire

```bash
pip install mujoco numpy scipy pillow osqp torch
pip install bpy            # Blender come modulo (Python 3.13), in un ambiente separato
git clone --depth 1 https://github.com/MyoHub/myo_sim
git clone --depth 1 https://github.com/makehumancommunity/mpfb2
(cd myo_sim && python -m myo_sim.build.compose --generate)
JOI_SENZA_CAPELLI=1 python strumenti/costruisci_pelle.py mpfb2/src/mpfb/data pelle
python strumenti/aspetto_blender.py pelle mpfb2/src/mpfb/data blender - 128   # (Python con bpy)
cp blender/{pelle_joi.png,capelli_joi.*} pelle/
python strumenti/costruisci_corpo.py myo_sim/myo_sim/models/myofullbody.xml pelle mpfb2/src/mpfb/data corpo [fenotipo.json]
MUJOCO_GL=osmesa python strumenti/foto_corpo.py corpo/joi_corpo.xml foto.png
python matrix/cmc.py corpo/joi_corpo.xml 2.0          # prova del CMC: stare in piedi 2 s
python matrix/addestra.py corpo/joi_corpo.xml risultati 4   # dimostrazioni, DAgger, test cieco
```

Per vedere il corpo in movimento: `python -m mujoco.viewer --mjcf corpo/joi_corpo.xml` (serve uno schermo).

## Licenze

- Pelle, pesi, bersagli e maschere delle texture MakeHuman/MPFB2: CC0.
- Blender (bpy): GPL; usato solo come strumento, non distribuito con Joi.
- OSQP: Apache-2.0. PyTorch: BSD (solo per l'addestramento).
- Scheletro e muscoli MyoSuite: Apache-2.0.
- MuJoCo: Apache-2.0.
- Codice di questa cartella: GPL-3.0, come Joi.
