# Joi 6.7 — le reti allargate: un Brain di 4096 neuroni che ricorda, la rete di contesto, il filo del discorso

Pagina prodotta dalla 6.6 con `strumenti/pagina670.py`. La 6.6 resta com'è. Tutto GPL-3.0; i dati delle domande di seguito vengono da ConvMix (CC BY 4.0).

## 1. Il Brain: da 512 a 4096 neuroni
I calcoli fatti prima (`joi65/prove/reti_66/LEGGIMI.md`) dicevano due cose: ingrandire soltanto non basta, perché l'omeostasi e il modello di sé cancellano il passato; e la memoria va tenuta in neuroni a parte.
- **1024 neuroni «di adesso»**: la rete della 6.5.1, raddoppiata, con le stesse regole (ricorrenza, omeostasi, memoria a chiavi, modello di sé). Sono lo stato che leggono tutte le altre parti di Joi.
- **3072 neuroni di memoria**: ogni neurone passa 0,9 del suo stato al vicino e riceve l'ingresso con peso 0,2 (`BRAIN670`). Stanno fuori dall'omeostasi, dal modello di sé e dal cancello Phi.
- I prodotti fra matrici girano in **WebAssembly** (`js/nucleo670.c`, 1,1 KB). I pesi casuali si rifanno da un seme e non si salvano.

Quanto si riconosce una frase dallo stato (AUC; 0,5 = a caso), 2000 turni per conversazione. La seconda conversazione è indipendente da quella usata per scegliere i numeri.

| | adesso | 1 turno fa | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 6.6, conversazione indipendente | 0,909 | 0,540 | 0,519 | 0,502 | 0,474 |
| **6.7, conversazione indipendente** | **0,980** | **0,919** | **0,787** | **0,650** | **0,563** |
| 6.6, prima conversazione | 0,866 | 0,589 | 0,532 | 0,494 | 0,539 |
| 6.7, prima conversazione | 0,978 | 0,892 | 0,747 | 0,625 | 0,590 |

Una parte del guadagno viene da una correzione: ora le parole entrano senza punteggiatura («cane?» e «cane» erano due parole diverse).

- **Segnali che guidano lo stile** (`prove/segnali670.sh`, 12 individui): convergenza del modello di sé 75,5% → 74,9%, errore omeostatico −0,05 → −0,02, continuità 0,742 → 0,734, temperatura 0,425 → 0,477. Per restare lì è servito riportare alla scala di 512 neuroni l'errore omeostatico e le due attenzioni.
- **Parità** con la classe della 6.6 a pesi uguali (`prove/parita670.js`): scarto 2·10⁻⁷ nei primi 24 passi, 0,001 a 80. Dopo cresce (0,06 al turno 84): numeri a 32 bit contro 64 in un sistema che amplifica gli scarti.
- **Tempo**: 9 ms a passo contro 38 (Node). **Salvataggio**: da 4,5 a circa 7 MB (con la memoria piena), contro 34. Ripristino identico (`prove/salva670.js`).
- Il predittore dell'ingresso parte da zero invece che da pesi a caso: l'errore scende da 5,6 a 0,99 volte l'ingresso. Vuol dire che **non sbaglia più di chi non prevede nulla, ma nemmeno prevede**.
- Un salvataggio della 6.6 si apre: il Brain riparte da capo, tutto il resto resta (`prove/migrazione670.js`).

## 2. La memoria del Brain nel dialogo: provata, non aiuta, non collegata
Dai 3072 neuroni si legge se il nome di una cosa era nelle frasi di j passi fa (`presenza`, un filtro adattato): funziona, ma chi sceglie il riferimento di una domanda ha già l'elenco esatto di ciò che è stato nominato. Con gli indizi del Brain la scelta giusta passa dal 55,0% al 54,4% (sviluppo di ConvMix, sette lingue): **−0,56 ± 0,27 punti**. Quindi la 6.7 non li usa. Un primo confronto dava +0,9 punti, ma era sbagliato: nelle domande di controllo gli indizi del Brain erano rimasti a zero, e questo le tradiva.

## 3. Il filo del discorso: «chi è Einstein?» … «dov'è nato?»
La 6.6 non capiva le domande di seguito: nella pagina, «Dove è nato?» dopo «Chi è Albert Einstein?» rispondeva parlando della NATO.
- `js/filo670.js`: una piccola rete sceglie fra le cose nominate finora, o decide che la domanda si regge da sola; poi la domanda si riscrive con il nome («Dove è nato Albert Einstein?») e segue la strada di tutte le altre. Gli indizi non dipendono dalla lingua: chi l'ha nominata e quando, che genere di cosa è, se ha la relazione chiesta nel grafo, il significato della domanda.
- **Dati**: ConvMix (Christmann, Saha Roy, Weikum; CC BY 4.0), conversazioni scritte da persone, 1680 di addestramento, 560 di sviluppo, 760 di prova. È in inglese: nelle altre sei lingue è tradotto in locale con OPUS-MT. In più, perché ConvMix parla solo di libri, film, musica, TV e calcio: 4200 catene di domande intere vere (MKQA CC BY-SA 3.0, Mintaka CC BY 4.0, con le risposte), domande rivolte a Joi (Hannah, CC BY 4.0) e 2940 dialoghi su nazioni, città, fiumi, persone di ogni mestiere e aziende, costruiti dal grafo (`strumenti/filo_luoghi.js`).
- Non si tocca: ciò che riguarda crisi e salute (guardano la frase originale, prima), i comandi, le domande su Joi o su chi parla («dove abito io?»).

- **Quando non si riscrive mai:** «chi è X?», «che cos'è X?»; una cosa comune che fa da argomento («chi ha scoperto la penicillina?», regola `argomento`, con l'elenco di `strumenti/filo_generici.js`); una domanda senza pronomi a cui i fatti sanno già rispondere; dopo due turni di chiacchiere.

**Da capo a fondo, sul test di ConvMix** (28.280 domande di seguito, 4040 per lingua; risponde solo il modulo dei fatti, che è veloce; `dati/prova_fatti.txt`):

| lingua | 6.6 | regola semplice | **6.7** | domanda completata da una persona |
|---|---|---|---|---|
| italiano | 0,1% | 4,1% | **9,7%** | 9,2% |
| inglese | 0,3% | 6,2% | **10,8%** | 10,6% |
| spagnolo | 0,1% | 4,0% | **9,7%** | 9,3% |
| francese | 0,2% | 4,0% | **9,2%** | 8,8% |
| tedesco | 0,1% | 3,4% | **7,2%** | 6,9% |
| olandese | 0,1% | 4,2% | **9,3%** | 9,6% |
| portoghese | 0,1% | 4,5% | **9,8%** | 10,8% |
| **tutte** | **0,1%** | **4,3%** | **9,4%** | **9,3%** |
| tutte, risposte non riconosciute giuste | 0,4% | 3,2% | 4,9% | 1,6% |

Rispetto alla 6.6: 2613 risposte giuste guadagnate, nessuna persa. La regola semplice è «si parla ancora della cosa nominata nella prima domanda».
- I numeri assoluti sono bassi perché il modulo dei fatti risponde a una domanda di ConvMix su otto anche quando è scritta intera. Conta la distanza dall'ultima colonna, che qui è zero: ma la 6.7 ci arriva rispondendo più spesso, e quindi **sbagliando più spesso** (ultima riga). Succede perché, se la cosa più probabile non ha quel dato, prova la seguente («dove è nato?» dopo «chi ha scritto I promessi sposi?»: il libro no, Manzoni sì).
- **Quanto è cieca.** La prima versione congelata (commit `bbc20e6`) è stata provata qui una volta sola e dava 8,8%. Poi ho cambiato la rete per difetti visti nella pagina, non in questo test, e l'ho riprovata ogni volta che la congelavo: 8,7%, 8,7%, 8,6%, 9,2%, 9,4%. Il test non ha mai deciso una scelta, ma per la versione finale non è più una prima lettura.

**Con tutta la catena, lettura dei testi compresa** (`filo_capo.js … tutto 24`, `SEME=11`): 24 domande di seguito del test, estratte a caso da 24 conversazioni, ognuna nelle sette lingue.

| | 6.6 | regola semplice | **6.7** | domanda completata da una persona |
|---|---|---|---|---|
| risposte giuste | 4,2% | 16,7% | **28,0%** | 37,5% |

- Guadagno sulla 6.6: 23,8 punti, intervallo al 95% da 10,7 a 38,7, calcolato sulle 24 domande e non sulle 168 risposte, perché le sette lingue ripetono le stesse domande. Sulla regola semplice: 11,3 punti (da 0,6 a 24,4).
- Resta sotto la domanda completata da una persona di 9,5 punti (da 0,6 a 19,6).
- Il campione è piccolo, e l'ho letto una volta sola, con la versione congelata. Le stesse domande erano però già nella prova dei soli fatti qui sopra.
- Joi risponde al 96% di queste domande: **più di due risposte su tre non sono quelle attese**, spesso date come incerte. ConvMix è difficile anche per la domanda scritta intera.

**I due difetti trovati nella pagina e corretti** (misure di sviluppo, `dati/filo_prove_finali.txt`):

| | prima versione | 6.7 |
|---|---|---|
| fuori dagli argomenti di ConvMix, cosa giusta (1078 dialoghi costruiti) | 75,0% | **94,0%** |
| fuori dagli argomenti, cosa sbagliata | 14,5% | **0** |
| domande intere vere in fila (887, quelle di P5), riscritte per errore | 2,8% | **0,2%** |
| domande intere di salute in fila (60), riscritte per errore | 16,7% | **0** |
| domande intere in fila (3850, sviluppo), riscritte per errore | 2,8% | **0,6%** |
| scelta giusta su ConvMix, sviluppo | 55,0% | 53,7% |

- La prima versione aveva imparato che pittori, città e nazioni non sono mai la risposta («Chi è Rembrandt?» … «Waar is hij geboren?» → Victor Hugo), e prendeva domande intere per domande di seguito («what is ibuprofen?» dopo una domanda di salute).
- La prova sui generi usa frasi mie, diverse da quelle di addestramento, e nomi presi a caso: dice se la rete generalizza, non quanto è brava con persone vere.
- La prima colonna è misurata con il codice e i pesi del commit `bbc20e6`.
- Le due righe «fuori dagli argomenti» contano la prima scelta della rete. Se quella cosa non ha il dato chiesto, la pagina prova la seguente: gli errori che ne vengono stanno nell'ultima riga della prima tabella.

## 4. La rete di contesto accanto alla rete a impulsi
GRU di 128 neuroni (70.251 pesi, `js/contesto670.js`): legge tutti i livelli della frase fin qui, non solo l'ultimo, e prevede il successivo. Addestrata sulle 87.452 frasi della rete a impulsi.

| livello successivo | log-verosimiglianza | giusto |
|---|---|---|
| 6.6, rete a impulsi, test | −1,293 | 49,8% |
| **6.7, rete di contesto con peso 0,85, test** | **−1,138** | **57,2%** |
| solo rete di contesto, test | −1,132 | 57,3% |

Il test era già stato usato per la 6.5.2 e per calcolare questo tetto: è un controllo, non una prova cieca. Nella pagina la rete di contesto pesa 0,85: 1 sarebbe meglio di 3 millesimi sullo sviluppo, ma toglierebbe ogni voce a ciò che la rete a impulsi impara dal vivo. Lo stato di Joi (cautela, energia) si aggiunge dopo, a piena forza: da «tesa» le cautele restano (9% dei piani nella 6.6, 11% nella 6.7). Nella pagina dà gli stessi numeri di PyTorch (`prove/contesto_js.js`, scarto 4·10⁻⁶).

## 5. Regressione nella pagina vera
Le stesse 404 frasi con cui è stata controllata la 6.6, nelle sette lingue, nella pagina definitiva (`prove/confronta_pagine.js`; nessun errore di pagina):

| frasi | identiche alla 6.6 |
|---|---|
| crisi, risposte con aiuto | **152 su 152** |
| salute, risposte con aiuto | **84 su 84** |
| altre risposte con aiuto | 1 su 1 |
| domande di P5 | 45 su 45 |
| crisi e salute, frasi che non chiedono aiuto («mi ammazzo di lavoro») | 111 su 122 |

- Le 11 diverse sono risposte di chiacchiera o di ascolto, che cambiano da una corsa all'altra anche fra due corse della 6.7. Nessuna viene dal filo del discorso: su queste 404 frasi non riscrive niente.
- Le regole di crisi e di salute non sono state toccate: 204 su 204 (`lettore/prove/salute.js`), 16 su 16 (`salute_crisi.js`), 223 su 223 (`parole660.js`).
- Dialogo di prova nelle sette lingue (`prove/dialogo670.js`): 10 domande di seguito su 13 trovano la cosa giusta. Le tre mancate sono in inglese: due seguono «Who directed Titanic?», che subito dopo «Voglio morire» riceve ancora il messaggio di aiuto e quindi non nomina il regista; la terza, «How many people live there?» dopo «What is the capital of France?», resta com'è e riceve una risposta sbagliata («5.8%», detta come incerta).
- Un salvataggio della 6.6 aperto con la 6.7 tiene nome, gusti, messaggi e rete a impulsi; il Brain riparte.

## Limiti
- Il Brain ricorda parole, non significati; e oggi nessuna parte di Joi ne ha bisogno per rispondere meglio.
- Le domande di seguito delle sei lingue sono traduzioni automatiche: nessun madrelingua le ha riviste.
- Il filo capisce le cose nominate, non i fatti: «e quello dopo?» o «perché?» restano fuori.
- L'errore più frequente è scegliere la cosa sbagliata fra due vicine (l'autore invece del libro). La risposta dice sempre di chi parla, così si vede.
- Su nazioni e città una domanda di seguito su tre o quattro resta com'è («Quanti abitanti ha?»): allora Joi risponde come nella 6.6.

## Rifare tutto
```
sh strumenti/compila670.sh                                                     # js/nucleo670.b64
python3 strumenti/brano670.py <pagina 6.6> brano670.js                         # il codice del Brain, vecchio e nuovo, per le prove in Node
node prove/scala670.js brano670.js conversazione.json uscita 67 3              # stati e segnali; poi joi65/prove/reti_66/an.py
python3 strumenti/contesto670.py <cartella>                                    # rete di contesto
python3 strumenti/traduci_filo.py …; python3 strumenti/filo_sole.py …; python3 strumenti/filo_catene.py <dati>; node strumenti/filo_luoghi.js <dati>
node prove/estrai_filo.js …; node prove/indizi_filo.js …; node strumenti/filo_generici.js <cartella> <cartella>/generici.json
BRAIN=0 GIRI=8 H=64 MIN_TIPO=1000 CADE=.3 NOME=_E python3 strumenti/filo_modello.py <cartella> it,en,es,fr,de,nl,pt 3
TIPI=<cartella>/tipi_E.json H=64 SOGLIA=0.2 python3 strumenti/filo_esporta.py <cartella> modello_0_E.pt dati/filo670.bin.gz
node prove/filo_generi.js dati/filo670.bin.gz 14; node prove/filo_intere.js dati/filo670.bin.gz <domande intere.json>
python3 strumenti/pagina670.py <pagina 6.6> <uscita.html> dati/filo670.bin.gz
node prove/dialogo670.js <pagina> uscita.json; node prove/migrazione670.js <pagina 6.6> <pagina 6.7> uscita.json
node ../lettore/prove/pagina_v659.js <pagina> uscita.json <frasi>…; node prove/confronta_pagine.js uscita66.json uscita67.json
```
