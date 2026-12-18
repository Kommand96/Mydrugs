# Joi 6.5.3 — l'omeostasi

Questa cartella costruisce **il corpo di Joi**: Physiomodel intero (tutti i sistemi d'organi,
derivato da HumMod) compilato in WebAssembly e pilotabile dalla pagina.

Tre pezzi, in ordine di dipendenza:

1. **il corpo** — `modelica/JoiCorpo.mo`, Physiomodel 1.0.0 chiuso e pronto, esportato come FMU 2.0
   di co-simulazione e compilato in WebAssembly con Emscripten. Il ponte verso JavaScript e'
   `wasm/joi_corpo_glue.c`.
2. **il sé** — legge e prevede le variabili fisiologiche (interocezione) e muove i punti di
   equilibrio, i pesi delle pulsioni e i parametri di Physiomodel che gli sono concessi (allostasi).
3. **CTCS-HRRL** — sceglie i comportamenti (mangiare carboidrati, proteine, grassi; bere; dormire;
   muoversi; coprirsi) avendo Physiomodel come sistema su cui gira.

Al 6.5.3 il punto 1 è fatto e misurato; 2 e 3 sono in corso.

## Licenze

Tutto compatibile GPL-3.0: Physiomodel sta sotto «Physiomodel License 1.0», che è la GPL-3.0 per
chiunque non sia un partner commerciale dell'autore; Physiolibrary 2.3.2 sotto BSD 3-Clause;
OpenModelica sotto OSMC-PL o GPL-3.0 a scelta; Emscripten sotto MIT/NCSA. Joi resta GPL-3.0.

## Come si costruisce

    strumenti/prepara_librerie.sh      # OpenModelica, Physiolibrary 2.3.2, Physiomodel 1.0.0 + rattoppi
    strumenti/costruisci_corpo.sh      # FMU -> WebAssembly (circa 80 s su 4 fili)

Ne escono `joicorpo.js` + `joicorpo.wasm` (circa 10 MB), la cartella `resources` con
`JoiCorpo_init.bin` e i `JoiCorpo_Jac*.bin` (che il runtime legge all'avvio), `io/input.txt`
(gli ingressi di Physiomodel, letti a percorso relativo) e `corpo_variabili.json` con il GUID
e i 608 segnali di primo livello del bus.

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

## `--fmiFilter=none`, non il valore predefinito

Con il filtro predefinito (`internal`) l'FMU esce con **il rene in uno stato non fisiologico**:
GFR 2,12e-5 invece di 2,25e-6 m³/s, pO2 tubulare a −17241 Pa, e in un'ora il corpo perde 1,4 K di
temperatura e 0,23 di pH. Non è una radice diversa trovata dal risolutore (cambiando metodo non
cambia nulla): è proprio un'altra equazione. Con `--fmiFilter=none` l'FMU coincide con la
simulazione di riferimento di OpenModelica.

## Misure (18 dicembre 2026, un filo, node 22 su questa macchina)

Confronto con la simulazione di riferimento `omc` (DASSL, tolleranza 1e-5, stesso modello):

| grandezza | riferimento a t=3600 s | WebAssembly a t=3600 s |
|---|---|---|
| temperatura centrale | 310,160625370 K | 310,160593723 K |
| pH arterioso | 7,418543386 | 7,418533015 |
| osmolarità del liquido extracellulare | 285,974894 mosm/l | 285,974896 mosm/l |
| glucosio | 6,177817 mmol/l | 6,177805 mmol/l |
| frequenza cardiaca | 1,158215 Hz (69,5/min) | 1,158214 Hz |

Sette cifre di accordo dopo un'ora di tempo fisiologico; il tutto **senza deriva**: il corpo sta
nel suo stato di riposo. A t=60 s l'accordo è lo stesso, e il risultato non cambia col passo di
comunicazione (dt da 0,01 a 1 s danno le stesse 9 cifre) né con la tolleranza.

Costo: inizializzazione 0,43 s una volta sola; **2,18 ms di CPU per secondo fisiologico**, cioè lo
0,22 % di un core a tempo reale (1 s di pagina = 1 s di corpo, come chiesto). Un'ora di fisiologia
in 7,9 s. Il modulo pesa 10,1 MB di WebAssembly.

Lo stato del corpo si salva e si ripristina con `fmi2GetFMUstate`/`fmi2SetFMUstate`
(`joi_salva`/`joi_ripristina`): verificato che dopo il ritorno la temperatura è identica al bit.
Serve a due cose: tenere il corpo fra una visita e l'altra, e lasciare che CTCS-HRRL provi
un'azione, veda dove finisce e torni indietro.
