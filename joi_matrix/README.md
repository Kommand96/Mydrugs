# Joi MATRIX — il mondo cognitivo e il corpo di Joi (passo 2: aspetto in Blender e controllo muscolare CMC)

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
| `strumenti/forma_base.py`, `proporzioni_viso.py`, `ottimizza_viso.py` | forma del viso e del corpo dai bersagli MakeHuman, misura delle proporzioni, ottimizzazione verso i canoni |
| `strumenti/blender_occhio.py`, `blender_capelli.py` | occhio anatomico (cornea di Navarro, iride, pupilla) e caschetto con frangia per Blender |
| `strumenti/verifica_sss_cycles.py`, `verifica_iride_cycles.py` | taratura della pelle di Cycles sul Monte Carlo e verifica del colore dell'iride |
| `strumenti/esporta_pagina.py`, `esporta_fili.py`, `confronta_pagina.py` | dati per la versione nella pagina e confronto con Cycles |
| `biologia/` | dal genotipo al colore: pigmenti, ottica Monte Carlo di pelle e occhio, occhio e pelle funzionali |
| `pagina/aspetto.html` | pelle, occhi e capelli di Joi nel browser (WebGL2) |
| `joi65/` | **Joi 6.5**: la 6.4 con dentro corpo, aspetto, biologia e modello fisico, in un solo file (vedi sotto) |
| `hrr/` | memoria associativa di Joi 6.5: tracce olografiche (HRR) con il filtro di Kalman completo in C/WebAssembly, lettura bayesiana, misure (vedi [`hrr/README.md`](hrr/README.md)) |
| `strumenti/foto_corpo.py` | foto del corpo con il rendering software di MuJoCo |
| `strumenti/video_cmc.py` | video del corpo mosso dal CMC con i soli muscoli |
| `matrix/cmc.py` | **Computed Muscle Control** (come in OpenSim) per MuJoCo |
| `matrix/movimenti.py` | movimenti di riferimento con cinematica inversa (piedi fermi, baricentro sull'appoggio) |
| `matrix/dati_cmc.py`, `matrix/addestra.py` | dati del maestro CMC, rete motoria, DAgger, test cieco |
| `risultati/` | rapporto dell'addestramento con tutte le misure e la rete ottenuta (**non ancora capace di stare in piedi da sola**, vedi sotto) |
| `immagini/` | render Blender, viste MuJoCo e video `joi_cmc_movimenti.mp4` |

## Il corpo

| | |
|---|---|
| Statura | 1,69 m (1,692) |
| Massa | 59,1 kg (IMC 20,6) |
| Segmenti / articolazioni / muscoli | 103 / 123 / 416 |
| Pelle | 14.677 vertici + capelli (calotta e 1600 nastri, 89.760 vertici) come seconda pelle legata alla testa |

**Anatomia interna** (invariata rispetto alla versione precedente, approvata):
- scheletro e muscoli MyoSuite `myofullbody` (Apache-2.0), riscalati da uomo (84 kg, 1,75 m) a donna: geometria × 0,943, massa ≈ × s³, inerzie × s⁵;
- forza × s² con fattore femminile (Miller et al. 1993): 0,59 parte superiore, 0,74 inferiore;
- geni C5 (MYOD1, ACTN3, MYH7, DMD) come ipotesi di lavoro dichiarate.

**Due correzioni numeriche, non anatomiche** (fatte per il controllo motorio):
1. *Posa in piedi in equilibrio*: il baricentro ora cade a metà del piede (prima era dietro i talloni). Il corpo si inclina di 5,3° sulle caviglie, compensati da 6° di dorsiflessione.
2. *Calibrazione dei tendini* (come lo scaling dei tendini in OpenSim): nel modello MyoSuite composto 44 muscoli sono già tesi in piedi. L'obliquo esterno arriva al 226% della forza massima solo di tensione passiva, il retto dell'addome tira il busto in avanti con 46 N·m e gli erettori devono lavorare al 70% per stare dritti. Si allunga il tendine finché la fibra è a lunghezza ottimale in piedi; ossa, percorsi, inserzioni, forze massime e fibre non cambiano. Risultato: in piedi l'attivazione media scende dal 13% al 2,7%, un valore realistico.

**Aspetto esterno**: forma del viso misurata, pelle, occhi e capelli dal genotipo, in Blender e nella
pagina; vedi [Biologia e aspetto](#biologia-e-aspetto-pelle-occhi-e-capelli-dal-genotipo-biologia-strumenti).
Per MuJoCo tutto viene cotto in una texture 4096² della pelle e in una mesh dei capelli (calotta e un
nastro per ciascuna delle 1600 guide).

## Il controllo motorio: Computed Muscle Control

`matrix/cmc.py` riproduce il CMC di OpenSim (Thelen, Anderson & Delp 2003; Thelen & Anderson 2006). Ogni 10 ms:
1. calcola le accelerazioni desiderate: q̈* = q̈_rif + kv (q̇_rif − q̇) + kp (q_rif − q), con kp = 100 e kv = 20;
2. linearizza in modo esatto la dinamica diretta, con i vincoli attivi di MuJoCo: S = M⁻¹ − M⁻¹Jᵀ(JM⁻¹Jᵀ+R)⁻¹JM⁻¹. La verifica sulle derivate numeriche dà errore relativo 0,000 su tre ordini di grandezza;
3. risolve l'ottimizzazione statica con OSQP: minimo sforzo muscolare Σa² (peso 5), errori di accelerazione pesati con l'inerzia, attuatori residui sulla base libera e di riserva sulle articolazioni (come OpenSim); contatti e finecorsa devono restare in compressione, con un vincolo morbido;
4. impone i **limiti di attivazione raggiungibile** nell'intervallo, dati dalla dinamica di attivazione (come OpenSim), e inverte la dinamica per ottenere le eccitazioni.

I punti 3 e 4 sono stati decisivi. Senza i limiti di attivazione, l'ottimo chiedeva a qualche muscolo di passare da 0 a 1 in 5 ms e il corpo divergeva. Con un vincolo di contatto rigido, il problema a volte non aveva soluzione e il risolutore restituiva valori senza senso.

### Solo muscoli

OpenSim tollera residui fino al 5% del peso corporeo. Il maestro di Joi invece lavora **con i soli muscoli**: residui e riserve sono limitati a 0,01 N e 0,01 N·m, cioè di fatto spenti. Per arrivarci sono servite tre correzioni, tutte misurate:

1. **Peso dello sforzo muscolare da 0,02 a 5.** Con un peso piccolo, l'ottimizzatore correggeva errori di accelerazione minimi con la co-contrazione massima di antagonisti: decine di muscoli al 100%, dorsali e addominali insieme, deltoide e grande rotondo, tibiale anteriore. Con forze così grandi la linearizzazione smette di essere precisa e il corpo cadeva in 2–5 s. Con peso 5, stando in piedi l'attivazione media è il 3% e l'errore 0,24° per 6 s.
2. **Riserve da 0,5 N·m a 0,01 N·m.** Con 0,5 N·m il maestro si appoggiava alle riserve di dita e polsi, dove i muscoli danno solo 0,4–3 N·m. La prova: un allievo «perfetto», che copia esattamente le sue attivazioni senza riserve, cadeva nello squat.
3. **Movimenti del tronco più lenti.** Senza residui, il CMC non insegue il dondolo laterale a 2,5 s, l'inchino profondo a 2,1 s e la torsione a 2,1 s: cade in 2–4 s. Ora sono: dondolo 3 cm in 5 s, inchino 0,4 rad in 5 s, torsione 0,35 rad in 4 s. Il dondolo lento (5–10 s) è seguito con 0,3°.

**Qualità del maestro CMC a soli muscoli** (40 episodi di 4 s, nessun residuo):

| Movimento | Errore RMS | Cadute |
|---|---|---|
| in piedi con spinta sul torace (40–90 N) | 0,7–2,1° | 0 su 8 |
| squat (fino a 0,8 rad) | 0,4–2,0° | 0 su 4 |
| inchino | 0,4–3,3° | 0 su 4 |
| braccia avanti, braccia laterali, curl | 0,5–1,6° | 0 su 12 |
| saluto | 1,8–2,0° | 0 su 4 |
| dondolo laterale | 0,3–0,7° | 0 su 4 |
| torsione del busto | 0,4–4,4° | 0 su 4 |

Sul test cieco (17 episodi mai visti) il maestro cade **2 volte**:
- nello squat composto con le braccia avanti;
- in una spinta da 89 N a 58°.

Le altre 15 prove sono riuscite: parametri nuovi 0,4–2,0°, inchino più curl, dondolo più saluto, cinque spinte fino a 110 N.

Il CMC è lento: un secondo di movimento richiede circa 8 s di calcolo su un core.

## La rete motoria (allievo): stato onesto

Obiettivo: una rete che riceve la propriocezione (posizioni, velocità, attivazioni dei 416 muscoli) e l'intenzione (il prossimo punto del movimento), e risponde con le attivazioni dei 416 muscoli. Deve sostituire il CMC, che è troppo lento per il tempo reale; la rete calcola in 0,44 ms.

Addestramento (`matrix/addestra.py`, 58 min su 4 core):
- 80 dimostrazioni del maestro, metà con rumore DART (σ = 0,005);
- clonazione del comportamento;
- 4 giri di DAgger (β = 0,5 → 0,25 → 0 → 0), per un totale di 68.531 campioni;
- rete 927 → 1024 → 1024 → 512 → 416.

| | R² attivazioni (convalida) | Errore medio di attivazione | Cadute in anello chiuso |
|---|---|---|---|
| clonazione | 0,87 | 0,0095 | — |
| DAgger 1 (metà maestro) | 0,90 | 0,0092 | 29 su 40 |
| DAgger 2–4 | 0,92 | 0,0093 | 39–40 su 40 |
| **test cieco, rete da sola** | — | — | **17 su 17** (dopo 1,5–2,2 s) |

**La rete da sola non sta ancora in piedi.** Imita bene il maestro sui dati (R² 0,92), ma in anello chiuso gli errori si sommano e il corpo cade in circa 2 s. La misura che lo spiega: il maestro regge un rumore indipendente di σ = 0,005 sulle attivazioni, mentre l'errore della rete è circa 0,009–0,015 ed è sistematico, non casuale. In piedi le attivazioni medie sono del 3%, quindi un errore dell'1% vale circa il 30%.

Due tentativi non sono bastati:
- un'uscita lineare normalizzata per muscolo, con errore pesato per la forza massima: la sigmoide schiacciava i valori piccoli;
- più giri di DAgger.

Il corpo quindi, per ora, si muove con il CMC, che funziona con i soli muscoli ma non in tempo reale. Il video `immagini/joi_cmc_movimenti.mp4` mostra squat, braccia avanti, inchino, saluto e torsione.

### Secondo tentativo: misura sulle accelerazioni, riflessi spinali, dati di correzione

**1. Errore misurato sulle accelerazioni articolari**, cioè quello che il corpo sente:
- sulle traiettorie del maestro, l'errore della rete è grande quanto il rumore casuale che il maestro tollera (σ = 0,005);
- il difetto vero era la **correzione**. Spingendo lo stato di 1° e 10°/s, la rete rispondeva con l'intensità giusta ma in una direzione scorrelata da quella del maestro (coseno ≈ 0).

**3. Riflessi spinali da stiramento** (`matrix/riflessi.py`, ritardo di 20 ms):
- stabilizzano le articolazioni, ma non l'equilibrio del corpo intero, come nell'uomo, dove serve anche il sistema vestibolare;
- con guadagni alti e ritardo fisiologico il corpo diventa instabile;
- tenuti a guadagno moderato (3 e 0,1), non disturbano il maestro: 0,34° in piedi.

**4. Più dati, e di correzione.** I dati diventano 229.000 campioni:
- 84 episodi;
- per ogni passo, 2 stati spinti fuori traiettoria con la risposta del maestro;
- esecuzioni con rumore correlato nel tempo;
- tre giri di DAgger.

Risultato: **la direzione della correzione ora è giusta** (coseno 0,88 su dati mai visti, ampiezza 97%), ma la rete da sola **cade ancora sempre** (84 su 84).

La causa residua, misurata, sta nelle articolazioni leggere:
- un errore costante di circa 0,1 N·m sul polso (1–2% della forza dei suoi muscoli) lo fa derivare di decine di gradi in mezzo secondo;
- poi la deriva passa a gomito e spalla, e il corpo cade;
- bloccare dita e polso sposta la deriva più su;
- pesare le accelerazioni in modo uniforme, o dare riflessi forti al braccio distale, non basta.

Il quarto giro di DAgger si è interrotto per mancanza di memoria; i tre precedenti non mostravano miglioramenti.

**Conclusione.** L'imitazione supervisionata del CMC, su un corpo con 416 muscoli e articolazioni da 0,002 kg·m², chiede una precisione che la rete non raggiunge. Il maestro invece ci arriva, perché corregge 100 volte al secondo con il modello esatto. Il 90% del suo tempo va nell'ottimizzatore OSQP: circa 43 ms per passo di controllo.

Prossime leve, in ordine di promessa:
1. **CMC veloce**: un risolutore dedicato per il problema a vincoli semplici, con partenza a caldo dalla soluzione precedente o dalla rete. Porterebbe il maestro vicino al tempo reale: il corpo si muoverebbe con lui, solo muscoli, senza imitazione;
2. rifinitura con apprendimento per rinforzo partendo dalla rete clonata, come nelle sfide MyoSuite (molte ore di calcolo, esito incerto);
3. uscita in sinergie muscolari.

### Terzo tentativo: lo stesso metodo con più dati e più calcolo

Scopo: capire se al metodo del secondo tentativo mancavano soltanto dati. Lo script è `matrix/addestra_grande.py`: circa 6 ore e mezza in locale su 4 core, con dati salvati a frammenti su disco e ripresa automatica dopo le interruzioni.

Dati:
- i 229.000 campioni del secondo tentativo;
- 44 nuove dimostrazioni del maestro: 8 movimenti con ampiezze e velocità nuove e 12 spinte (0 cadute, errore 0,84°);
- 6 giri di DAgger su 128 episodi ciascuno (β = 0,5 → 0,3 → 0,15 → 0 → 0 → 0), con 2 stati di correzione per passo;
- in totale **1.050.190 campioni**, 4,6 volte quelli del secondo tentativo.

Nei giri con β > 0 il maestro guida a caso una parte dei passi; dal giro 4 controlla solo la rete. Gli episodi durano 4 s.

| | Quota del maestro | Episodi completati | Mediana della caduta | Coseno della correzione | R² |
|---|---|---|---|---|---|
| clonazione | — | — | — | 0,872 | 0,870 |
| DAgger 1 | 0,5 | 59/128 | — | 0,881 | 0,881 |
| DAgger 2 | 0,3 | 43/128 | — | 0,884 | 0,889 |
| DAgger 3 | 0,15 | 28/128 | — | 0,890 | 0,895 |
| DAgger 4 | **0** | 15/128 | 2,66 s | 0,893 | 0,900 |
| DAgger 5 | **0** | 26/128 | 2,85 s | 0,895 | 0,904 |
| DAgger 6 | **0** | 25/128 | 3,03 s | 0,898 | 0,907 |
| **modello finale** (50 epoche da capo) | — | — | — | **0,901** | **0,913** |

**Test cieco**: 17 episodi mai visti, la rete da sola, con soli muscoli e riflessi.

| | Completati | Durata media | Quali |
|---|---|---|---|
| maestro CMC | 15/17 | — | — |
| rete del primo tentativo | 0/17 | cade dopo 1,5–2,2 s | — |
| **modello finale** (`risultati/rete_motoria_joi.npz`) | **2/17** | 3,13 s | inchino, curl |
| rete dell'ultimo giro di DAgger | 3/17 | 3,17 s | curl, dondolo, una spinta |

**Conclusione onesta.** Con 4,6 volte i dati:
- la rete regge circa un secondo in più: cade a circa 3 s invece che a circa 2 s, come nel primo tentativo e negli episodi di DAgger del secondo;
- per la prima volta completa qualche episodio;
- da sola **cade ancora nella grande maggioranza dei casi**;
- movimenti composti e spinte la fanno cadere quasi sempre.

Le misure per passo migliorano in modo regolare (coseno da 0,872 a 0,901), ma tra il giro 5 e il giro 6 gli episodi completati non crescono più. Più dati dello stesso tipo danno quindi guadagni sempre più piccoli: la strada per zero cadute resta una delle leve elencate sopra, non la quantità di dati.

## Il maestro dentro Joi: sistema motorio integrato

Idea: invece di imitare il maestro, Joi lo usa come parte di sé. Il sistema (`matrix/motore_joi.py`) ha tre livelli, come il sistema nervoso:

| Livello | Chi | Frequenza |
|---|---|---|
| midollo spinale | riflessi da stiramento | 500 Hz, ritardo di 20 ms |
| abitudine | la rete motoria del terzo tentativo | quando il maestro non interviene |
| correzione | il maestro CMC veloce | 100 Hz, oppure 50 o 33 Hz |

### Il maestro veloce (`matrix/cmc_veloce.py`)

Risolve lo stesso problema del CMC in modo esatto, ma passando per il **duale**:
- il duale ha 77 + n_contatti variabili invece di 493;
- per ogni valore del duale le attivazioni si calcolano in forma chiusa;
- il metodo è Newton proiettato, con ricerca del passo esatta (la funzione è quadratica a tratti) e partenza a caldo dal passo precedente;
- si ferma quando lo scarto di dualità garantisce la precisione.

Sui 618 problemi veri registrati dal maestro:
- **5,9 ms invece di 44 ms** (OSQP);
- stessa soluzione, con scarto relativo ≤ 1e-5.

Anche guadagno e bias dei muscoli sono calcolati in forma vettoriale: identici a MuJoCo, 0,2 ms invece di 2,5.

### Test cieco (17 episodi mai visti, soli muscoli e riflessi)

I tempi sono misurati su un core, in Python, a macchina ferma.

| Configurazione | Cadute | Errore mediano | Parametri nuovi | Composti | Spinte | Rispetto al tempo reale |
|---|---|---|---|---|---|---|
| maestro originale (OSQP), 100 Hz | 2/17 | — | 0/8 | 1/3 | 1/6 | 0,15× |
| **maestro veloce, 100 Hz** | **1/17** | **1,1°** | 0/8 | 0/3 | 1/6 | **0,61×** |
| maestro veloce, 6 iterazioni al massimo | 17/17 | 24° | 8/8 | 3/3 | 6/6 | — |
| maestro 50 Hz + rete nei passi in mezzo | 7/17 | 7,0° | 1/8 | 2/3 | 4/6 | 0,73× |
| maestro 50 Hz + comando ripetuto | 17/17 | 15° | 8/8 | 3/3 | 6/6 | — |
| maestro 33 Hz + rete | 10/17 | 8,4° | 2/8 | 3/3 | 5/6 | — |
| maestro in parallelo, modello interno esatto | 3/17 | 1,1° | 0/8 | 1/3 | 2/6 | 0,53× |
| maestro in parallelo, modello interno da 5 ms | 3/17 | 1,3° | 0/8 | 1/3 | 2/6 | 0,55× |

Cosa dicono le misure:
1. **Il maestro integrato tiene in piedi Joi.** Cade una volta su 17, in una spinta da 89 N. Va un po' meglio del maestro originale, perché la soluzione esatta è più precisa di OSQP. Il calcolo è 4 volte più veloce, ma resta sotto il tempo reale: 16,5 ms per 10 ms (maestro 10,8, fisica 4,9, riflessi 0,7).
2. **Gli serve la soluzione esatta.** Con 4 o 6 iterazioni al massimo il corpo cade sempre.
3. **La rete serve come "abitudine".** Con il maestro a 50 Hz, ripetere il suo comando fa cadere sempre (17/17); con la rete nei passi in mezzo le cadute scendono a 7/17. La rete però non basta a sostituirlo per metà del tempo.
4. **Lavorare in parallelo non conviene, in Python.** Il maestro, su uno stato vecchio di 10 ms, ha bisogno di un modello interno che predica il corpo (senza, cade in 2,6 s). Il modello interno costa però quanto la fisica e sta sul percorso critico.

Per arrivare al tempo reale il passo del maestro deve scendere da circa 10,8 a circa 4,4 ms. Le strade sono:
- il risolutore duale compilato (C o WebAssembly, senza il sovraccarico di Python);
- la linearizzazione riusata per due passi.

Sono stime da misurare, non risultati.

## Il sistema motorio in C nativo e in WebAssembly (`motore_c/`)

Riflessi, maestro veloce e ciclo motorio sono tradotti in C (`motore_c/joi_motore.c`): stesse formule e stesso ordine delle operazioni del Python, usando l'API C di MuJoCo 3.17.0. Lo stesso codice si compila:
- in nativo con `make`;
- in WebAssembly con `compila_wasm.sh` (Emscripten 7.0.5, MuJoCo compilato come libreria statica, SIMD a 128 bit). Il modulo è `motore_c/wasm/prova_wasm.wasm`, 1,3 MB.

Il Python esporta il corpo compilato (`joi_cmc.mjb`, 128 MB, fuori dal repository), i parametri del maestro e i 17 episodi del test cieco con `strumenti/esporta_motore_c.py`.

Accorgimenti di velocità (il risultato non cambia):
- B costruita dai bracci di leva sparsi dei muscoli;
- di M⁻¹ solo le 77 righe inseguite;
- righe di J sparse;
- sensibilità ottenuta con la fattorizzazione L⁻¹X;
- nel risolutore duale la matrice di Newton è tenuta solo per le 77 accelerazioni e aggiornata per rango 1 sulle attivazioni che cambiano; le righe dei contatti si calcolano solo quando entrano in gioco; Cholesky riusa la parte già fattorizzata;
- cicli vettorializzati (SIMD).

**Test cieco** (17 episodi, un core, 4 s ciascuno):

| | Cadute | Errori | Maestro | Fisica | Riflessi | Totale per 10 ms | Rispetto al tempo reale |
|---|---|---|---|---|---|---|---|
| Python (maestro veloce) | 1/17 | — | 10,8 ms | 4,9 ms | 0,7 ms | 16,5 ms | 0,61× |
| **C nativo** | **1/17** | uguali al Python (±0,1°) | **3,8 ms** | 4,2 ms | 0,4 ms | **8,5 ms** | **1,19×** (min 0,98×) |
| C nativo, corpo con la nuova forma (dicembre) | 2/17 | episodio 8 ora cade (prima: errore 5,2°, in piedi) | 4,4 ms | 5,0 ms | 0,6 ms | 9,9 ms | 1,01× (min 0,95×), con altri calcoli in parallelo |
| **WebAssembly** (node 22) | **1/17** | uguali | 6,8 ms | 5,9 ms | 0,6 ms | 13,3 ms | **0,76×** (0,61–0,84×) |

Dettaglio per episodio in `risultati_c/`.

- In C nativo il corpo di Joi si muove più veloce del tempo reale, con il maestro esatto a 100 Hz.
- In WebAssembly la fisica di MuJoCo rallenta poco (1,4×), il maestro di più (1,8×). Mancano circa 3,3 ms per passo.
- La fisica è quasi tutta anatomia (cinematica e avvolgimento di 424 tendini su 1870 superfici, 0,9 ms per passo da 2 ms) e non si riduce senza cambiare il corpo.

Per il tempo reale nel browser restano due strade, entrambe da misurare:
1. il maestro in un thread WebAssembly (SharedArrayBuffer) parallelo alla fisica, con il modello interno: in Python, 3/17 cadute invece di 1/17;
2. un maestro più leggero, per esempio la linearizzazione riusata per due passi.

## Biologia e aspetto: pelle, occhi e capelli dal genotipo (`biologia/`, `strumenti/`)

Pelle e occhi di Joi seguono la stessa strada del DNA: si parte dalle molecole e si arriva al colore
che il renderer usa. Ogni numero passa dal registro delle fonti (`biologia/registro.py`,
`biologia/risultati/fonti.csv`). Ogni parametro porta un tipo:
- *misurato*: valore riportato da misure pubblicate;
- *stimato*: dedotto da misure vicine;
- *ipotesi*: scelta di modello non ancora misurabile;
- *calibrato*: scelto dal codice per far coincidere un'uscita con un bersaglio dichiarato.

Le prove di validazione usano bersagli diversi da quelli di calibrazione.

### Dalle molecole al colore

| Passo | Modulo | Cosa fa |
|---|---|---|
| Genotipo → pigmenti | `pigmenti.py` | Fa da SNP a melanina di pelle, iride e capelli (HERC2 A/A: occhi marrone scuro). Usa gli spettri di eumelanina, feomelanina ed emoglobina (Prahl) |
| Trasporto della luce | `luce_mc.py` | Monte Carlo in tessuti a strati (come MCML) |
| Pelle | `ottica_pelle.py` | Sei strati, dallo strato corneo all'ipoderma. Calcola spettro, CIELAB, ITA, albedo e profilo di diffusione per canale |
| Iride e sclera | `ottica_occhio_esterno.py` | Stroma che diffonde sopra l'epitelio pigmentato, che assorbe tutto. Il colore nasce dalla diffusione: non c'è pigmento blu |
| Calibrazione e validazione | `calibra_ottica.py` | Scrive `ottica.json` per il renderer e `validazione_ottica.json` |
| Occhio funzionale | `occhio/` | Ottica di Navarro, fotorecettori e fototrasduzione, retina, pupilla |
| Pelle funzionale | `pelle/` | Meccanica a elementi finiti, calore e sudore, barriera, recettori, ricambio, molecole |

Prove superate:

| Prove | Superate | Non superate |
|---|---|---|
| Ottica | 14 su 14 | — |
| Occhio | 19 su 21 | aberrazione cromatica longitudinale (1,35 D contro 2,1 D); riproducibilità della risposta al fotone singolo |
| Pelle | 18 su 19 | tempi del dolore da calore a 50 °C |

Colori che ne risultano:

| Regione | Lab | Albedo sRGB lineare |
|---|---|---|
| Viso | (64,1; 10,0; 14,3), ITA 44,6° | (0,469; 0,298; 0,225) |
| Labbra | (50,7; 23,0; 12,2) | — |
| Iride | (28,1; 3,4; 11,4) | (0,075; 0,051; 0,030) |
| Sclera | (87,6; −2,2; 5,6) | — |

### Forma del viso (`strumenti/forma_base.py`, `proporzioni_viso.py`, `ottimizza_viso.py`)

**Forma di partenza.** Le macro e i bersagli di MakeHuman/MPFB2 (CC0) danno la forma di partenza: viso
simmetrico, occhi grandi, zigomi alti, naso piccolo un po' all'insù, labbra piene, mento armonioso,
seno e glutei medio-grandi. La simmetria è esatta: si specchia la mesh con `hm08.mirror` e
l'asimmetria passa da 0,001 a 0 mm.

**Come si misura.** I punti del viso (pupille, canti, ali del naso, labbra, profilo) si trovano su una
mappa di profondità frontale con passo di 0,25 mm.

**Ottimizzazione.** L'ottimizzatore (Powell) muove 12 bersagli verso i canoni. Il vincolo è una
distanza interpupillare di almeno 58 mm. L'obiettivo scende da 0,729 a 0,169. Canoni raggiunti:

| Rapporto | Misura | Canone |
|---|---|---|
| Larghezza bocca / naso | 1,597 | 1,618 |
| Subnasale-menton / subnasale-stomion | 3,01 | 3 |
| Terzi del viso | 62,5 / 62,5 / 61,0 mm | uguali |
| Labbro inferiore / superiore | 1,53 | 1,618 |

Canoni non raggiunti, dichiarati:

| Rapporto | Misura | Canone | Motivo |
|---|---|---|---|
| Lunghezza / larghezza del viso | 1,30 | 1,618 | Un viso a 1,618 sarebbe molto allungato |
| Occhio / distanza intercantale | 0,74 | 1 | Il bulbo di MakeHuman non permette di più senza deformare le palpebre |
| Zigomi / mandibola | 1,43 | 1,25 | — |

I canoni sono ipotesi estetiche, non criteri validati.

### Pelle in Cycles: diffusione tarata sul Monte Carlo (`biologia/profilo_sss.py`, `strumenti/verifica_sss_cycles.py`)

1. **Profilo di riferimento.** Il Monte Carlo dà il profilo radiale di riflettanza per canale. Da qui
   si ricava la funzione di riga (LSF) e la sua distanza media dal bordo, E|x|. Per il viso
   E|x| = (0,58; 0,26; 0,15) mm.
2. **Prova del bordo d'ombra in Cycles.** Una lastra di pelle con il random walk (`RANDOM_WALK_SKIN`)
   viene illuminata dal sole a metà. Si cercano colore di base e raggio che rendono lo stesso albedo
   e la stessa E|x|. Bastano tre iterazioni.
3. **Risultato per il viso.** Base (0,478; 0,321; 0,250), raggio (2,42; 0,85; 0,46) mm. Albedo entro
   lo 0,05%, E|x| entro lo 0,16%.
4. **Risultato per le labbra.** E|x| entro il 2,7%.

È una **calibrazione** con verifica di convergenza, non una validazione indipendente.

**Mesh saldata.** La mesh della pelle ha i vertici sdoppiati lungo le cuciture UV. Prima del render
si saldano (14.677 → 13.524 vertici): le fessure facevano uscire la diffusione e lasciavano righe
chiare sul viso.

**Suddivisione al render.** Anche saldata, la mesh di MakeHuman ha poche facce piatte con normali
smussate: il random walk vede le facce e lascia righe chiare lungo gli spigoli. Al render la pelle si
suddivide (Catmull-Clark, 2 livelli); la texture per MuJoCo è cotta prima, sulla mesh originale. La
superficie suddivisa si ritira fino a circa 1,5 mm sul bordo delle palpebre, quindi le radici di
capelli, sopracciglia e ciglia si riappoggiano sul punto più vicino (spostamento mediano tra 0,2 e
0,5 mm).

**Rugosità.** Alfa GGX vicina alla pendenza di Beckmann misurata sui visi (Weyrich et al. 2006):
viso 0,55, labbra 0,45. Sopra c'è un sottile film di sebo, debole (peso 0,12).

### Occhio anatomico (`strumenti/blender_occhio.py`)

- **Cornea.** Modello di Navarro: R 7,72 mm, Q −0,26. Un solo volume con l'umor acqueo di indice
  1,3374. Il potere è 43,7 D contro 42,8 D (2%) della cornea completa.
- **Iride.** Diametro visibile 11,7 mm, in rilievo. Il colore è normalizzato esattamente all'albedo
  Monte Carlo. La struttura (collaretto, cripte, solchi, trabecole) è procedurale, cioè un'ipotesi
  di forma.
- **Pupilla.** Viene dalla luminanza della scena con la formula di Watson e Yellott (2012):
  60 cd/m² danno una pupilla d'entrata di 3,09 mm.
- **Verifica in Cycles sotto cielo bianco** (`verifica_iride_cycles.py`):

  | | Lab |
  |---|---|
  | Iride senza cornea | (27,4; 2,9; 9,9) |
  | Monte Carlo | (28,1; 3,3; 11,4) |
  | Iride con cornea | (29,3; 2,0; 6,2) |

  Con la cornea il colore si sposta verso il bianco: è il riflesso del cielo sul film lacrimale.

Limiti dichiarati:
- **Sclera.** Prende il raggio del guscio di MakeHuman (15,6 mm, non anatomico) perché le palpebre vi
  appoggiano.
- **Illuminazione dell'iride.** È calcolata senza la rifrazione della cornea: i raggi d'ombra la
  attraversano.

### Capelli, sopracciglia, ciglia (`strumenti/blender_capelli.py`)

**Taglio e piega.** Caschetto ondulato con frangia, tagliato netto:
- 1600 guide pettinate dal vortice e 81.434 fili figli;
- onde a S con lunghezza d'onda 68 mm e ampiezza 7,5 mm;
- frangia a 3 mm sopra il picco delle sopracciglia, con lati a tendina;
- guardia del viso: davanti alla fronte nessun filo scende sotto la linea della frangia.

**Colore.** Principled Hair con melanina 0,62 e rossore 0,28. La melanina dei capelli è un'ipotesi.

**Sopracciglia e ciglia.**
- Sopracciglia arcuate.
- Ciglia radicate sul bordo libero delle palpebre (trovato sulla mappa di profondità), a ciuffetti
  che convergono in punta, con curvatura e ventaglio individuali. Sono circa 140 sopra e 70 sotto
  per occhio.

### Versione nella pagina (`pagina/aspetto.html`, WebGL2)

La stessa testa, le stesse luci e la stessa camera del ritratto Cycles, calcolate nel browser. Si
apre con un server locale:

```bash
cd pagina && python3 -m http.server
```

Poi si visita `localhost:8000/aspetto.html`.

**Pelle.**
- **Colore.** Texture cotta da Cycles, moltiplicata per il rapporto albedo MC / base Cycles (viso e
  labbra).
- **Luce.** Luci ad area con l'integrale esatto del coseno sul rettangolo (formula di Lambert), ombre
  morbide PCSS, speculare GGX a due strati.
- **Diffusione sotto la pelle.** Separabile in spazio schermo con la LSF Monte Carlo per canale.
  Il prodotto L(x)·L(y) conserva le marginali, quindi riproduce esattamente la risposta al bordo
  lungo gli assi dello schermo. Non è il profilo radiale esatto.

**Occhio.** Il frammento del bulbo MakeHuman lancia il raggio nell'occhio anatomico:
1. intersezione con la cornea conica o con la sclera;
2. riflesso a specchio delle luci sul film lacrimale (Fresnel);
3. rifrazione nell'umor acqueo;
4. marcia del raggio fino all'iride in rilievo o al fondo della pupilla.

**Fili.** Gli 81.434 capelli, le sopracciglia e le ciglia di Blender, come segmenti di un pixel con
copertura pari a diametro / impronta del pixel. Il modello è Kajiya-Kay a due lobi: le sue costanti
sono **adattate** alla radianza di un campione spesso di capelli di Cycles sotto 9 direzioni del sole
(`strumenti/esporta_fili.py`). L'errore relativo medio dell'adattamento è 24% (massimo 78%): il modello è
più semplice di quello di Cycles.

**Mancano:** la luce indiretta (le ombre sono più scure), la diffusione multipla nella massa dei
capelli oltre quella assorbita dai coefficienti, la diffusione sotto la sclera.

**Confronto con Cycles** (`strumenti/confronta_pagina.py`, stessa camera, 1000×1250):

| Misura | Valore |
|---|---|
| ΔE2000 sulla pelle visibile (538 mila pixel) | media 4,3, mediana 3,4, 95° percentile 9,5 |
| Lab medio della pelle | Cycles (60,6; 8,8; 13,2), pagina (56,2; 9,2; 13,2) |
| SSIM della luminanza | 0,95 sulla pelle, 0,78 sull'immagine intera |

La tinta della pelle coincide; la pagina è più scura di 4 punti di L*. Le due cause si separano
rendendo in Cycles la sola luce diretta:

| Causa | Peso | Come si è misurato |
|---|---|---|
| Luce indiretta che manca | 7% | Cycles con la sola luce diretta contro Cycles completo |
| Resto | la pagina è dal 6 al 10% sotto la sola luce diretta di Cycles, in modo uniforme dalle ombre alle luci | — |

La formula delle luci ad area coincide con Cycles entro lo 0,14% (piano lambertiano bianco davanti
alla luce chiave). Lo scarto che resta viene quindi dal modello lambertiano della pagina. La causa
probabile, non dimostrata, è che la pelle vera (e il random walk) riflette relativamente di più quando
la luce arriva obliqua.

Una prima versione delle ombre morbide era più scura del 34% nelle ombre: il filtro largo faceva ombra
al viso stesso. È stata corretta con il bias del piano del ricevitore.

Le differenze visibili:
- i capelli della pagina sono più scuri e senza il bagliore caldo del controluce, che in Cycles nasce
  dalla diffusione multipla e dalla trasmissione nella massa;
- sotto la mandibola c'è una linea d'ombra netta, perché la pagina non suddivide la mesh.

Nel renderer software del browser (SwiftShader, senza GPU) una resa 1000×1250 con supersampling 2×
richiede circa 7 minuti. Su una GPU vera non è stato misurato.

![Cycles a sinistra, pagina WebGL2 a destra](immagini/confronto_cycles_pagina.jpg)

### Immagini

- `immagini/joi_blender_ritratto.jpg`
- `immagini/joi_blender_occhio.jpg`
- `immagini/joi_blender_profilo.jpg`
- `immagini/joi_blender_figura.jpg`
- `immagini/joi_blender_retro.jpg`

Sono i render Cycles a 128 campioni con denoiser. La pagina è in `immagini/joi_pagina_ritratto.jpg`;
il corpo in MuJoCo è in `immagini/joi_corpo_viste.png`.


## Joi 6.5: tutto dentro la pagina di Joi (`joi65/`)

La 6.5 è la Joi 6.4 completa con dentro il corpo, in un solo file HTML. I dettagli sono in [`joi65/README_6_5.md`](joi65/README_6_5.md). Il pulsante «🧍 Corpo» apre quattro schede:

- **Aspetto.** `pagina/aspetto.html` in un iframe.
- **Corpo in movimento.** Il corpo **completo** `joi_cmc.mjb`, lo stesso del test cieco, simulato in WebAssembly in un Web Worker con il maestro CMC e i riflessi. Pelle e capelli sono deformati sulla GPU come `mjv_updateActiveSkin`.
- **Biologia.**
- **Modello fisico.** Il corpo MuJoCo sorgente e quello compilato, da scaricare.

Joi accetta anche movimenti a parole («fai uno squat», «inchinati», «ti do una spinta») e domande sul corpo.

**Memoria associativa olografica** (`hrr/`, `joi65/memoria65.js`):
- ogni turno e ogni fatto raccontato si spargono su tracce da 1024 neuroni, scritte con un filtro di Kalman a covarianza piena in WebAssembly e lette con l'inferenza bayesiana;
- una traccia piena si chiude e se ne apre un'altra (neurogenesi);
- il ricordo entra nel Brain al posto di `Wassoc`, che era sempre zero;
- nel sonno: oblio, scelta del rumore per evidenza marginale, fattorizzazione esatta.

Prova cieca su frasi italiane vere, 1000 turni:
- precisione 0,995 e richiamo 1,000 sugli episodi;
- «ne abbiamo parlato?» giusto al 100% sia per le parole dette sia per quelle mai dette;
- fatti con correzioni giusti al 100%;
- l'HRR classica con la stessa lettura fa 0,882, 0,970, 97,8%, 84,7% e 99,1%.

Dettagli in [`hrr/README.md`](hrr/README.md).

**Il sé come modello di predizione** (`joi65/previsione65.js`, `joi65/gnomon65.js`, `joi65/previsione65.py`, `joi65/vendor/`), al posto di `WpredSelf`:
- dopo ogni risposta Joi prevede come reagirà l'utente: approvazione o correzione, parole riprese, lunghezza, sorpresa, emozione (col lessico emotivo del dialogo della 6.4);
- gnomon-forecast 1.4.0 (Apache-2.0), nella parte che serve riscritto in JavaScript, registra la previsione, la valuta contro i valori reali e la confronta con due riferimenti. Una prova di parità contro il gnomon vero in Python dà gli stessi numeri bit per bit (0 differenze su circa 128 000). Prima girava il Python vero dentro Pyodide: 6,4 MB e 3 s di avvio, contro 13 KB e meno di 1 ms;
- i risultati vanno nella memoria HRR (relazione `risultato_previsione`, peso 4) e spostano lo stile delle risposte;
- con un utente simulato, sull'esito il sé sbaglia circa il 20% in meno del riferimento migliore (+0,01 con reazioni casuali);
- lo stile si sposta nella direzione giusta in 3 ripetizioni su 3, con un effetto piccolo;
- la regressione della 6.4 è identica.

Dettagli nella sezione 10 di [`joi65/README_6_5.md`](joi65/README_6_5.md).

| Strumento | Cosa fa |
|---|---|
| `motore_c/joi_pagina.c`, `compila_wasm_pagina.sh` | il motore per la pagina: un solo file JS con il `.wasm` dentro. Il ciclo è quello del test cieco, a passi di 10 ms (`joi_avvia`/`joi_passo` in `joi_motore.c`; `joi_prova` è la stessa sequenza e dà risultati identici) |
| `strumenti/esporta_pagina_corpo.py` | le due skin del corpo completo, con ossa e pesi, per la deformazione nella pagina |
| `joi65/corpo.html`, `worker_motore.js`, `joi65.js`, `joi65.css` | visore del corpo, worker, integrazione nella 6.4 (schede, dialogo, stato interno, biologia) |
| `strumenti/assemble65.py` | la pagina unica: 6.4 + blocchi di dati (base64, gzip) |
| `joi65/prove/` | prove: test cieco del modulo della pagina, prova di fumo e regressione nel browser |

**Test cieco del modulo della pagina** (17 episodi, node 22):
- 2/17 cadute, gli stessi episodi del nativo;
- 14 episodi identici al nativo, 3 con scarti di 0,02–0,27° dovuti all'arrotondamento;
- **0,82×** il tempo reale (mediana).

**Nel browser** (Chromium): lo squat chiesto a parole dà lo stesso errore del nativo (0,6741°), a 0,89× il tempo reale.

## Ricostruire

```bash
pip install mujoco numpy scipy pillow osqp torch
pip install bpy            # Blender come modulo (Python 3.13), in un ambiente separato
git clone --depth 1 https://github.com/MyoHub/myo_sim
git clone --depth 1 https://github.com/makehumancommunity/mpfb2
(cd myo_sim && python -m myo_sim.build.compose --generate)
JOI_SENZA_CAPELLI=1 python strumenti/costruisci_pelle.py mpfb2/src/mpfb/data pelle
python strumenti/ottimizza_viso.py mpfb2/src/mpfb/data       # facoltativo: rifà strumenti/viso_joi.json
python -m biologia.calibra_ottica biologia/risultati            # colori dal genotipo (Monte Carlo)
python -m biologia.profilo_sss                                 # profili di diffusione per canale
python strumenti/verifica_sss_cycles.py biologia/risultati/profilo_sss.json biologia/risultati/sss_cycles.json   # taratura della pelle di Cycles (Python con bpy)
python strumenti/aspetto_blender.py pelle mpfb2/src/mpfb/data blender - 128   # (Python con bpy; legge pelle/proporzioni_viso.json)
cp blender/{pelle_joi.png,capelli_joi.*} pelle/
python strumenti/costruisci_corpo.py myo_sim/myo_sim/models/myofullbody.xml pelle mpfb2/src/mpfb/data corpo [fenotipo.json]
python strumenti/esporta_pagina.py pelle blender pagina          # testa, texture, parametri ottici per la pagina
python strumenti/esporta_fili.py blender/joi_aspetto.blend pagina   # fili e taratura dei capelli (Python con bpy)
(cd pagina && python3 -m http.server)                            # poi localhost:8000/aspetto.html
MUJOCO_GL=osmesa python strumenti/foto_corpo.py corpo/joi_corpo.xml foto.png
python matrix/cmc.py corpo/joi_corpo.xml 2.0          # prova del CMC: stare in piedi 2 s
OMP_NUM_THREADS=1 python matrix/addestra.py corpo/joi_corpo.xml risultati 4   # dimostrazioni, DAgger, test cieco (~1 h)
python strumenti/esporta_motore_c.py corpo/joi_corpo.xml motore_c/dati   # corpo, parametri, episodi per il C
(cd motore_c && make && ./prova_nativa dati)                              # test cieco in C nativo
(cd motore_c && EMSDK=/percorso/emsdk ./compila_wasm.sh && node wasm/prova_wasm.js dati)   # in WebAssembly
(cd hrr && EMSDK=/percorso/emsdk ./compila_wasm_hrr.sh && node tempi_wasm.js)              # memoria HRR in WebAssembly
OMP_NUM_THREADS=1 python matrix/prova_integrata.py corpo/joi_corpo.xml risultati/rete_motoria_joi.npz risultati_integrati/test_cieco.json 4   # sistema motorio integrato (~1 h)
OMP_NUM_THREADS=1 python matrix/addestra_grande.py corpo/joi_corpo.xml risultati_v8 4 risultati_v7/dati_dagger.npz   # terzo tentativo (~6 h, riprende da solo)
MUJOCO_GL=osmesa python strumenti/video_cmc.py corpo/joi_corpo.xml video.mp4 squat,saluto
```

Per vedere il corpo in movimento: `python -m mujoco.viewer --mjcf corpo/joi_corpo.xml` (serve uno schermo).

## Licenze

- Pelle, pesi, bersagli e maschere delle texture MakeHuman/MPFB2: CC0.
- Blender (bpy): GPL; usato solo come strumento, non distribuito con Joi.
- OSQP: Apache-2.0. PyTorch: BSD (solo per l'addestramento).
- Scheletro e muscoli MyoSuite: Apache-2.0.
- MuJoCo: Apache-2.0.
- Codice di questa cartella: GPL-3.0, come Joi.
