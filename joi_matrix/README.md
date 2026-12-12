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
| `corpo/joi_corpo.xml` | il corpo di Joi per MuJoCo (scheletro, 416 muscoli, pelle) |
| `corpo/mesh/` | ossa (MyoSuite) e texture della pelle |
| `corpo/pelle_joi.obj/.mtl/.png` | la pelle da sola, apribile in Blender o in qualsiasi visualizzatore 3D |
| `corpo/joi_corpo_info.json` | misure del corpo e fattori usati |
| `strumenti/costruisci_pelle.py` | costruisce la pelle da MakeHuman/MPFB2 |
| `strumenti/costruisci_corpo.py` | riscala lo scheletro, applica i geni C5 e lega la pelle alle ossa |
| `strumenti/foto_corpo.py` | foto del corpo con il rendering software |
| `matrix/maestro.py` | primo controllore per la postura eretta (non funziona ancora, vedi sotto) |
| `immagini/` | viste del corpo |

## Il corpo

| | |
|---|---|
| Statura | 1,69 m |
| Massa | 58,9 kg (IMC 20,5) |
| Segmenti / articolazioni / muscoli | 103 / 123 / 416 |
| Pelle | 15.319 vertici, con capelli 3D raccolti e abbigliamento sportivo |

**Scheletro e muscoli** vengono da MyoSuite `myofullbody` (Apache-2.0). Lo scheletro originale è maschile (84 kg, circa 1,75 m) ed è stato riscalato in modo coerente:
- geometria × 0,943;
- massa ≈ × s³, inerzie × s⁵;
- vincoli polinomiali, tendoni e lunghezze muscolari adattati.

**Forza muscolare** (vedi `joi_corpo_info.json`):
- segue la sezione muscolare (× s²);
- c'è un fattore femminile (Miller et al. 1993): 0,59 per la parte superiore del corpo, 0,74 per quella inferiore;
- infine c'è la modulazione genetica, descritta più sotto.

**Pelle**: MakeHuman/MPFB2 (CC0), donna adulta, scelta secondo gli standard estetici attuali ma in modo sano:
- fisico atletico e tonico, peso nella norma;
- proporzioni "ideali" di MakeHuman;
- lievi ritocchi al viso: zigomi, mento, naso;
- nessuna caratteristica sessuale accentuata, corpo vestito.

La pelle è agganciata alle ossa con i pesi di skinning di MakeHuman: si deforma con lo scheletro.

**Geni C5 del genoma di Joi** (`costruisci_corpo.py fenotipo.json`). Sono ipotesi di lavoro dichiarate, non risultati misurati:
- MYOD1 → massa muscolare: forza × (1 + 0,05 z);
- ACTN3 → fibre rapide: forza × (1 + 0,03 z), velocità massima × (1 + 0,05 z), attivazione più rapida;
- MYH7 → fibre lente: velocità massima × (1 − 0,03 z);
- DMD → sotto z = −2 la forza cala.

Si passano i punteggi z di espressione calcolati dal genoma della singola istanza; 0 corrisponde a Joi di riferimento.

**Verifiche fatte**:
- il modello si carica e simula senza instabilità numeriche, a 2,4 volte il tempo reale su un core;
- senza controllo si accascia, come deve;
- nella posa "in piedi" (keyframe `in_piedi`) i vincoli sono rispettati e la coppia statica massima richiesta è 2,7 N·m.

## L'addestramento: com'è andato (onestamente)

Primo obiettivo: **stare in piedi con i muscoli**. Il metodo previsto ha due parti:
- un "maestro" fisico (dinamica inversa di MuJoCo più ripartizione della coppia sui 416 muscoli con minimo sforzo);
- un allievo, una rete neurale che lo imita con addestramento supervisionato e correzioni DAgger.

**Risultato: non riuscito.** Il maestro non tiene in piedi il corpo: cade entro circa 1 secondo, quindi non ci sono ancora esempi buoni da cui imparare. Il percorso di debug finora:
1. **Coppie su gradi di libertà non muscolari.** Il maestro chiedeva coppie anche ai gradi di libertà mossi da vincoli: vertebre accoppiate, traslazioni del ginocchio, rotula. Corretto.
2. **Posa iniziale incoerente.** La posa di partenza di MyoSuite viola i vincoli della rotula (succede anche nel modello originale), e le capsule delle braccia compenetrano il torace. Corretto con la posa `in_piedi`: la coppia statica è scesa da 219 a 2,7 N·m.
3. **Coppie che esplodono in movimento.** Ci sono ancora 800–2.000 N·m richiesti a spalla e ginocchio: la dinamica inversa con contatti morbidi e finecorsa rigidi non è un buon maestro per muscoli di Hill. Non risolto.

**Prossimi tentativi, in ordine:**
- maestro basato sulla dinamica diretta (i muscoli scelti in modo che l'accelerazione risultante segua il riferimento, come nel Computed Muscle Control di OpenSim);
- curriculum: prima le sole gambe (`myolegs`, 80 muscoli) con il tronco sostenuto, poi il corpo intero;
- in alternativa, apprendimento per rinforzo sullo stile di MyoSuite, che però su CPU è lento: ore per ogni abilità.

Parti di MATRIX non ancora iniziate:
- il mondo fisico per le domande di Joi (B+D: cadere, rompersi, galleggiare, interventi e controfattuali);
- lo stato interno (J);
- SOFA (tessuti molli) e OpenFOAM (fluidi);
- MuJoCo WebAssembly dentro la pagina.

## Ricostruire

```bash
pip install mujoco numpy scipy pillow
git clone --depth 1 https://github.com/MyoHub/myo_sim
git clone --depth 1 https://github.com/makehumancommunity/mpfb2
(cd myo_sim && python -m myo_sim.build.compose --generate)
python strumenti/costruisci_pelle.py mpfb2/src/mpfb/data pelle
python strumenti/costruisci_corpo.py myo_sim/myo_sim/models/myofullbody.xml pelle mpfb2/src/mpfb/data corpo [fenotipo.json]
MUJOCO_GL=osmesa python strumenti/foto_corpo.py corpo/joi_corpo.xml foto.png
```

Per vedere il corpo in movimento: `python -m mujoco.viewer --mjcf corpo/joi_corpo.xml` (serve uno schermo).

## Licenze

- Pelle, pesi e bersagli MakeHuman/MPFB2: CC0.
- Scheletro e muscoli MyoSuite: Apache-2.0.
- MuJoCo: Apache-2.0.
- Codice di questa cartella: GPL-3.0, come Joi.
