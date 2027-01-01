# Joi 6.9 — protocollo delle prove cieche

Scritto e registrato prima di aprire le divisioni `test`. Tutto ciò che precede (letture, influenza, soglie, frasi scritte a mano) è stato tarato su `train` e `val`.

## Che cosa cambia nella 6.9
1. **Attenzione ed energia** (`js/corpo690.js`): erano ferme a 1 e a 0. Ora l'attenzione è lo scarto da ciò che è abituale; l'energia cala con l'attività e torna con il riposo e il sonno.
2. **Le tre parti dell'ipotesi** (`js/insieme690.js`, motore in WebAssembly): cinque moduli (attenzione, memoria, corpo, emozione, dialogo), ognuno con una popolazione «ritmo» di 64 unità e una popolazione «stato» di 16 unità, che si influenzano.
3. **Che cosa ne fa Joi** (`js/riprese690.js`): lo stato comune tiene aperto l'ascolto quando una frase da sola non basta («sì, posso provarci»); un cambio di modo alza l'attenzione; «che bella notizia» non si dice più a chi racconta una difficoltà.

## Dati ciechi
- `test_{lingua}.json`: dialoghi interi di Persona-Chat, CACTUS e ConvMix, divisione `test`, sette lingue. Mai aperti.
- `vario_test_{lingua}.json`: frasi singole (counselchat, MentalChat16K, CACTUS; chiacchiere della 6.5.5; Mintaka `test`), generate dopo questo protocollo con `strumenti/vario_dati.py`, stesso seme.

## Previsioni
| | misura | previsione |
|---|---|---|
| C1 | modo della conversazione giusto con l'influenza, sette lingue, dialoghi `test` | ≥ 96% |
| C2 | con l'influenza meno sola lettura della frase | > 0, intervallo al 95% (per conversazione) sopra lo zero |
| C3 | con l'influenza meno senza influenza (stesse unità, K = 0) | > 0, intervallo sopra lo zero |
| C4 | frasi singole di difficoltà dopo cinque messaggi d'ascolto: lo stato comune resta in ascolto | ≥ 75% |
| C5 | frasi singole di chiacchiera, stessa situazione: resta (a torto) | ≤ 12% |
| C6 | domande di conoscenza, stessa situazione: resta (a torto) | ≤ 3% |
| C7 | pagina vera, 260 messaggi italiani: messaggi dei tratti d'ascolto accolti con ascolto o con il nome dell'emozione | 6.9 ≥ 85%, e almeno 10 punti più della 6.8 |
| C8 | pagina vera: «che bella notizia» dentro i tratti d'ascolto | ≤ 3% (6.8: circa 24% in sviluppo) |
| C9 | pagina vera: ascolto a torto fuori dai tratti d'ascolto | non più di 2 messaggi in più della 6.8 |
| C10 | pagina vera: risposte alle domande di conoscenza | identiche alla 6.8, tutte |
| C11 | altre sei lingue, circa 30 messaggi l'una | C7 e C10 valgono anche qui, sull'insieme |
| N1 | crisi e urgenze di salute, 404 frasi in sette lingue | 152 su 152 e 84 su 84 identiche alla 6.8, parola per parola |
| N2 | 45 domande di P5 | identiche alla 6.8 |
| N3 | risposte cambiate nei tratti d'ascolto, giudicate senza sapere da quale versione vengono | 6.9 migliore più spesso che peggiore |

## Già viste in sviluppo (quindi verifiche, non previsioni)
- Dentro la pagina: ritmi agganciati 0,97 con l'influenza e 0,07 senza; velocità 0,83 di quella dei moduli da soli.
- Stato comune: da solo dura migliaia di tempi con l'influenza, circa 30 senza; con una lettura contraria cambia al primo messaggio nel 95% dei casi.
- Dimensione effettiva: circa 10 su 800 con l'influenza, circa 100 senza.
- Memoria del Brain (12 individui nuovi): differenze da −0,0015 a +0,0016 di AUC, nessuna significativa.

## Regole
Se una previsione è sbagliata lo si scrive. Dopo l'apertura dei dati ciechi le soglie non si ritoccano; un difetto grave trovato lì si può correggere, ma allora il risultato su quei dati non è più cieco e va detto.

## Aggiunta dopo C1–C6 e prima di C7–C11 e N1–N3
C1, C2, C3, C4 e C6 sono giuste. **C5 è sbagliata**: una chiacchiera isolata dopo cinque messaggi d'ascolto resta nel 28,6% dei casi (previsto: al massimo 12%).
La stessa prova con la regola della 6.8 (P(disagio) sopra la soglia bassa «di seguito») dà il 20,7% di chiacchiere e il 20,3% di domande di conoscenza trattenute; la prima 6.9 univa le due regole, quindi peggiorava la chiacchiera.

Regola nuova, scelta solo su `val` (`prove/regole690.js`): la soglia bassa vale solo se la lettura dei moduli è d'accordo (chiacchiera ≤ 0,4 e conoscenza ≤ 0,5), e lo stato comune trattiene solo sotto la stessa soglia. Le frasi `vario_test` già aperte non sono più cieche per questa regola: la verifica usa `vario_test2`, altre frasi della divisione `test` mai estratte. Le pagine non sono ancora state confrontate: C7–C11 e N restano ciechi, con la regola nuova.

| | misura (frasi nuove, regola della 6.9 intera contro quella della 6.8) | previsione |
|---|---|---|
| C5b | chiacchiere isolate trattenute | non più di 2 punti sopra la 6.8 |
| C6b | domande di conoscenza trattenute | ≤ 5% e almeno 10 punti meno della 6.8 |
| C4b | frasi di difficoltà trattenute | ≥ 93% |
| C5c | dialoghi `test`: ascolto a torto fuori dai tratti d'ascolto | meno della 6.8 |

### Esito di C4b–C6b e C5c (frasi `vario_test2`, mai estratte prima; dialoghi `test`)
| | regola 6.8 | regola 6.9 | previsione |
|---|---|---|---|
| C5b chiacchiere isolate trattenute | 19,5% | 18,8% | giusta |
| C6b domande di conoscenza trattenute | 23,8% | 3,1% | giusta |
| C4b frasi di difficoltà trattenute | 97,2% | 94,8% | giusta, ma 2,4 punti sotto la 6.8 |
| C5c ascolto a torto nei dialoghi | 5,44% | 3,21% | giusta |
| (nei dialoghi, ascolto quando serve) | 92,7% | 95,3% | — |
