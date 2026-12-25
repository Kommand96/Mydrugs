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
- **Dati**: ConvMix (Christmann, Saha Roy, Weikum; CC BY 4.0), conversazioni scritte da persone, 1680 di addestramento, 560 di sviluppo, 760 di prova. È in inglese: nelle altre sei lingue è tradotto in locale con OPUS-MT. Più domande che si reggono da sole (MKQA, Mintaka) e domande rivolte a Joi (Hannah).
- Non si tocca: ciò che riguarda crisi e salute (guardano la frase originale, prima), i comandi, le domande su Joi o su chi parla («dove abito io?»).

@FILO@

## 4. La rete di contesto accanto alla rete a impulsi
GRU di 128 neuroni (70.251 pesi, `js/contesto670.js`): legge tutti i livelli della frase fin qui, non solo l'ultimo, e prevede il successivo. Addestrata sulle 87.452 frasi della rete a impulsi.

| livello successivo | log-verosimiglianza | giusto |
|---|---|---|
| 6.6, rete a impulsi, test | −1,293 | 49,8% |
| rete di contesto, test | −1,132 | 57,3% |

Il test era già stato usato per la 6.5.2 e per calcolare questo tetto: è un controllo, non una prova cieca. Nella pagina la rete di contesto pesa 0,85: 1 sarebbe meglio di 3 millesimi sullo sviluppo, ma toglierebbe ogni voce a ciò che la rete a impulsi impara dal vivo. Lo stato di Joi (cautela, energia) si aggiunge dopo, a piena forza: da «tesa» le cautele restano (9% dei piani nella 6.6, 11% nella 6.7). Nella pagina dà gli stessi numeri di PyTorch (`prove/contesto_js.js`, scarto 4·10⁻⁶).

## 5. Regressione nella pagina vera
@REGR@

## Limiti
- Il Brain ricorda parole, non significati; e oggi nessuna parte di Joi ne ha bisogno per rispondere meglio.
- Le domande di seguito delle sei lingue sono traduzioni automatiche: nessun madrelingua le ha riviste.
- Il filo capisce le cose nominate, non i fatti: «e quello dopo?» o «perché?» restano fuori.
- L'errore più frequente è scegliere la cosa sbagliata fra due vicine (l'autore invece del libro). La risposta dice sempre di chi parla, così si vede.

## Rifare tutto
```
sh strumenti/compila670.sh                                                     # js/nucleo670.b64
python3 strumenti/brano670.py <pagina 6.6> brano670.js                         # il codice del Brain, vecchio e nuovo, per le prove in Node
node prove/scala670.js brano670.js conversazione.json uscita 67 3              # stati e segnali; poi joi65/prove/reti_66/an.py
python3 strumenti/contesto670.py <cartella>                                    # rete di contesto
python3 strumenti/traduci_filo.py …; python3 strumenti/filo_sole.py …; node prove/estrai_filo.js …; node prove/indizi_filo.js …
BRAIN=0 GIRI=8 H=64 python3 strumenti/filo_modello.py <cartella> it,en,es,fr,de,nl,pt 3
H=64 SOGLIA=0.3 python3 strumenti/filo_esporta.py <cartella> modello_0.pt dati/filo670.bin.gz
python3 strumenti/pagina670.py <pagina 6.6> <uscita.html> dati/filo670.bin.gz
node prove/dialogo670.js <pagina> uscita.json; node prove/migrazione670.js <pagina 6.6> <pagina 6.7> uscita.json
node ../lettore/prove/pagina_v659.js <pagina> uscita.json <frasi>…; node prove/confronta_pagine.js uscita66.json uscita67.json
```
