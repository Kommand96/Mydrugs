# Joi 6.5.3 — l'omeostasi

Questa cartella costruisce **il corpo di Joi**: Physiomodel intero (tutti i sistemi d'organi,
derivato da HumMod) compilato in WebAssembly e pilotabile dalla pagina, più il sé che lo legge e
lo regola e CTCS-HRRL che ci vive dentro scegliendo comportamenti.

Tre pezzi, in ordine di dipendenza:

1. **il corpo** — `modelica/JoiCorpo.mo` + `modelica/JoiSetup.mo`, Physiomodel 1.0.0 chiuso e
   pronto, esportato come FMU 2.0 di co-simulazione e compilato in WebAssembly con Emscripten.
   Il ponte verso JavaScript è `wasm/joi_corpo_glue.c`, la classe è `js/corpo.js`.
2. **il sé** — `js/se_omeostatico.js`: legge dieci variabili interocettive, ne prevede il
   cambiamento con un lettore NLMS (la stessa regola di `previsione65`), sposta i punti di
   equilibrio e i pesi delle pulsioni di CTCS-HRRL (allostasi) e muove dieci guadagni veri di
   Physiomodel che gli sono concessi (predisposizione).
3. **CTCS-HRRL** — `js/ctcs_hrrl.js` + `js/azioni.js`: sceglie fra dieci comportamenti (mangiare
   carboidrati, proteine, grassi; bere; riposare; dormire; camminare; correre; coprirsi;
   scoprirsi) avendo Physiomodel come sistema su cui gira.

L'anello intero gira in un Web Worker a tempo reale (`js/worker_omeostasi.js`): 1 s di pagina =
1 s di fisiologia, come chiesto.

## Licenze

Tutto compatibile GPL-3.0: Physiomodel sta sotto «Physiomodel License 1.0», che è la GPL-3.0 per
chiunque non sia un partner commerciale dell'autore; Physiolibrary 2.3.2 sotto BSD 3-Clause;
OpenModelica sotto OSMC-PL o GPL-3.0 a scelta; Emscripten sotto MIT/NCSA; l'articolo CTCS-HRRL
(IEEE TNNLS) sotto CC BY 4.0, e qui c'è solo una riscrittura dell'algoritmo. Joi resta GPL-3.0.

## Come si costruisce

    strumenti/prepara_librerie.sh      # OpenModelica, Physiolibrary 2.3.2, Physiomodel 1.0.0 + rattoppi
    strumenti/genera_setup.py          # scrive modelica/JoiSetup.mo dai 65 segnali di ConstantSetup
    strumenti/costruisci_corpo.sh      # FMU -> WebAssembly (circa 80 s su 4 fili)

Ne escono `joicorpo.js` + `joicorpo.wasm` (circa 10 MB), la cartella `resources` con
`JoiCorpo_init.bin` e i `JoiCorpo_Jac*.bin` (che il runtime legge all'avvio), `io/input.txt`
(gli ingressi di Physiomodel, letti a percorso relativo) e `corpo_variabili.json` con il GUID e
7127 variabili indirizzabili: i segnali del bus, i 66 ingressi `az_*` e tutti i parametri.

## I rattoppi, e perché

`rattoppi/*.diff` tocca le librerie di terzi; `strumenti/rattoppa_fmu.py` tocca le fonti C che
OpenModelica rigenera a ogni esportazione. Ciascuno porta scritto il perché. In breve:

| dove | perché |
|---|---|
| Physiolibrary `Blocks.mo` | lo Spline disabilitato restituiva un `Real[1,1]` dove ne serve uno `[:,4]` |
| Physiolibrary `Types.mo` | OpenModelica 1.28 non deduce i sotto-bus dei tessuti come connettori espandibili |
| Physiomodel `package.mo` | `sCO` indeterminata a lambda=0 dell'omotopia; e una postura enumerata legata a una costante reale |
| fonti C dell'FMU (4 rattoppi) | firme f2c discordi che rompono il WebAssembly, e il `threadData` globale che senza pthreads non veniva mai scritto |

L'ultimo è il più importante: senza, ogni `assert` di Physiomodel diventa un'uscita secca invece
del salto che il risolutore non lineare prende per riprovare, e il corpo non parte proprio.

Al modello mancavano inoltre due segnali del bus che nessun sottosistema di `Physiomodel_Main`
scrive (`Exercise_MusclePump_Effect` e `DialyzerActivity_UreaFlux`): li aggiunge `JoiCorpo.mo`,
trovati appiattendo il modello e cercando i gruppi di alias senza sorgente.

## `JoiSetup.mo`: perché il setup originale non si può toccare

`Physiomodel.Setup.ConstantSetup` legge i suoi 65 valori da file con `readReal(...)`: in FMI
quelle diventano variabili con `causality="calculatedParameter"`, che **non si scrivono**. Senza
di esse il corpo è un filmato, non un sistema su cui agire. `strumenti/genera_setup.py` rilegge
`ConstantSetup` dal `package.mo` (dichiarazioni, valori, e i 65 `connect` verso il bus — 26 dei
quali hanno uno spazio di troppo, `busConnector. Nome`) e ne scrive un rimpiazzo con un
`parameter` vero per ciascun segnale. `checkModel(JoiSetup)` passa: 130 equazioni e 130 variabili.

Due inciampi, risolti:

* **OpenModelica piega via i parametri costanti.** Alla prima esportazione solo 27 dei 67 `az_*`
  esistevano ancora nel `modelDescription.xml`. Serve `annotation (Evaluate=false)` su ognuno:
  così ne restano 66 su 67, tutti `tunable`.
* **`az_Status_Posture` resta `fixed`** perché finisce in un `integer(u)` che indicizza vettori.
  Si aggira tenendo la postura a `SteadyState` (4) e muovendo invece i sei parametri
  `*TorsoHydrostatics.{arty,vein}FractGz[...SteadyState]`, che per di più rendono la postura
  continua (`js/azioni.js`, `frazioniPostura`) e non fanno scattare un evento del risolutore.

## Il rene, e la lezione sulle radici

Con `JoiSetup` il corpo partiva con **il rene in uno stato non fisiologico**: GFR 2,12e-5 invece
di 2,25e-6 m³/s, pO2 tubulare a −17241 Pa invece di +2637, e in un'ora perdeva 1,4 K di
temperatura e 0,23 di pH. Gli stessi numeri erano comparsi prima con `--fmiFilter=internal`, e
in un primo momento era stato dato la colpa al filtro: **era sbagliato**. La causa vera è che
`Physiomodel.Water.Kidney.Glomerulus` è un sistema quadratico

    q2 = q1 + filtrate.q ;  c2 = q1·c1/q2 ;  COP2 = c2·R·T
    filtrate_pressure = max(0, Pglom − COP2) ;  filtrate.q = −K·(filtrate_pressure − Ppelvi)

con **due radici**: quella buona e una con `q2 < 0` (plasma che esce all'indietro) e perciò
`COP2 = −27271 Pa`. Il risolutore non lineare prende l'una o l'altra a seconda del punto da cui
parte, e il punto di partenza cambia se cambia l'insieme delle variabili esportate. La cura è
inchiodare la radice giusta con i valori di avvio presi dalla simulazione di riferimento — sette
`start` in `JoiCorpo.mo`, su `c1, c2, q1, q2, COP1, COP2, filtrate_pressure`. Dopo di che il
corpo con `JoiSetup` riproduce il corpo validato a otto cifre, a t=0, a t=60 s e a t=3600 s.

Morale: quando un modello Modelica grande «cambia comportamento» cambiando un'opzione del
compilatore, prima di accusare l'opzione conviene cercare un sistema non lineare con più radici.

## I segnali morti del bus

Quindici dei 65 segnali di setup **nessuno li legge** in Physiomodel 1.0.0: scriverli non fa
niente. Sono `DialyzerActivity_UltrafiltrationRate`, `DietIntakeElectrolytes_PO4`, `…_SO4`,
`DietIntakeH2O_Rate`, `GILumenVomitus_ClLoss`, `Hemorrhage_H2ORate`, `…_PlasmaRate`,
`…_ProteinRate`, `IVDripProteinRate`, `IVDrip_H2ORate`,
`Kidney_NephronCount_Filtering_xNormal`, `Thorax_LungInflation`, `Transfusion_H2ORate`,
`…_PlasmaRate`, `…_ProteinRate`.

È per questo che «bere» all'inizio non faceva assolutamente nulla (risultato identico a
«riposare» in tutte le cifre): passava per `DietIntakeH2O_Rate`. Le leve vere sono
`water.GILumen.Normal.k` (2,3148e-8 m³/s, moltiplicato dentro il modello per la sete
osmorecettiva) e `electrolytes.sodium.gILumen.Constant7.k`; `js/azioni.js` ora usa quelle.

## Scrivere un parametro mentre il corpo gira

Il `fmu_model_interface.c.inc` di OpenModelica, su `_tunable_dirty`, rifà l'iterazione degli
eventi e rimette in piedi CVODE: scrivere un parametro durante la co-simulazione funziona. Ma un
**gradino** può ammazzare il risolutore lo stesso: portare l'obiettivo di carboidrati da 900 a
3600 in un colpo dà CVODE −4 a t=64 s. Per questo `js/corpo.js` ha la classe `Comandi`, che
porta ogni canale al valore voluto con una rampa a pendenza limitata (30 s bastano).

## Misure

### Il corpo, contro la simulazione di riferimento `omc` (DASSL, tolleranza 1e-5)

| grandezza | riferimento a t=3600 s | WebAssembly a t=3600 s |
|---|---|---|
| temperatura centrale | 310,160625370 K | 310,160593710 K |
| pH arterioso | 7,418543386 | 7,418533056 |
| osmolarità del liquido extracellulare | 285,974894 mosm/l | 285,974896 mosm/l |
| glucosio | 6,177817 mmol/l | 6,177805 mmol/l |
| frequenza cardiaca | 1,158215 Hz (69,5/min) | 1,158214 Hz |

Sette cifre di accordo dopo un'ora di tempo fisiologico, **senza deriva**: il corpo sta nel suo
stato di riposo. L'accordo non cambia col passo di comunicazione (dt da 0,01 a 1 s danno le
stesse 9 cifre) né con la tolleranza.

Costo: inizializzazione 0,43 s una volta sola; **2,18 ms di CPU per secondo fisiologico**, cioè
lo 0,22 % di un core a tempo reale. Il modulo pesa 10,1 MB di WebAssembly.

### Salvare e ripristinare lo stato

`fmi2GetFMUstate`/`fmi2SetFMUstate` (`joi_salva`/`joi_ripristina`) **non sono affidabili su questo
modello**, ed è una cosa da sapere prima di appoggiarci qualcosa:

* subito dopo il salvataggio il ripristino riesce, anche due volte di fila;
* ma **dopo un passo** il ripristino di quello stesso stato può fallire con `fmi2Error` (3). Il
  motivo, letto nel log del runtime: il ripristino fa ripartire l'iterazione degli eventi, e il
  sistema non lineare 10987 (`gases.oxygen.tissuesO2.skinO2.O2Tissue.FCOHb`) va a NaN e non
  converge. Non è un errore di uso: lo stato FMI non porta con sé il punto di partenza di tutti i
  sistemi non lineari, e Physiomodel ne ha parecchi con più di una radice (vedi il glomerulo).
* Per questo `prove/diagnosi_netf.js` **non** usa il ripristino per provare un'azione e tornare
  indietro: istanzia un corpo nuovo per ogni comportamento. Costa 1,8 s a corpo, e funziona sempre.

Quando riesce, il ripristino ha queste proprietà, misurate:

* **lo stato torna esatto**: salvato a t=60 s (T = 310,113663165041), corso fino a t=120 s e
  ripristinato, la temperatura torna identica al bit;
* **il seguito no**: ripartendo dallo stato ripristinato e rifacendo gli stessi 60 s si ottiene
  310,080966373312 invece di 310,080966202958, cioè **si separa alla decima cifra**. La storia
  interna di CVODE (passi, ordine) non fa parte dello stato FMI;
* **il tempo non viene ripristinato**: `corpo.tempo` va risistemato a mano.

Quindi: non è un «rewind» esatto bit per bit della traiettoria, e non è nemmeno sicuro. Per tenere
il corpo fra una visita e l'altra va ancora bene (si salva e si riparte da lì una volta sola), ma
**non** per far provare a CTCS-HRRL un'azione e tornare indietro.

### I comportamenti

Corpo nuovo, dieci minuti di riscaldamento, poi trenta minuti **dello stesso** comportamento
(19 dicembre 2026, corpo5). La riga «riposare» è il confronto per tutte le altre.

| comportamento | T (K) | pH | glucosio | osm | FC (Hz) | PA (kPa) | satO2 | altro |
|---|---|---|---|---|---|---|---|---|
| riposare | 310,128 | 7,414 | 6,184 | 285,79 | 1,162 | 13,16 | 0,9702 | — |
| dormire | 310,108 | 7,417 | 6,195 | 285,97 | 1,157 | 13,19 | 0,9705 | sonno 0,500 → **0,4375** |
| mangiare carboidrati | 310,126 | 7,412 | **7,862** | 286,35 | 1,163 | 13,16 | 0,9704 | assorbimento 1,42e-5 → **4,24e-5** |
| mangiare proteine | 310,128 | 7,414 | 6,196 | 285,80 | 1,162 | 13,16 | 0,9702 | quasi nulla in 30 min |
| mangiare grassi | 310,128 | 7,415 | 6,192 | 285,79 | 1,162 | 13,16 | 0,9702 | quasi nulla in 30 min |
| bere | **311,008** | **7,514** | 6,024 | **281,40** | 1,178 | 12,75 | 0,9804 | lume GI 1,04e-3 → **1,61e-3** |
| camminare | 310,057 | **7,345** | 6,228 | 285,74 | **1,468** | **15,54** | **0,9445** | — |
| correre | 310,090 | **7,308** | 6,082 | 285,70 | **1,791** | 15,70 | **0,9094** | — |
| coprirsi | 310,136 | 7,417 | 6,182 | 285,79 | 1,162 | 13,16 | 0,9710 | pelle **2,37e-6** |
| scoprirsi | 310,119 | 7,411 | 6,186 | 285,79 | 1,163 | 13,16 | 0,9694 | pelle **2,21e-6** (riposo 2,29e-6) |

Proteine e grassi sono lenti davvero: in trenta minuti non si vedono. Coprirsi e scoprirsi si
vedono solo sul flusso cutaneo, perché a 24 °C il corpo non suda e non ha brividi.

**Bere è forte.** Mezz'ora ininterrotta ad acqua ×12 (1 l/h) porta l'osmolarità da 285,8 a 281,4,
il pH da 7,41 a 7,51 e la temperatura su di 0,9 K. La scala è tutta dell'acqua, non del sale:
×1 → osm 286,0 pH 7,415; ×3 → 285,0 / 7,436; ×6 → 283,7 / 7,477; ×12 → 281,6 / 7,517; mentre sale
×4 da solo lascia l'osmolarità a 285,97. Nell'anello vero l'azione dura 10 s per decisione (2,8 ml),
quindi per arrivarci l'agente deve scegliere «bere» di continuo: la pulsione glielo impedisce, ed è
giusto così. Resta che il verso del pH (alcalosi per diluizione) è una proprietà di Physiomodel, non
una scelta di Joi.

> **Corretto nella 6.9.5** (`corpo695/LEGGIMI.md`): il limite di 40 W qui sotto era un difetto del modello (watt trasformati in moli
> di zucchero con un fattore sbagliato), non una sua proprietà; con il rattoppo `rattoppi/physiomodel100_sforzo.diff` regge 300 W per 40 minuti.
> Anche la pompa muscolare era usata al contrario: per aiutare il ritorno del sangue `Exercise_MusclePump_Effect` va sopra 1, non sotto.
> Corretti inoltre l'anello del respiro sotto sforzo, il calore del lavoro muscolare e il consumo del lattato. A riposo non cambia niente.

**Limiti dell'esercizio (6.5.3).** Il modello regge fino a circa 40 W di `MotionWatts` e 400 W di
`TotalWatts`; oltre scoppia (a 60 W di MotionWatts: glucosio 139 mmol/l, osmolarità 348). I
canali di `azioni.js` sono tagliati lì. La sola frequenza di contrazione e la sola pompa
muscolare, a riposo, non si misurano.

### L'anello intero

Un'ora di fisiologia, decisione ogni 10 s, esplorazione 0,30: **90,4 s di processore**, cioè il
2,5 % di un core a tempo reale. Il corpo da solo costa lo 0,22 %: il resto è l'iterazione degli
eventi a ogni scrittura di parametro; con la decisione ogni 600 s le scritture sono sessanta volte
meno e il costo torna vicino a quello del corpo nudo.

Nel browser, a macchina libera, l'anello misura un **rapporto fra tempo fisiologico e tempo reale
di 0,999** su tre minuti di orologio (`prove/pagina.js`): il tempo reale chiesto c'è davvero. Con
la macchina occupata al 100 % da un altro lavoro scende a 0,85, e il worker non recupera: è un
limite da tenere presente, non un difetto dell'anello.

Errore di previsione del sé (in unità di scarto normalizzato, su 10 s): pressione 0,207,
temperatura 0,081, pH 0,065, glicemia 0,025, osmolarità 0,023, ossigeno 0,017, sonno 0,009,
liquidi 0,005, lattato 0,0007, vescica 0,000.

**Un errore trovato e corretto nell'allostasi.** Spostare il set point in base al *livello*
previsto fa sì che un corpo fermo ma fuori equilibrio si tiri dietro il proprio set point: la
pulsione era passata da 3,77 a 8,57 in venti minuti su un corpo quasi immobile. Ora si usa il
*cambiamento* previsto (`deriva − z`), e a corpo fermo lo spostamento è zero. Inoltre i
riferimenti si prendono **dopo** il riscaldamento: a t=0 Physiomodel non è a regime (la
saturazione arteriosa parte da 0,872 e arriva a 0,970 in dieci minuti) e un riferimento preso lì
lascia uno scarto che non si chiude mai.

### CTCS-HRRL contro il caso: un risultato negativo

La regola del progetto è «misure oneste, distinguere tarato da validato». Questa è una misura, ed
è negativa.

**Protocollo.** Si addestra l'agente sei ore di tempo fisiologico (2160 decisioni, esplorazione
0,30, apprendimento acceso). Poi si **congelano** le reti, i set point e i pesi, e si provano
quattro politiche su quattro corpi nuovi e identici, sei ore ciascuna, misurando la stessa
pulsione. Il corpo è deterministico e il caso ha lo stesso seme: fra i bracci cambia solo la
politica. `prove/prova_confronto.js`.

| politica | pulsione media | picco | che cosa sceglie |
|---|---|---|---|
| **sempre riposo** | **1,136** | 1,456 | — |
| caso (ε = 1) | 1,343 | 2,197 | tutto in parti uguali |
| CTCS-HRRL addestrato (ε = 0) | 2,184 | 2,898 | riposare 1012, coprirsi 663, bere 485 |
| CTCS-HRRL non addestrato (ε = 0) | 2,225 | 2,541 | grassi 1066, correre 1058 |

CTCS-HRRL addestrato **fa peggio del caso, e molto peggio del non fare niente**. L'addestramento
serve a poco (2,22 → 2,18).

**Perché, e non è colpa dell'agente.** Il corpo di Physiomodel a 22 °C con la sua dieta di riposo
*è già* al suo equilibrio, e i set point del sé si prendono proprio lì, dopo il riscaldamento.
Qualunque cosa Joi faccia non può che allontanarlo. Il problema è degenere: la politica ottima è
non fare nulla, e un agente che esplora perde per definizione. Durante lo stesso addestramento la
pulsione *cresce* (primo quarto 1,14, ultimo quarto 2,17), che è esattamente quello che ci si
aspetta da un corpo fermo disturbato a caso.

Si vede anche nelle scelte: l'agente addestrato riposa quasi metà delle volte — qualcosa ha
imparato — ma si copre 663 volte (temperatura finale +0,91 di scarto) e beve 485 volte
(osmolarità −1,36). Net_f, con 216 transizioni per azione, non ha ancora il segno giusto di tutto.

**Che cosa manca è il mondo.** L'omeostasi ha senso quando qualcosa spinge fuori: `js/azioni.js`
ha ora una classe `Ambiente` che fa girare la temperatura dell'aria sul giro del giorno (±6 K) e
tiene la dieta di fondo al 20 %, così mangiare, bere, coprirsi e scoprirsi servono davvero. Stesso
protocollo, dodici ore di addestramento e dodici di prova:

| politica | pulsione media | picco | glicemia finale (z) |
|---|---|---|---|
| **caso (ε = 1)** | **2,129** | 3,137 | −2,09 |
| CTCS-HRRL addestrato | 2,710 | 3,460 | −2,44 |
| sempre riposo | 2,747 | 3,808 | −2,88 |
| CTCS-HRRL non addestrato | 2,650 | **10,451** | −0,53 |

Il mondo in movimento **non è più degenere**: «sempre riposo» da primo diventa ultimo. Ma
**vince ancora il caso**. L'addestramento serve a una cosa sola, e si vede: il picco scende da
10,45 a 3,46, cioè l'agente addestrato evita i disastri. Nelle scelte si vede anche l'errore:
2192 volte su 4320 ha mangiato **proteine**, che il glucosio non lo alzano, mentre la glicemia
scendeva a −2,44.

**La diagnosi, misurata** (`prove/diagnosi_netf.js`: si addestra, poi per ogni comportamento un
corpo nuovo riscaldato allo stesso modo, si tiene il comportamento per una decisione e si confronta
la dz/dt vera con quella che Net_f prevede):

* la dz/dt vera è dell'ordine di 1e-4…1e-3 al secondo; Net_f ne prevede 1e-2…1e-1. **Due ordini di
  grandezza di troppo**, e con il segno giusto solo a volte;
* **a 10 secondi di decisione i comportamenti non si distinguono affatto.** Sulla glicemia, la
  dz/dt vera di «mangiare carboidrati» è 1,5e-4 al secondo: *identica* a quella di «riposare». E
  non è un caso — la rampa del pasto dura 30 s, a 10 s non è nemmeno finita. La pulsione vera dopo
  una decisione:

  | comportamento | pulsione vera dopo 10 s |
  |---|---|
  | dormire | 0,0156 |
  | coprirsi | 0,0157 |
  | riposare, mangiare carboidrati, proteine, grassi | 0,0160 |
  | scoprirsi | 0,0164 |
  | bere | 0,0167 |
  | camminare, correre | 0,4953 |

  Otto comportamenti su dieci stanno dentro il 7 per mille l'uno dall'altro. La scelta a un passo
  di CTCS-HRRL sta scegliendo nel rumore: in questa prova sceglie «mangiare proteine» quando la
  cosa migliore davvero era «dormire».

Un corpo umano ha costanti di tempo da minuti a ore: chiedergli ogni dieci secondi «che cosa
conviene fare adesso» è una domanda senza risposta misurabile. Anche una persona non decide se
mangiare dieci volte al minuto.

**Con la decisione ogni dieci minuti il segnale c'è.** Stessa diagnosi, `DEC` 600 s, 24 h di
addestramento:

| comportamento | pulsione vera dopo 600 s |
|---|---|
| **dormire** | **0,446** |
| coprirsi | 0,464 |
| mangiare grassi | 0,544 |
| riposare / mangiare proteine | 0,546 |
| scoprirsi | 0,627 |
| mangiare carboidrati | 0,673 |
| bere | 0,965 |
| camminare | 2,875 |
| correre | 4,338 |

Dieci volte fra il primo e l'ultimo invece di sette per mille, e **l'agente sceglie «dormire», che
è davvero la cosa migliore**. Il problema non era CTCS-HRRL: era l'intervallo di decisione.

### E allora: decisione ogni dieci minuti, tre giorni di vita

Stesso protocollo congelato, mondo in movimento, `DEC` 600 s, **72 ore di addestramento e 72 di
prova** (432 decisioni per braccio):

| politica | pulsione media | picco |
|---|---|---|
| sempre riposo | **4,629** | 6,567 |
| **CTCS-HRRL addestrato** | 5,247 | 7,273 |
| CTCS-HRRL non addestrato | 6,439 | 55,06 |
| caso (ε = 1) | 10,287 | **123,0** |

Qui **CTCS-HRRL batte il caso di due volte** (5,25 contro 10,29) e il picco di diciassette (7,3
contro 123); e l'addestramento conta davvero (5,25 contro 6,44, picco 7,3 contro 55). Il verso del
risultato si è rovesciato rispetto ai dieci secondi, e il motivo è quello della diagnosi: a dieci
secondi non c'era niente da misurare, a dieci minuti sì.

**Però perde ancora contro il non fare niente**, del 13 %. E qui va detta una cosa sul metro:
a 72 ore, con la dieta di fondo al 20 %, **tutti** i bracci finiscono male — stanchezza da sonno
saturata a 1, osmolarità a +5 di scarto (circa +26 mosm/l), liquidi a +3,7. Quello scenario è una
carestia di tre giorni, non una giornata, e su un corpo che sta già cedendo «non muoversi» è
difficile da battere qualunque cosa si faccia. Il confronto a 72 ore è in parte saturo; quello a 12
ore (sopra) è più informativo.

### Che cosa si sa, in breve

- **Il corpo è validato**: sette cifre contro la simulazione di riferimento, a tempo reale, nel
  browser. Questo è il risultato solido di questa fase.
- **Il sé prevede il proprio corpo bene**: errore 0,02–0,2 unità di scarto per decisione.
- **CTCS-HRRL funziona come algoritmo** — impara, evita i disastri, batte il caso di due volte —
  **ma solo con l'intervallo di decisione giusto**, e non batte ancora «stare fermi».
- **Il pezzo debole, misurato, è Net_f**: sbaglia la scala della dinamica di due ordini di
  grandezza. A `dt` 600 s quell'errore viene moltiplicato per 600 dentro `spinta(z + dt·f)`, cioè
  la previsione a un passo è peggio che inutile fuori dai dati di addestramento. È lì che va il
  lavoro prossimo, non sul resto.

## Una trappola negli strumenti

`strumenti/mappa_variabili.py` leggeva il `modelDescription.xml` con un'espressione regolare in
cui `[^/>]*` si fermava allo `/` di un'unità come `mol/s`: ogni variabile con quell'unità veniva
saltata **e tutte le successive prendevano il riferimento sbagliato** (`busConnector.rightHeart_T`
finiva a 743 invece di 745). Ora è un lettore a blocchi. Ogni mappa generata prima del
19 dicembre 2026 è da rifare.
