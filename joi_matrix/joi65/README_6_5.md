# Joi 6.5 — il corpo: aspetto, 416 muscoli in movimento, biologia

Pagina: `Joi_6_5_corpo_aspetto_movimento_gpl-3.0.html`. Si apre direttamente nel browser, come le versioni precedenti.

È la **Joi 6.4 completa** (il mondo, il dialogo in sette lingue, il sonno, il genoma, la personalità), con dentro tutto il lavoro MATRIX sul corpo:

1. **Aspetto.** Viso, pelle, occhi e capelli in WebGL2. È la versione per il browser della resa di Cycles, tarata e misurata contro Cycles.
2. **Corpo in movimento.** Il corpo di Joi in MuJoCo 3.17: 103 segmenti, 123 articolazioni, 416 muscoli.
   - Lo muovono il maestro CMC e i riflessi spinali, in WebAssembly dentro un Web Worker.
   - La simulazione usa il **modello fisico completo e attuale**: `joi_cmc.mjb`, 134 MB, compilato da `corpo/joi_corpo.xml` con mesh, texture e skin. È lo stesso file del test cieco.
3. **Biologia.** Dal genotipo ai pigmenti e al colore di pelle, iride e sclera. Ci sono le validazioni di ottica, occhio e pelle (anche quelle fallite), le molecole e le proporzioni del viso.
4. **Modello fisico.** Il corpo MuJoCo sorgente (`corpo/`: XML, mesh, texture, giunti) e il corpo compilato del test cieco, scaricabili dalla pagina. Servono per il lavoro futuro.
5. **Il corpo a parole.** Puoi chiederle:
   - movimenti: «fai uno squat», «inchinati», «salutami con la mano», «apri le braccia», «piega le braccia», «dondola», «ruota il busto», «stai in piedi», «ti do una spinta da destra»;
   - domande sul corpo: «quanto sei alta?», «quanto pesi?», «quanti muscoli hai?», «di che colore sono i tuoi occhi?», «che capelli hai?».

   Quando un movimento finisce, Joi scrive nella conversazione com'è andato: se è caduta, l'errore e la velocità.
6. **Memoria associativa olografica** (sezione 8). Ogni turno e ogni fatto che racconti si spargono su tracce da 1024 neuroni (HRR), scritte con un **filtro di Kalman completo** (covarianza 1024 × 1024, in C compilato in WebAssembly) e lette con l'**inferenza bayesiana**:
   - le risposte dicono anche la probabilità di avere ragione;
   - quando una traccia è troppo piena se ne apre una nuova (neurogenesi);
   - nel sonno la memoria si consolida;
   - il ricordo entra anche nel Brain, al posto di `Wassoc`, che non veniva mai scritto.

   Puoi chiederle «cosa mi piace?», «dove vivo?», «cosa ricordi di me?», «cosa sai di te?», «abbiamo parlato di …?», «com'è fatta la tua memoria?».
7. **Il sé come modello di predizione** (sezione 10), al posto di `WpredSelf`:
   - dopo ogni risposta Joi prevede come reagirai;
   - **gnomon-forecast** (un pacchetto Python, qui nella parte che serve riscritta in JavaScript, con una prova che dà gli stessi numeri bit per bit) registra la previsione e la valuta contro ciò che succede davvero e contro due previsioni di riferimento;
   - i risultati vanno nella memoria olografica con peso alto, classificati come «risultato della previsione», e spostano lo stile delle risposte.

   Chiedile «come vanno le tue previsioni?».

Si apre con il pulsante **🧍 Corpo** in alto. I dati del corpo sono in blocchi compressi dentro la pagina e si leggono solo quando servono, quindi l'avvio della parte 6.4 non rallenta.

---

## 1. Aspetto (scheda «Aspetto»)

È `pagina/aspetto.html` del repository MATRIX dentro un iframe: stesso codice, dati presi dalla pagina madre.

- **Pelle.** Il colore di base viene dalla cottura di Cycles. La diffusione sottocutanea è separabile sullo schermo e usa la funzione di riga Monte Carlo per canale (rosso 0,75 mm, verde 0,43 mm, blu 0,24 mm di distanza media). La luce viene da luci ad area esatte (Lambert per poligoni), con ombre PCSS e GGX a due strati.
- **Occhio.** Il raggio è calcolato nel frammento: cornea di Navarro (R 7,72 mm, Q −0,26, n 1,3374), rifrazione, iride in rilievo, riflessi delle luci.
- **Capelli, sopracciglia, ciglia.** 81.434 fili della scena Blender. Il modello Kajiya-Kay a due lobi è adattato alla radianza di Cycles sotto 9 direzioni del sole.
- **Misura contro Cycles** (stessa scena, stessa camera):
  - ΔE2000 sulla pelle: media 4,25, mediana 3,45, 95° percentile 9,5;
  - SSIM della luminanza sulla pelle: 0,95.
  - La pagina resta più scura del 6–10% in modo uniforme. La causa non è dimostrata.

## 2. Corpo in movimento (scheda «Corpo in movimento»)

### Come funziona

- **Worker.** Un Web Worker carica MuJoCo 3.17 compilato in WebAssembly insieme al motore di Joi (`motore_c/joi_pagina.c` + `joi_motore.c`). Gira in un solo file JavaScript, con il `.wasm` dentro.
- **Ciclo.** È quello del test cieco:
  - ogni 10 ms il maestro CMC risolve il problema delle eccitazioni dei muscoli (risolutore duale esatto);
  - in mezzo, 5 passi di fisica da 2 ms con i riflessi da stiramento (500 Hz, 20 ms di ritardo).
- **Modello.** È il **corpo completo** `joi_cmc.mjb`: 166.345 vertici di mesh, 2 skin, 9 texture, attuatori del CMC (residui e riserve quasi nulli). La pagina mostra nel pannello cosa ha caricato.
- **Pelle e capelli.** Sono le due skin di MuJoCo (14.677 + 89.760 vertici), deformate sulla scheda video con la formula di `mjv_updateActiveSkin` (fino a 7 ossa per vertice, nessun troncamento).
  - La resa del corpo intero è **semplificata**: diffusione «avvolta», un'ombra, GGX. **Non è tarata su Cycles**; la resa tarata è quella della scheda Aspetto.
- **Movimenti.** Sono gli 11 movimenti del test cieco, composti inclusi, più «in piedi». Le spinte sul torace sono di 90 N per 0,12 s, come nel test, nelle quattro direzioni.
- **Cosa mostra.** Durante il movimento: tempo simulato contro tempo reale, attivazione media e i cinque muscoli più attivi. Alla fine: caduta sì o no, errore di inseguimento, millisecondi di maestro, riflessi e fisica, iterazioni del risolutore.

### Misure

**Test cieco** con il motore della pagina: stesso file WebAssembly, eseguito in node 22, 17 episodi.

| | Cadute | Errori di inseguimento | Rispetto al tempo reale |
|---|---|---|---|
| C nativo (riferimento) | 2/17 (episodi 8 e 16) | — | 1,01× |
| **WebAssembly della pagina** | **2/17 (gli stessi)** | 14 episodi identici al nativo; 3 diversi di 0,02–0,27° (episodi 8, 12, 16) | **0,82×** mediana (0,74–0,95×) |

**Lettura onesta**
- Le piccole differenze in 3 episodi vengono dall'aritmetica in virgola mobile: il nativo usa FMA e l'ottimizzazione «fast-math», e quegli episodi sono quasi caotici (due sono le cadute).
- Le cadute sono le stesse.
- Nel browser va un po' più lento del reale: il movimento si vede a circa 0,8× la velocità vera. La pagina lo scrive.
- **Non c'è la rete motoria.** Il terzo tentativo completava 2 episodi su 17 da sola, quindi il corpo è guidato dal maestro CMC e dai riflessi, come nel test cieco del C.
- Il dialogo **avvia** i movimenti che esistono già. Joi non inventa movimenti nuovi.

## 3. Biologia (scheda «Biologia»)

- **Dati.** I risultati di `biologia/` del repository MATRIX:
  - genotipo: HERC2, OCA2, SLC24A5, SLC45A2, TYR, MC1R, IRF4, KITLG;
  - colori calcolati di pelle (viso, corpo, labbra, palmo, orecchio), stati del viso (rossore, pallore, cianosi, freddo), iride (A/A di Joi, A/G, G/G) e sclera;
  - spettri di riflettanza;
  - validazioni di ottica (14/14), occhio (19/21) e pelle (18/19), con le prove non superate in chiaro;
  - molecole della melanogenesi;
  - proporzioni del viso.
- **Verifiche e validazioni.** Le **verifiche** controllano un calcolo contro un risultato noto. Le **validazioni** sono confronti con dati che non sono serviti a costruire il modello. La pagina le distingue.

## 4. Modello fisico (scheda «Modello fisico»)

- `joi_corpo_mujoco.tar.gz`: la cartella `corpo/` intera.
  - `joi_corpo.xml` (11 MB);
  - ossa `mesh/`;
  - pelle e capelli (OBJ, PNG);
  - `giunti_pelle.json`;
  - `joi_corpo_info.json`.

  Si apre con `python -m mujoco.viewer --mjcf corpo/joi_corpo.xml`.
- `joi_cmc.mjb.gz`: il corpo compilato con gli attuatori del maestro. È quello che la pagina simula.

## 5. Cosa non cambia

La parte 6.4 è identica: il codice del mondo, del dialogo, delle lingue, del genoma e della personalità non è stato toccato.

Le uniche modifiche sono:
- la risposta passa prima per il riconoscitore del corpo, che risponde solo a movimenti e domande sul corpo, e poi per le domande sulla memoria (sezione 8);
- la memoria HRR:
  - si scrive dopo ogni turno;
  - entra nel termine a lungo termine della memoria del Brain, al posto di `Wassoc`, che valeva sempre zero;
  - il gene C6 (ippocampo) nel sonno segue il suo carico invece della norma di `Wassoc`, che era sempre zero;
  - nel sonno si consolida;
  - si salva con il resto dello stato;
- due righe in più nello stato interno;
- il titolo e la nota.

La misura di regressione è nella sezione 7.

## 6. Dimensioni

- La pagina pesa circa 376 MB: 252 MB della 6.4, più circa 120 MB di corpo e aspetto in base64. Gnomon in JavaScript pesa 13 KB (con Pyodide erano 8 MB).
- Il blocco più grande è il corpo completo compilato: 134 MB, 37 MB compressi.
- Corpo e aspetto si decomprimono solo quando si apre il pannello.

## 7. Prove nel browser

Le prove sono in `joi65/prove/`, con Chromium e la pagina aperta da file://.

**Prova di fumo** (`fumo65.js`, `fumo65.log`)
- La pagina è pronta in 28 s, come la 6.4 (20–25 s).
- Domande e comandi:
  - il saluto col nome e «i cani possono volare?» rispondono come nella 6.4;
  - «quanto sei alta?», «di che colore sono i tuoi occhi?» e «quanti muscoli hai?» rispondono dal corpo.
- **Aspetto:** resa completa in 198 s con SwiftShader, cioè la scheda video emulata sulla CPU; su una scheda vera è molto più veloce, ma non l'ho misurato.
- **Corpo:** «fai uno squat» apre il pannello e avvia il movimento.
  - Esito nel browser: in piedi, **errore 0,6741°, identico al C nativo**, 0,89× il tempo reale (maestro 5,3 ms, fisica 5,3 ms, riflessi 0,6 ms per 10 ms).
  - Alla fine Joi lo scrive nella conversazione.
- **Biologia:** 7 tabelle e gli spettri.
- **Modello fisico:** il download del corpo MuJoCo funziona (19,8 MB compressi).
- Nessun errore JavaScript; solo avvisi di prestazioni di WebGL.

**Regressione della 6.4** (`misura64.js`: le stesse domande e conversazioni della 6.4, nella pagina 6.5)

| | 6.4 | 6.5 |
|---|---|---|
| Sì/no dirette | 97,9% | 97,9% |
| Sì/no giuste (verifica) | 89,0% (90,4%) | 89,0% (90,4%) |
| Aperte giuste | 80,0% | 80,0% |
| Turni di conversazione giusti | 100% | 100% |
| **Misura alla cieca**: sì/no giuste, aperte giuste | 75,7%, 75,0% | 75,7%, 75,0% |

- Sono 283 risposte in tutto. Una sola ha un testo diverso: «tu cosa ti piace fare?», dove la seconda delle cose che piacciono a Joi è estratta a caso. È giusta in entrambe le versioni.
- Il riconoscitore del corpo non intercetta nessuna delle 1097 frasi degli insiemi di prova della 6.4 (domande, conversazioni, sette lingue). Intercetta invece i comandi veri, anche nella forma «puoi fare un inchino?». Non scatta su frasi come «gli uccelli possono piegare le ali?» o «cosa significa squat?».

## 8. Memoria associativa olografica (HRR + filtro di Kalman completo)

Codice: `hrr/joi_hrr.c` (C, in WebAssembly: `hrr/wasm/joi_hrr.js`, 49 KB) e `joi65/memoria65.js`. Dettagli e misure in [`hrr/README.md`](../hrr/README.md).

- **Cosa ricorda.**
  - Alla nascita, i dati di Joi su di sé: altezza, massa, muscoli, occhi, capelli, corpo.
  - A ogni turno:
    - i fatti che racconti (memoria relazionale e dialogo della 6.4: gusti, dove vivi o lavori, cosa studi…);
    - l'episodio, cioè quali parole sono state dette e quando.
- **Dove.** Su tracce da 1024 neuroni: ogni fatto è la convoluzione circolare dei suoi simboli e si sparge su tutti i neuroni della traccia.
- **Come scrive.** Con un filtro di Kalman esatto a covarianza piena 1024 × 1024: un aggiornamento di Cholesky per fatto, circa 1,4 ms. Una correzione («non mi piace più la pizza», «ora abito a Milano») toglie in modo esatto l'osservazione vecchia.
- **Neurogenesi.** Quando la traccia attiva si riempie, cioè quando il rumore di lettura supera 0,17, se ne apre un'altra. Di quella chiusa restano 1024 numeri.
- **Come ricorda.** Con l'inferenza bayesiana: lo slegamento in frequenza dà l'ampiezza di ogni candidato, e il rapporto fra «registrato» e «mai scritto» dà la probabilità a posteriori. Fra le tracce, un filtro di Kalman segue il valore di un fatto nel tempo. Le percentuali nelle risposte sono queste probabilità.
- **Nel Brain.** Il termine a lungo termine della memoria (prima `Wassoc`, mai scritto: era sempre zero) è lo stato che il Brain aveva negli episodi che il messaggio richiama. Quando nulla viene richiamato vale zero, come prima.
- **Nel sonno.**
  1. oblio della traccia attiva;
  2. scelta del rumore per evidenza marginale;
  3. fattorizzazione di Cholesky esatta (circa 0,5 s).

  Il registro del sonno lo riporta.
- **Salvataggio.** Con il resto dello stato, in IndexedDB: circa 8 MB per la traccia attiva, 4 KB per ogni traccia chiusa.

**Prova cieca** su frasi italiane mai viste (Common Voice, CC0), 1000 turni, con parametri fissati prima su un altro insieme:

| | Kalman completo (Joi 6.5) | HRR classica, stessa lettura |
|---|---|---|
| episodi: precisione, richiamo | 0,995, 1,000 | 0,882, 0,970 |
| «ne abbiamo parlato?»: parola detta, mai detta | 100%, 100% | 97,8%, 84,7% |
| fatti con correzioni | 100% | 99,1% |

Una sola traccia, senza neurogenesi, crolla: 0% e 19%.

**Nel browser** (`prove/fumo_memoria65.js`, `.json`, `fumo_memoria.png`):
- 20 turni con gusti, residenza cambiata, «non mi piace più la pizza», episodi, «cosa sai di te?», un sonno e una ricarica della pagina;
- tutte le risposte sono giuste, prima e dopo la ricarica;
- nessun errore JavaScript; scrittura di 3–9 ms per turno.

**Regressione** (`prove/misura64_6.5m*.json`): numeri identici alla 6.4 e alla 6.5 senza memoria:
- sì/no dirette 97,9%, giuste 89,0%; aperte 80%; conversazioni 100%;
- insieme cieco 75,7% e 75,0%;
- l'unica risposta diversa è la scelta casuale in «tu cosa ti piace fare?».

Le domande sulla memoria non intercettano nessuna delle 1302 frasi di prova della 6.4.

**Limiti:**
- un fatto mai scritto si legge con lo stesso rumore dell'HRR classica, per questo le tracce restano poco cariche (circa 36 fatti);
- la radice delle parole è grezza;
- il testo citato di un episodio viene dal registro dei turni, non dalle tracce;
- le domande sulla memoria sono solo in italiano.

## 9. Ablazione degli anelli auto-riferiti

Script: `prove/ablazione65.js`, `prove/analizza_ablazione.py`; dati in `prove/ablazione/`, riassunto in `prove/riassunto_ablazione65.json`.

**Domanda.** Quanto contano gli anelli con cui Joi si riferisce a se stessa?

**Metodo.**
- Si spegne un anello alla volta, riscrivendo una riga del codice, e si confronta il comportamento con Joi intatta.
- Il caso della pagina ha un seme fisso: due prove «base» coincidono in tutte le 120 risposte, quindi ogni differenza viene dall'ablazione.
- Ogni configurazione parte da una Joi appena nata e riceve 120 messaggi in una conversazione: 30 domande sì/no, 30 aperte e 60 frasi libere (Common Voice, frasi mai viste).
- Il controllo non spegne nulla: somma soltanto 1e-6 allo stato del Brain a ogni passo.

| anello spento | risposte diverse (su 120) | primo turno diverso | domande giuste sì/no, aperte | frasi libere con parole in comune / «non ho materiale» |
|---|---|---|---|---|
| nessuno (base, ripetuta) | 0 | — | 73,3%, 80,0% | 40,0% / 36,7% |
| **controllo: disturbo di 1e-6** | **10** (tutte libere) | 81 | 73,3%, 80,0% | 33,3% / 38,3% |
| modello di sé (C-14) | 17 (libere) | 5 | uguali | 35,0% / 35,0% |
| sorpresa (errore di previsione → salienza) | 17 (libere) | 11 | uguali | 41,7% / 36,7% |
| cancello Φ | 16 (libere) | 5 | uguali | 40,0% / 36,7% |
| auto-percezione (secondo passo e valenze) | 16 (libere) | 11 | uguali | 36,7% / 33,3% |
| memoria HRR nel Brain | 19 (libere) | 11 | uguali | 38,3% / 35,0% |
| omeostasi (guadagni, soglia Φ) | 8 (libere) | 43 | uguali | 40,0% / 38,3% |
| continuità d'identità | 0 | — | uguali | uguali |
| sonno | 0 | — | uguali | uguali |
| tutti insieme | 17 (libere) | 5 | uguali | 45,0% / 31,7% |

**Cosa dicono le misure.**
- **Le domande non cambiano mai.** Mondo, dialogo, sì/no e aperte non dipendono dagli anelli su di sé.
- **Gli anelli sono causalmente attivi, ma soltanto nel ramo del recupero.** Lì però anche il disturbo di 1e-6 cambia 10 risposte su 60: il ramo è caotico. Le ablazioni cambiano un po' di più (16–19) e prima (dal turno 5–11, contro l'81 del controllo).
- **Nessuna ablazione peggiora o migliora le risposte in modo misurabile.** La pertinenza grezza (parole in comune) va da 33% a 45%, cioè 20–27 frasi su 60, e lo scarto sta dentro quello del controllo.
- **Continuità d'identità e sonno non hanno effetti nella sessione.**
  - La continuità entra nella scelta del registro solo sotto 0,3, ma resta intorno a 0,97.
  - Il sonno cambia genoma e personalità, ma la personalità non entra nelle risposte di questa prova.
- **L'errore di auto-predizione (`WpredSelf`) non entra in nessun calcolo:** si vede solo nello stato interno. (Per questo `WpredSelf` è stato tolto e sostituito dal sé predittore della sezione 10.)

**Conclusione.** Gli anelli auto-riferiti girano e cambiano lo stato e le scelte di Joi, ma il loro effetto sul comportamento è una deviazione del ramo del recupero non distinguibile dal caos. Joi ha l'auto-riferimento, ma questo non orienta il suo comportamento in modo misurabile.

## 10. Il sé come modello di predizione (al posto di `WpredSelf`)

File: `previsione65.js` (pagina), `gnomon65.js` (gnomon riscritto in JavaScript), `previsione65.py` (l'adattatore sul gnomon vero, per la prova di parità), `vendor/` (la wheel di gnomon-forecast 1.4.0; vedi `vendor/NOTICE.md`), `memoria65.js` (`scriviRisultato`, `valoreRisultato`).

**Prima.** `WpredSelf` era una matrice d × d che prevedeva lo stato successivo del Brain dal precedente. Il suo errore si vedeva solo nella diagnostica e non influenzava nulla (sezione 9). Ora è tolto dal Brain e dal salvataggio.

**Ora, a ogni turno:**
1. **Previsione.** Dopo la risposta, e dopo essersi «sentita parlare», Joi legge il proprio stato: lo stato del Brain, il registro, la lunghezza e la forma della risposta, il tipo di risposta. Con una lettura lineare di questo stato prevede cinque grandezze del messaggio successivo:
   - **esito**: +1 se l'utente approva («sì», «esatto», «grazie»…), −1 se corregge o contesta («no», «non è vero», «non ha senso»…), 0 altrimenti. Si aggiungono le espressioni del dialogo della 6.4 per ogni lingua: correzione (−1), ringraziamento e complimento (+1), anche in inglese, spagnolo, francese, tedesco, portoghese e olandese;
   - **eco**: quota delle parole di contenuto della risposta che l'utente riprende;
   - **coinvolgimento**: log(1 + numero di parole) del messaggio;
   - **sorpresa**: l'errore di previsione dell'ingresso del Brain sul messaggio;
   - **emozione**: la valenza emotiva del messaggio (−1 … +1), letta come la legge il dialogo della 6.4 (`emozione` di `dialogo64.js`): eventi raccontati (gioia +1, tristezza −1) più, in italiano, il lessico emotivo (0,6 · tanh(1,2 · (positive − negative − rabbia))).
2. **Analisi con gnomon.** La previsione va a gnomon-forecast 1.4.0 (Apache-2.0), nella parte che serve riscritta in JavaScript (`gnomon65.js`, vedi sotto).
   - Gnomon registra la previsione nel suo registro a sola aggiunta come esecuzione del fornitore `joi_se`.
   - Sulla stessa richiesta registra anche due suoi riferimenti: ultimo valore e media storica.
3. **Valutazione con i valori reali.** Al messaggio successivo gnomon aggiunge i valori reali (`append_actual`), valuta ogni esecuzione (`evaluate`, errore assoluto) e confronta le tre previsioni sulla stessa origine (`compare`).
4. **Apprendimento nei neuroni.** L'errore aggiorna la lettura lineare con la regola delta normalizzata. Il suo errore medio, in scala 0–1, è il nuovo `predErrSelf` del Brain.
5. **Memoria HRR.** I risultati vanno nella memoria olografica come fatti della relazione `risultato_previsione` (classe «risultato della previsione»), con peso 4 (un fatto raccontato pesa 1):
   - `(previsione:<serie>, vantaggio)`: di quanto il sé sbaglia meno del riferimento di gnomon con l'errore cumulato più basso, in unità della scala della serie;
   - `(stile:<tratto>, accoglienza)`: per registro, lunghezza (breve ≤ 9 parole, media ≤ 12, lunga) e forma (domanda o affermazione). Vale solo per le risposte del ramo di recupero, le uniche in cui lo stile è una scelta;
   - `(ramo:<tipo>, accoglienza)`: per recupero, risposta diretta e conferma.

   Nella traccia attiva il valore è la media dei risultati: l'osservazione vecchia si toglie in modo esatto e si scrive la nuova media. Fra le tracce la lettura è la media pesata con il numero di risultati scritti in ciascuna (`prove/prova_risultati_hrr.js`: su 300 turni, con 65 tracce e 3 sonni, la media letta sbaglia di 0,005–0,027).
6. **Stile.** Fra le frasi già pertinenti, ogni frase candidata vale il prodotto, sui suoi tre tratti, di 1 + 0,3 × l'accoglienza media letta dalla memoria. Contano solo i tratti con almeno 3 risultati.

L'**accoglienza** è una regola scritta a mano, non tarata:
- se c'è una reazione esplicita: esito + 0,3 × emozione (la reazione domina, l'emozione la sfuma);
- altrimenti: 0,6 × emozione, più 0,4 se l'utente riprende parole della risposta (−0,2 se non ne riprende nessuna).

Così «Oggi sono felice, ho superato l'esame» dopo una risposta vale +0,4 anche senza un «sì», e «sono un po' triste e stanca» vale −0,8.

**Gnomon in JavaScript invece che in WebAssembly.** Fino al commit 70b8412 la pagina eseguiva il gnomon vero, in Python, dentro Pyodide (CPython 3.13 in WebAssembly). Ora usa `gnomon65.js`, 13 KB, che riscrive solo ciò che il sé predittore usa:
- i modelli `last_value` e `historical_mean`;
- le metriche (`point_error_metrics`: mae, rmse, bias);
- il registro a sola aggiunta: esecuzioni, valori reali con revisioni, valutazione, confronto.

Le somme sono corrette come in Python: `math.fsum`, `statistics.mean` e `math.hypot` danno il double più vicino al valore esatto, e in JavaScript si ottiene lo stesso con aritmetica razionale esatta (BigInt).

La **prova di parità** (`prove/parita_gnomon65.js`, `.py`, `.json`) passa le stesse sequenze al JavaScript e al gnomon vero (la wheel 1.4.0 nel Python di sistema, tramite `previsione65.py`). Sono 5 semi da 400 turni, con:
- serie mancanti, valori estremi e ripetuti;
- salvataggi e ricaricamenti;
- 40 somme di valori da 1e-16 a 1e15, con cancellazioni.

Su circa 128 000 numeri confrontati le differenze sono **0**: ogni numero è identico bit per bit.

| | Pyodide (prima) | JavaScript (ora) |
|---|---|---|
| peso nella pagina | 6,4 MB | 13 KB |
| avvio | circa 3 s nella pagina | meno di 1 ms |
| tempo per turno | 19 ms per registrare, 15 ms per valutare | 0,24 ms e 0,84 ms |
| memoria | circa 25 MB di WebAssembly | il registro: le ultime 100 previsioni, circa 0,75 MB nel salvataggio |

Il registro tiene le ultime 1500 esecuzioni; i totali cumulati non si perdono. I salvataggi della versione con Pyodide si leggono ancora: il registro SQLite si scarta, ma orologio, storie e totali cumulati si conservano.

**Prove nel browser** (`prove/fumo_previsione65.js`, `.json`, `fumo_previsione.png`):
- 19 turni con approvazioni e correzioni, due messaggi emotivi («oggi sono molto felice, ho superato l'esame»: emozione +1; «sono un po' triste e stanca»: −1), uno in inglese («Thank you so much…»: esito +1 dal lessico inglese), la domanda «come vanno le tue previsioni?», un sonno e una ricarica della pagina;
- ogni previsione è registrata e valutata da gnomon, e i risultati sono nella memoria HRR con peso 4;
- dopo la ricarica il registro e i totali di gnomon ripartono da dove erano;
- `WpredSelf` non c'è più né nel Brain né nel salvataggio; nessun errore JavaScript.

**Prova del ciclo con un utente simulato** (`prove/prova_ciclo_previsione65.js`, `prove/analizza_ciclo.py`; dati della versione attuale in `prove/ciclo_js/`, di quella con Pyodide e l'accoglienza vecchia in `prove/ciclo/`). Sono dati sintetici, non conversazioni vere.
- 160 turni; ogni messaggio è una frase di Common Voice preceduta da una reazione alla risposta precedente.
- L'utente «reattivo» approva le risposte brevi e contesta le lunghe.
- Il caso della pagina ha un seme fisso. Ogni ripetizione usa frasi e semi diversi.

Versione attuale (gnomon in JavaScript, accoglienza con l'emozione):

| | brevi, 2ª metà | lunghe, 2ª metà | accoglienza, 2ª metà | abilità del sé sull'esito (gnomon) |
|---|---|---|---|---|
| ripetizione 0, stile acceso / spento | 42% / 39% | 11% / 14% | 0,23 / 0,22 | +0,19 / +0,17 |
| ripetizione 1, stile acceso / spento | 46% / 40% | 28% / 33% | 0,24 / 0,18 | +0,18 / +0,19 |
| ripetizione 2, stile acceso / spento | 37% / 24% | 26% / 27% | 0,06 / 0,07 | +0,21 / +0,23 |
| **media della differenza (acceso − spento)** | **+7,1 punti** | **−3,0 punti** | **+0,02** | |
| utente casuale (reazioni indipendenti dalla risposta) | | | | **+0,02** |

Versione precedente (gnomon in Pyodide, accoglienza senza emozione):

| | brevi, 2ª metà | lunghe, 2ª metà | accoglienza, 2ª metà | abilità del sé sull'esito (gnomon) |
|---|---|---|---|---|
| ripetizione 0, stile acceso / spento | 43% / 26% | 11% / 13% | 0,17 / 0,11 | +0,20 / +0,18 |
| ripetizione 1, stile acceso / spento | 46% / 42% | 28% / 32% | 0,23 / 0,17 | +0,18 / +0,19 |
| ripetizione 2, stile acceso / spento | 38% / 31% | 19% / 28% | 0,13 / −0,02 | +0,22 / +0,20 |
| **media della differenza (acceso − spento)** | **+9,5 punti** | **−5,1 punti** | **+0,095** | |
| utente casuale (reazioni indipendenti dalla risposta) | | | | **+0,01** |

L'abilità è 1 − MAE(sé) / MAE(riferimento migliore), misurata da gnomon.

**Cosa dicono le misure.**
- **Il sé impara davvero a prevedere.** Sull'esito sbaglia circa il 20% in meno del miglior riferimento di gnomon quando le reazioni dipendono dalla risposta, e quasi nulla in più quando sono casuali (+0,01 / +0,02). Con gnomon in JavaScript l'abilità è la stessa di prima (+0,19 contro +0,20 nella ripetizione 0), come deve essere se i numeri sono identici. Sull'emozione l'abilità è piccola ma positiva (+0,04 … +0,09): le frasi di Common Voice sono quasi tutte neutre (emozione diversa da 0 in 26 messaggi su 159). Su eco e sorpresa l'abilità è vicina a zero. Sul **coinvolgimento** il sé è **peggiore** della media storica (−0,34 … −0,50): non sa prevedere quanto scriverà l'utente.
- **Lo stile si sposta nella direzione giusta in tutte e tre le ripetizioni:** più risposte brevi, meno lunghe, accoglienza più alta. L'effetto però è **piccolo**: circa +10 punti di brevi su 40–50 risposte recuperate per metà conversazione. Con tre ripetizioni è coerente ma non ancora statisticamente solido.
- **Con l'accoglienza nuova l'effetto sullo stile resta nella direzione giusta in tutte e tre le ripetizioni per brevi e lunghe, ma è un po' più piccolo** (+7,1 / −3,0 punti contro +9,5 / −5,1; accoglienza +0,02 contro +0,095). È atteso: l'utente simulato reagisce solo alla lunghezza, mentre l'emozione delle sue frasi non dipende dalla risposta di Joi. Per lui l'emozione è rumore che diluisce il segnale. Servirebbe un utente la cui emozione dipende dalla risposta, o persone vere, per vedere se l'emozione aiuta; non è misurato.
- Il moltiplicatore agisce solo fra le frasi già pertinenti del ramo di recupero, cioè circa un terzo dei turni. Nelle frasi del corpus il registro è quasi sempre «naturale», quindi la leva vera sono lunghezza e forma.

**Regressione** (`prove/misura64_6.5p*.json` con Pyodide, `prove/misura64_6.5j*.json` con gnomon in JavaScript e l'accoglienza nuova; le due versioni danno gli stessi valori):
- tutte le domande sì/no e aperte e le conversazioni della 6.4 danno le stesse risposte di prima, anche nell'insieme cieco;
- l'unica differenza è la scelta casuale in «tu cosa ti piace fare?».

**Limiti:**
- l'accoglienza è una regola scritta a mano (pesi 0,3, 0,6, 0,4, −0,2 scelti, non tarati); il lessico emotivo pesato vale solo per l'italiano, nelle altre lingue contano solo gli eventi raccontati, i ringraziamenti, i complimenti e le correzioni;
- le prove del ciclo usano un utente simulato; con persone vere l'effetto non è misurato;
- la lettura lineare dello stato è un modello molto semplice;
- l'ordine dei turni crea un legame diretto: l'esito di una risposta è letto dal messaggio dopo, che può non riferirsi a quella risposta.

## 11. Joi 6.5.1: il Brain a 512 neuroni

Pagina: `Joi_6_5_1_brain512_corpo_gpl-3.0.html`, prodotta dalla 6.5 con `strumenti/brain651.py`. Tutto il resto della 6.5
è uguale.

**Perché.** La prova di scala (`prove/scala_brain65.js`, `prove/analizza_scala_brain65.py`, risultati in `prove/scala_brain/`)
ha usato frasi di Common Voice 21.0 it (dev, CC0): letture lineari addestrate sulle righe pari, provate alla cieca sulle
righe dispari. Ha mostrato che il Brain della 6.5 (16..40 neuroni dal genoma, ingresso da 16) quasi non conteneva le frasi:
- AUC 0,53–0,56 nel riconoscere dallo stato le parole del messaggio (0,5 = a caso);
- 1–2% delle frasi ripetute riconosciute;
- 4–7 dimensioni usate.

Ingrandirlo così com'era non serviva:
- **ingresso troppo debole:** i pesi d'ingresso avevano varianza 1/m, e la frase spingeva ogni neurone 0,03–0,4 contro circa 1
  della ricorrenza;
- **NaN da 512 neuroni in su:** il predittore dell'ingresso aveva un passo fisso, che diverge quando 0,02·‖s‖² > 2;
- **il modello di sé cancellava la frase:** lo stato tenuto era l'uscita di 25 iterazioni di attenzione sugli stati passati.
  A d = 512, con i primi due difetti corretti, l'AUC era 0,94 prima del modello di sé e 0,66 dopo.

**Cosa cambia** (solo nella classe `Brain`, più l'ingresso e il ripristino):

| | 6.5 | 6.5.1 |
|---|---|---|
| neuroni | 16..40 dal genoma (RUNX2, C1) | 512 per tutti |
| ingresso (`textEmbed`) | 16 | 1024 |
| pesi d'ingresso | varianza 1/m | varianza 1 |
| predittore dell'ingresso | passo fisso 0,02 | NLMS 0,1 / (1 + ‖s‖²) (0,02 per ‖s‖² = 4) |
| punto fisso dell'omeostasi, tolleranza del modello di sé | tarati per 16..40 | × √(d / 28) |
| stato tenuto | uscita del modello di sé | sNew + 0,25 · (uscita − sNew) (opzione B) |

**Scelta delle dimensioni** (correzioni 1 e 2, ingresso 1024, stato prima del modello di sé, insieme cieco):

| d | AUC frase | AUC con 300 frasi | riconoscimento | dimensioni usate | ms per turno | salvataggio |
|---|---|---|---|---|---|---|
| 40 | 0,778 | 0,692 | 100% | 32 | 12 | 2 MB |
| 128 | 0,887 | 0,777 | 100% | 73 | 23 | 7 MB |
| **512** | **0,941** | **0,869** | **100%** | **122** | **91** | **34 MB** |
| 1024 | 0,941 | 0,876 | 100% | 139 | 181 | 79 MB |
| 2048 | 0,938 | 0,897 | 100% | 158 | 433 | 204 MB |

- La qualità satura a 512.
- Con l'ingresso a 4096 si guadagnano 0,01 punti a 2,4 volte il costo; con 256 se ne perdono 0,03.

**Peso del modello di sé** (d = 512, insieme cieco, seme 1):

| g | AUC frase | riconoscimento | convergenza del sé |
|---|---|---|---|
| 0 | 0,906 | 93% | 51% |
| 0,1 | 0,915 | 88% | 80% |
| **0,25** | **0,910** | **83%** | **86%** |
| 0,5 | 0,897 | 70% | 75% |
| 1 (6.5) | 0,664 | 0% | 22% |

g = 0,25 è stato scelto guardando questo insieme. Per questo la conferma è su una conversazione nuova (seme 2), con la pagina
6.5.1 vera:

| | AUC frase | AUC con 300 frasi | riconoscimento | dimensioni usate | ms per passo |
|---|---|---|---|---|---|
| 6.5 (29 neuroni, ingresso 16) | 0,560 | 0,511 | 1% | 4,7 | 2,2 |
| **6.5.1** | **0,892** | **0,751** | **71%** | **100** | 33,8 |

**Prove della pagina 6.5.1:**
- **prova di fumo** (`prove/fumo651.log`): dialogo, domande sul corpo, squat (in piedi, 0,67°), aspetto, biologia, nessun errore;
- **regressione misura64** (`prove/misura64_6.5.1*.json`): con le domande ricostruite dalle risposte salvate della 6.5
  (`prove/domande64*_ricostruite.json`), 0 risposte diverse su 146 sì/no, 30 aperte e 17 turni di conversazione, e 0 su 90
  nell'insieme cieco; l'unica differenza è la frase casuale di «tu cosa ti piace fare?»;
- **migrazione** (`prove/prova_migrazione651.js` → `prova_migrazione651.json`): un salvataggio della 6.5 apre la 6.5.1 con
  il Brain ricreato a 512 neuroni; il nome e i gusti restano; dopo una ricarica il Brain a 512 neuroni è ripristinato.
  Un turno ha richiesto circa 0,8 s, salvataggio compreso.

**Il sé predittore con il Brain grande** (`prove/prova_ciclo_previsione65.js`, 160 turni, 3 ripetizioni, stesse frasi per le
due pagine; `prove/scala_brain/ciclo_se_65_651.json`). Abilità misurata da gnomon (> 0: il sé sbaglia meno del miglior
riferimento):

| | esito | eco | coinvolgimento | sorpresa | emozione |
|---|---|---|---|---|---|
| 6.5, utente reattivo | **+0,247** | +0,072 | −0,537 | **−0,009** | +0,079 |
| 6.5.1, utente reattivo | +0,156 | **+0,116** | −0,692 | −0,188 | **+0,100** |
| 6.5, utente casuale | +0,012 | +0,072 | −0,523 | −0,008 | +0,077 |
| 6.5.1, utente casuale | +0,010 | +0,029 | −0,709 | −0,094 | +0,088 |

- **Peggiora.** Con 512 neuroni la lettura lineare V · x del sé ha circa 530 pesi per serie invece di circa 47 e impara più
  lentamente in 160 turni: l'esito, il coinvolgimento e la sorpresa sono previsti peggio.
- **Sorpresa.** È l'errore del predittore dell'ingresso, che ora lavora su 1024 dimensioni con la NLMS: ha cambiato scala ed
  è meno prevedibile.
- **Migliora un poco:** eco ed emozione.
- **Accoglienza media nella seconda metà:** 0,475 contro 0,505.
- **Rimedio possibile, non ancora fatto:** dare al sé una vista compressa dello stato (per esempio una proiezione fissa a
  32 dimensioni).

**Limiti:**
- **Nessuna memoria dei turni passati.** Lo stato non ricorda i messaggi passati a nessuna dimensione (AUC circa 0,5 per k ≥ 1),
  perché l'omeostasi tiene il guadagno ricorrente vicino al minimo (0,1–0,4). È un difetto separato, non corretto qui.
- **Salvataggio.** Passa da 0,4 a 34 MB per il solo Brain (Win, Wrec, WpredIn, memoria KV da 300 stati); va in IndexedDB.
- **Prove sintetiche.** Le misure usano frasi di Common Voice, non conversazioni di persone vere.

## 12. Joi 6.5.2: il sé con la vista compressa; la rete a impulsi LCN riaddestrata a popolazioni

### Il sé predittore con la vista compressa

- **Cosa cambia.** Il sé predittore (`previsione65.js`) non legge più i 512 numeri dello stato del Brain. Legge k
  combinazioni fisse dello stato: x_i = P_i · s, con P una proiezione casuale a segni ±1/√512 generata da un seme fisso (65201).
  P non si salva: si rigenera uguale a ogni apertura. Le altre caratteristiche restano quelle della 6.5: registro, gruppo,
  lunghezza, forma e termine costante. `J65P.CFG.vista` vale 8; un salvataggio con un'altra vista riparte da zero.
- **Pagina:** `Joi_6_5_2_vista_brain512_corpo_gpl-3.0.html` (sha256 c807df3f…a3bc924522a0be19ebac3), prodotta dalla 6.5.1 con
  `python3 strumenti/se652.py <pagina 6.5.1> <previsione65.js della 6.5.1> joi65/previsione65.js <uscita>`.

**Scelta di k** (`prove/vista/selezione_vista.json`). Stesso ciclo della sezione 11: 160 turni, utente reattivo, ripetizioni
0–2, stesse frasi.

| k | esito | eco | coinvolgimento | sorpresa | emozione |
|---|---|---|---|---|---|
| 512 (6.5.1) | +0,156 | +0,116 | −0,692 | −0,188 | +0,100 |
| 64 | +0,257 | +0,145 | −0,653 | −0,146 | +0,105 |
| 32 | +0,312 | +0,152 | −0,655 | −0,115 | +0,108 |
| 16 | +0,344 | +0,160 | −0,645 | −0,092 | +0,103 |
| **8 (scelto)** | +0,374 | +0,161 | −0,651 | −0,079 | +0,102 |
| 4 | +0,380 | +0,158 | −0,640 | −0,069 | +0,100 |
| 1 (controllo, quasi senza stato) | +0,391 | +0,153 | −0,645 | −0,069 | +0,099 |

- **Più la vista è piccola, meglio va,** fino a k = 1.
- **Lo stato non aggiunge informazione.** In questo ciclo lo stato del Brain non dà al sé informazione utile oltre allo
  stile della risposta. Il guadagno della vista compressa viene dal **togliere rumore**: meno pesi da imparare in 160 turni.
- **Perché k = 8 e non k = 1.** È stato scelto prima della conferma: costa circa 0,02 sull'esito e lascia al sé un po' di
  stato per le situazioni che il ciclo non prova (persone vere, conversazioni lunghe). È una scelta di prudenza, non un
  risultato misurato.

**Conferma cieca** (`prove/vista/conferma_vista.json`): ripetizioni nuove 3–5, guardate solo dopo la scelta di k = 8.

| | esito | eco | coinvolgimento | sorpresa | emozione |
|---|---|---|---|---|---|
| 6.5, reattivo | +0,259 | +0,079 | **−0,627** | −0,091 | +0,103 |
| 6.5.1, reattivo | +0,182 | +0,099 | −0,873 | −0,074 | +0,091 |
| **6.5.2 (k = 8), reattivo** | **+0,359** | **+0,107** | −0,786 | **−0,020** | **+0,112** |
| k = 1, reattivo (controllo) | +0,398 | +0,116 | −0,835 | −0,012 | +0,117 |
| 6.5, casuale | +0,017 | +0,034 | −0,569 | −0,056 | +0,104 |
| 6.5.1, casuale | +0,018 | +0,050 | −0,740 | −0,142 | +0,088 |
| 6.5.2 (k = 8), casuale | +0,020 | +0,064 | −0,688 | −0,047 | +0,113 |

- **Validato contro la 6.5.1:** migliore su tutte e cinque le serie.
- **Contro la 6.5:** migliore su esito (+0,10), eco, sorpresa ed emozione; **peggiore sul coinvolgimento** (−0,79 contro
  −0,63). Il coinvolgimento peggiora anche con k = 1, quindi dipende dalle risposte del Brain a 512 neuroni, non dalla vista.
  In tutte le versioni il coinvolgimento resta previsto peggio della media storica.
- **Utente casuale:** l'esito resta intorno a 0 per tutte, come deve, perché non c'è niente da prevedere.
- **Il controllo k = 1 è ancora un po' meglio di k = 8** sull'esito (+0,04). Lo stato, compresso o no, qui non serve.
- **Accoglienza media nella seconda metà:** uguale tra 6.5.1 e 6.5.2 (0,491). Il sé non cambia le risposte scelte nel ciclo.

**Prove della pagina 6.5.2:**
- **fumo** (`prove/vista/fumo_previsione652.*`): 18 turni; vista salvata k = 8 su d = 512; dopo la ricarica il sé riprende;
  nessun errore;
- **regressione misura64** (`prove/misura64_6.5.2*.json`): risposte identiche alla 6.5.1, normale e cieca (cambia solo l'etichetta).

### La rete a impulsi LCN riaddestrata, con m neuroni per level crossing

- **Cosa si è provato.** La 6.1.2 indicava come limite «100 neuroni e un solo livello di contesto». Qui si prova il primo
  dei due: popolazioni di m neuroni per level crossing, m = 1, 2, 4, cioè 100, 200 e 400 neuroni e 7.944, 15.998 e 31.970
  compartimenti.
- **Rete e regole.** Ogni copia ha un proprio albero TREES (seme diverso) e riceve lo stesso insegnamento. Parametri, regole
  (Oja, glia, Dendrify) e codice sono quelli della pagina: `lcn652/lcn_pop.js` li prende dalla pagina con sostituzioni
  verificate.
- **Addestramento.** Da zero, una frase alla volta come nel browser (la 6.1.2 usava gruppi di 256 frasi in PyTorch), sulle
  prime 20.480 frasi del corpus di addestramento della pagina (`lcn652/addestra.js`).
- **Lettura.** Quella Sage della 6.1.2 (`lcn652/valuta.py`): massima verosimiglianza sulle 1.000 frasi di sviluppo, con
  ridge 1 verso la lettura standard. Con m > 1 la caratteristica è la media sulle copie di log(r + 0,05); il log della media
  e il massimo vanno peggio.
- **Scelta.** Per scegliere senza toccare il test si usa la validazione incrociata a 2 pieghe sullo sviluppo
  (`lcn652/cv_appaiato.py`).
- **Banco validato.** Con lo stato e la lettura salvati nella pagina, il banco riproduce la valutazione della pagina:
  test −1,2933 / 49,78%, standard −1,2971, fit sullo sviluppo −1,2920.

Log-verosimiglianza media per passaggio, validazione incrociata sullo sviluppo (4.705 passaggi). Differenza appaiata
rispetto alla rete della pagina, ± errore standard:

| rete | neuroni vivi | sinapsi > 0,01 | 5.120 frasi | 10.240 | 20.480 | differenza a 20.480 |
|---|---|---|---|---|---|---|
| pagina (6.1.2, 87.624 frasi a gruppi) | 77 | 1.700 | | | −1,3064 | — |
| m = 1 | 76 | 1.500 | −1,3044 | −1,3033 | −1,3062 | +0,0003 ± 0,0025 |
| m = 2 | 152 | 6.079 | −1,3105 | −1,3121 | −1,3069 | −0,0005 ± 0,0027 |
| m = 4 | 304 | 24.325 | −1,3265 | −1,3402 | −1,3284 | **−0,022 ± 0,004** |

- **m = 1 e m = 2: nessuna differenza significativa** dalla rete della pagina (entro un errore standard). Più neuroni per
  level crossing non migliorano la previsione: le copie dello stesso level crossing ricevono lo stesso ingresso e portano
  informazione ridondante.
- **m = 4 è significativamente peggio** (−0,022 ± 0,004 a 20.480 frasi; −0,034 a 10.240). Con 4 volte i neuroni
  presinaptici i dendriti saturano: 1,25 milioni di spike dendritici in 20.480 frasi, contro 2.162 per m = 1. I parametri
  della 6.1.2 (soglie, wbud, glia) sono tarati per 100 neuroni. Una nuova taratura (Optuna e Sage come nella 6.1.2) non è
  stata fatta; con m = 2, meno saturo, il guadagno è comunque nullo.
- **Il limite è il contesto.** Si conferma quello della 6.1.2: un solo livello di contesto, non il numero di neuroni.
  Il tetto della catena di 2° ordine, circa −1,27, resta lontano.
- **Test.** Il test di m = 1 a 20.480 frasi (−1,2831 / 49,6%) è stato guardato una volta, prima di introdurre la scelta
  sullo sviluppo; il suo +0,010 sulla pagina non si ritrova nello sviluppo ed è rumore della divisione. Visto che nessuna rete batte la pagina sullo sviluppo, il test non è stato usato per le altre.
- **La pagina non cambia.** Per la regola «integrare solo se migliora», la LCN della pagina resta quella della 6.1.2.
- **Costo.** m = 2 e m = 4 costano circa 2× e 4× per frase; m = 4 richiede circa 2 h per 20.480 frasi su un core.
- **File:** stati finali, valutazioni, log e confronti appaiati (tutti i punti di controllo) in `lcn652/risultati/`.

## 13. Joi 6.5.3: l'omeostasi (Physiomodel, il sé omeostatico, CTCS-HRRL)

Joi ha un corpo fisiologico vero che vive mentre si parla. I dettagli di costruzione, i rattoppi e
tutte le misure stanno in **`omeostasi/LEGGIMI.md`**; qui il riassunto.

- **Pagina:** `Joi_6_5_3_omeostasi_physiomodel_gpl-3.0.html`, **382,1 MB** (+6,3 rispetto alla
  6.5.2), prodotta dalla 6.5.2 con
  `python3 strumenti/omeostasi653.py <pagina 6.5.2> <cartella del corpo> <uscita>`. Non è nel
  repository. Provata in Chromium headless (`omeostasi/prove/pagina_joi.js`): corpo acceso 29 s dopo
  il caricamento, rapporto fra tempo fisiologico e tempo reale **0,999**, la riga del corpo nel
  pannello di diagnostica, la vista compressa del Brain che arriva al worker a ogni turno, e a «come
  stai?» Joi risponde con la propria fisiologia vera («Ho la pressione alta. Per questo cammino.»).
  Nessun errore di pagina.
- **Il corpo.** Physiomodel 1.0.0 intero (tutti i sistemi d'organi, derivato da HumMod, circa
  85.000 righe di Modelica) esportato come FMU 2.0 di co-simulazione e compilato in WebAssembly
  (10,1 MB, 1,8 MB compressi). Gira in un Web Worker a **tempo reale**: 1 s di pagina = 1 s di
  fisiologia, come chiesto. Costa 2,18 ms di CPU per secondo fisiologico, cioè lo 0,22 % di un
  core; l'anello intero (corpo + sé + agente) il 2,5 %.
- **Validazione del corpo.** Contro la simulazione di riferimento di OpenModelica, dopo un'ora di
  tempo fisiologico: temperatura 310,160625 K contro 310,160594, pH 7,4185434 contro 7,4185331,
  osmolarità 285,974894 contro 285,974896, glucosio 6,177817 contro 6,177805, frequenza cardiaca
  1,158215 Hz contro 1,158214. Sette cifre, senza deriva.
- **Il sé.** Dieci variabili interocettive lette dal bus di Physiomodel (temperatura, glicemia,
  osmolarità, pH, pressione arteriosa, saturazione, lattato muscolare, vescica, liquidi
  extracellulari) più una interna (la stanchezza da sonno, che Physiomodel non ha). Un lettore
  lineare NLMS — la stessa regola di `previsione65.js` — ne prevede il cambiamento a partire da
  [vista compressa dello stato del Brain, scarti di adesso, azione, stanchezza]; la **vista è la
  stessa proiezione casuale fissa a 8 dimensioni del sé predittore** (`prove/parita_vista.js`:
  differenza massima 0 su 8×512 elementi). Dalla previsione il sé fa **allostasi**: sposta i set
  point e i pesi delle pulsioni dentro bande fisiologiche dichiarate. Muove inoltre dieci guadagni
  veri del modello (tono simpatico, baroriflesso, sudorazione, brivido, soglia del sudore,
  adrenalina, renina, aldosterone, cronotropia simpatica e vagale), ognuno fra metà e il doppio del
  valore di riposo e a rampa lenta: è il modo in cui «si predispone».
- **CTCS-HRRL** (riscritto dall'articolo IEEE TNNLS, CC BY 4.0: Net_f, Net_J, residuo HJB, scelta
  per argmin) sceglie fra dieci comportamenti: riposare, dormire, mangiare carboidrati, proteine o
  grassi, bere, camminare, correre, coprirsi, scoprirsi. Ogni comportamento tira le leve vere di
  Physiomodel, a rampa (un gradino su un parametro ammazza il risolutore).
- **Misure dei comportamenti** (mezz'ora ciascuno su un corpo nuovo): mangiare carboidrati porta il
  glucosio da 6,18 a 7,86 mmol/l; camminare porta la frequenza a 1,47 Hz e la saturazione a 0,944;
  correre a 1,79 Hz e 0,909; dormire toglie 1/8 di stanchezza all'ora; coprirsi e scoprirsi si
  vedono sul flusso cutaneo. Tabella intera in `omeostasi/LEGGIMI.md`.
- **CTCS-HRRL contro il caso** (protocollo congelato, `prove/prova_confronto.js`: si addestra, poi
  si congelano reti, set point e pesi e si provano quattro politiche su quattro corpi nuovi
  identici, stesso seme; il corpo è deterministico, fra i bracci cambia solo la politica). Tre
  prove, e il verso del risultato cambia con l'intervallo di decisione:

  | prova | sempre riposo | caso | CTCS-HRRL addestrato | non addestrato |
  |---|---|---|---|---|
  | mondo fermo, decisione 10 s, 6 h + 6 h | **1,136** | 1,343 | 2,184 | 2,225 |
  | mondo in movimento, 10 s, 12 h + 12 h | 2,747 | **2,129** | 2,710 | 2,650 (picco 10,5) |
  | mondo in movimento, **600 s**, 72 h + 72 h | **4,629** | 10,287 (picco 123) | **5,247** (picco 7,3) | 6,439 (picco 55) |

  A dieci secondi di decisione CTCS-HRRL fa peggio del caso; a dieci minuti lo batte di due volte e
  tiene il picco diciassette volte più basso. La diagnosi (`prove/diagnosi_netf.js`, un corpo nuovo
  per comportamento) dice perché: a 10 s la pulsione vera dopo l'azione sta dentro il 7 per mille su
  otto comportamenti su dieci — non c'è niente da misurare — mentre a 600 s il ventaglio è dieci a
  uno e l'agente sceglie giusto. Resta che non batte ancora «stare fermi» (−13 %), e che il pezzo
  debole misurato è Net_f: sbaglia la scala della dinamica di due ordini di grandezza.
  Il mondo fermo è un problema degenere (il corpo a riposo è già al suo equilibrio): da lì la classe
  `Ambiente`, che fa girare la temperatura dell'aria sul giro del giorno e tiene la dieta di fondo al
  20 %.
- **Prove nel browser.** Pagina autonoma da 6,3 MB (`omeostasi/strumenti/pagina_omeostasi.py`),
  provata in Chromium (`omeostasi/prove/pagina.js`): parte in 2,7 s, nessun errore, l'anello gira nel
  worker a 0,999 di tempo reale. E poi la pagina vera, come sopra. Due cose imparate innestando, che
  valgono per chiunque metta roba in questa pagina: i blocchi di dati stanno al 73 % di un file da
  382 MB mentre l'avvio è prima (una `getElementById` durante il parsing torna `null`: `Joi653.avvia`
  aspetta `DOMContentLoaded`), e la catena delle risposte vuole `{atto, testo}` e non una stringa
  (una stringa nuda dà «Cannot read properties of undefined (reading 'charAt')»).
- **Punti aperti:**
  - Net_f sbaglia la scala della dinamica di due ordini di grandezza: è il collo di bottiglia;
  - lo scenario a 72 ore satura (a dieta di fondo 20 % tutti i bracci finiscono disidratati e senza
    sonno): serve una giornata più realistica per misurare meglio;
  - quindici segnali di setup di Physiomodel non hanno lettori: scriverli non fa niente (elenco in
    `omeostasi/LEGGIMI.md`); fra questi `DietIntakeH2O_Rate`, per cui «bere» all'inizio era un
    comportamento nullo;
  - l'esercizio regge fino a circa 40 W di `MotionWatts`: oltre, il metabolismo di Physiomodel
    scappa (a 60 W glicemia 139 mmol/l). I canali sono tagliati lì;
  - `fmi2SetFMUstate` non è affidabile su questo modello: dopo un passo il ripristino dello stesso
    stato può dare `fmi2Error` (l'iterazione degli eventi manda a NaN un sistema non lineare);
    quando riesce, lo stato torna esatto ma la traiettoria che ne segue si separa alla decima cifra;
  - il corpo fisiologico non parla ancora con il corpo MuJoCo: camminare e correre muovono
    Physiomodel, non i 416 muscoli.

## 14. Joi 6.5.4: la pragmatica (il modello Rational Speech Acts)

Il modello RSA del handout di Chris Potts (Frank & Goodman 2012), intero: ascoltatore letterale, parlante con α e
costi, ascoltatore pragmatico, prior sui referenti. Tutto in `rsa/`, raccontato in `rsa/LEGGIMI.md`; la pagina esce dalla
6.5.3 con `strumenti/rsa654.py`.

- **Il handout:** 98 verifiche su 98, due vie di calcolo indipendenti che coincidono a 1e-16; trovate e documentate
  due incoerenze del handout (un arrotondamento a (33), due prior diversi a pagina 12).
- **Il parlante sì/no della 6.4** ora è un gioco RSA vero: 0 scelte diverse su 500 005 credenze; risposte sul mondo
  identiche alla 6.5.3 in 15 domande su 15 sulla pagina vera, e in 4 su 4 nelle altre lingue.
- **Successo comunicativo** (protocollo scritto prima): con un parlante pragmatico l'ascoltatore L1 trova il referente
  nel 75,6 % dei giochi contro il 63,6 % di L0, mai peggio. Coerenza interna, non validazione contro persone.
- **Nella conversazione:** il gioco delle facce, le implicature scalari, i gusti con il loro grado, le spiegazioni delle
  proprie risposte.

## 15. Joi 6.5.5: le conversazioni umane (Hannah-Datasets, addestramento supervisionato in sette lingue)

Joi ha imparato a **scegliere la risposta** a una battuta fra circa 80 000 risposte di conversazioni vere o generate,
in ognuna delle sue sette lingue. È un codificatore doppio addestrato con InfoNCE in numpy (gradienti scritti a mano),
non un generatore di testo. Tutto in `sft/`, raccontato in `sft/LEGGIMI.md`; protocollo e deviazioni in
`sft/PROTOCOLLO.md`; la pagina esce dalla 6.5.4 con `strumenti/sft655.py`.

- **Dati:** Hannah-Datasets (Persona-Chat, SODA, Conversation Chronicles, personalità di Hannah → Joi, anche le
  categorie romantiche) e l'originale allenai/prosocial-dialog (in Hannah i contesti di Prosocial sono corrotti). Esclusi:
  Empathetic Dialogues (CC BY-NC), il set RAG, «scrivimi in inglese». Scritte da persone: 13% delle risposte inglesi,
  26% nelle altre lingue; riviste da persone (Prosocial) 21% / 16%; il resto è sintetico.
- **Sette lingue:** l'inglese è tradotto in locale con OPUS-MT (CTranslate2) in it, es, fr, de, nl, pt; il modello è
  addestrato su tutte insieme, con la stessa divisione per conversazione. Controllo indipendente con la ritraduzione
  (chrF); le battute di Joi sono volte al femminile in it, es, fr, pt.
- **Test, una volta sola** (Recall@1 fra 100 candidate; a caso 0,01): en **0,606**, it 0,474, es 0,478, fr 0,473,
  de 0,478, nl 0,488, pt 0,483; la base di Joi (copertura di parole con IDF) 0,18–0,21. Il test delle lingue tradotte è
  tradotto anch'esso: non è una misura su madrelingua.
- **Cancello di Prosocial:** le prese di distanza da frasi offensive entrano solo se una piccola rete sul vettore di
  contesto giudica la frase problematica (P ≥ 0,3); addestrata anche su richieste innocenti scritte a mano, perché nei dati
  «joke» è quasi sempre offensivo. Verifica a mano (non cieca): offensive con presa di distanza 6–8 su 8 per lingua,
  innocenti con presa di distanza 1–4 su 12.
- **Nella pagina vera:** nessun errore, risposte sul mondo identiche alla 6.5.4; la banca italiana è pronta in meno di
  0,1 s; 25 frasi di prova su 43 cambiano risposta, soprattutto quelle che prima finivano in «I'm reading you in
  English…» o in un saggio dell'enciclopedia. Pagina da 624,9 MB.
- **Difetti noti:** risposte biografiche residue di Persona-Chat, ruoli di SODA, errori di traduzione, nessuna vera
  barzelletta, frasi senza senso spesso sopra la soglia di fiducia.

## 16. Joi 6.5.6: l'ambito psicologico (ascolto e crisi in sette lingue)

Joi ascolta chi racconta una difficoltà, segue il filo per più turni e, se qualcuno parla di suicidio, autolesionismo o
violenza subita, dà prima di tutto i numeri di aiuto del suo paese. **Non è una terapeuta.** Tutto in `psico/`, raccontato
in `psico/LEGGIMI.md`; protocollo e deviazioni in `psico/PROTOCOLLO.md`; la pagina esce dalla 6.5.5 con `psico/strumenti/psi656.py`.

- **Dati:** MentalChat16K (MIT), counsel-chat (MIT dichiarata; il permesso del sito d'origine non è verificabile), CACTUS (GPL, solo i dialoghi).
  Psy-Insight è escluso: la sua parte inglese è copiata da libri sotto copyright. L'inglese è tradotto in locale con OPUS-MT e reso col «tu».
- **Modello:** codificatore doppio con incorporamento proprio, che legge la frase, l'ultima risposta di Joi e le due frasi precedenti;
  teste lineari per il disagio e 27 temi; circa 6000 risposte per lingua.
- **Test, una volta sola** (Recall@1 fra 100 candidate): it 0,356, en **0,523**, es 0,376, fr 0,363, de 0,325, nl 0,349, pt 0,383; la 6.5.5
  sugli stessi dati 0,133–0,216.
- **Disagio in frasi brevi scritte a mano** (cieca): 6–8 prese su 10 per lingua, un falso allarme in tutto.
- **Crisi** (regole scritte a mano). Prima prova indipendente insufficiente (fr 37 e de 39 su 91); regole rifatte; seconda prova su frasi nuove:
  **90–96 su 97** in ogni lingua. Troppo prudenti con chi teme di farsi male cadendo: corretto dopo, quindi tarato e non validato.
- **Nella pagina vera:** nessun errore, risposte sul mondo identiche alla 6.5.5. Pagina da 724,6 MB (494 MB compressa).
  La memoria della seduta non viene salvata.
- **Corretto anche nella 6.5.5:** le maiuscole accentate perse nella banca portoghese («⁇ s vezes» → «Às vezes»).
- **Limiti:** regole non validate da clinici; lingue non inglesi tradotte a macchina, test compreso; stile da testi sintetici («Sembra che…»); i
  numeri di aiuto (controllati il 22/12/2026) vanno ricontrollati a ogni versione.

## 17. Joi 6.5.7: le conoscenze avanzate (MixtureVitae, ConceptNet e SFT in sette lingue)

Joi risponde con frasi di 169.273 articoli di Wikipedia nella lingua originale, capisce i sinonimi con ConceptNet e mostra la fonte. Tutto in
`sapere/`, raccontato in `sapere/LEGGIMI.md`; protocollo e deviazioni in `sapere/PROTOCOLLO.md`; la pagina esce dalla 6.5.6 con `sapere/strumenti/sapere657.py`.

- **Ricerca:** codificatore doppio addestrato (InfoNCE), parole (BM25), titoli e sinonimi di ConceptNet; soglia di fiducia, poi la memoria della 6.0.
- **Prova finale, una volta sola, fra tutti gli articoli:** domanda col titolo 0,933 (BM25 0,865); con un sinonimo **0,420** (senza ConceptNet 0,113).
- **Domande cieche nella pagina:** **145 su 210**, contro 68 della 6.5.6; nessuna lingua peggiora.
- **Dove non funziona:** sulle domande umane di StackExchange il codificatore da solo (0,434) perde contro BM25 (0,520); se l'articolo giusto manca, Joi risponde
  comunque una volta su quattro; le domande con parole comuni restano deboli (54 su 105).
- **Sicurezza:** un cancello separa le domande di sapere dalla conversazione; le domande su dosi mortali ricevono i numeri di aiuto (regole tarate, non validate).
- **Nella pagina vera:** nessun errore, mondo identico alla 6.5.6. 983,5 MB (691 MB compressa), pronta in circa 36 s.

## 18. Joi 6.5.8: fatti precisi, domande di persone vere, emozioni più sfumate

Tutto in `vere/`, raccontato in `vere/LEGGIMI.md`; protocollo e deviazioni in `vere/PROTOCOLLO.md`; la pagina esce dalla 6.5.7 con `vere/strumenti/vere658.py`.

- **Fatti da Wikidata:** nelle domande cieche nella pagina **99 su 105**, contro 42 della 6.5.7. Sulle domande umane di prova (MKQA, Mintaka) risponde a circa 3 su 100, con precisione 70,9%
  (82,1% in validazione, dov'era tarato).
- **Domande umane:** codificatore riaddestrato; sommato a BM25 batte la sola ricerca per parole (0,565 contro 0,520 su StackExchange; 0,876 contro 0,840 su Aya e OASST2).
- **Domande di tutti i giorni:** 40 su 105, contro 39. **Nessun miglioramento.**
- **Risposte di volontari** (Aya, OpenAssistant): solo quando Wikidata e Wikipedia tacciono, segnate «non verificate».
- **Emozioni:** classificatore di 27 emozioni più «neutro»; F1 media 0,44 in inglese e 0,38–0,40 nelle altre lingue (testo tradotto), contro 0,37 e 0,20–0,24 di un elenco di parole.
- **Nella pagina vera:** nessun errore, mondo identico alla 6.5.7, crisi invariate; 816 domande umane: 89 giuste contro 50. 1,10 GB (780 MB compressa).

## 19. Joi 6.5.9: cerca, legge e dice quanto è sicura

Tutto in `lettore/`, raccontato in `lettore/LEGGIMI.md`; protocollo e deviazioni in `lettore/PROTOCOLLO.md`; la pagina esce dalla 6.5.8 con `lettore/strumenti/pagina659.py`.

- **Che cosa fa:** riconosce di che cosa si parla (Wikidata, sette lingue), cerca fra 879.555 brani della Wikipedia inglese con un codificatore addestrato qui, li fa leggere a due reti addestrate qui, sceglie la
  risposta e ne stima la probabilità. Estrae, non genera. Motore scritto in C e compilato in WebAssembly.
- **Domande umane difficili:** P2, mai viste, **214 su 786** contro 21 della 6.5.8; P1 **283 su 816** contro 89; P3, mai viste e tutte diverse, **379 su 1214 contro 105**; P4, mai viste, con lo stesso lettore della versione consegnata, **352 su 1150 contro 88**.
  **Il 90% chiesto non è raggiunto su tutte le domande.**
- **Quando si dice sicura:** P3 (prima versione) 97 su 114, l'85%; P4 30 su 35 lette a mano, l'86% [71–94], 28 su 35 per il conto automatico. **Il 90% non è raggiunto.**
- **Rete sulla salute**, subito dopo le regole di crisi: veleni, sintomi, gas, farmaci e dosi, neonati e gravidanza, animali. Al primo tentativo riconosce 34 frasi vere su 40. Nessun clinico l'ha vista.
- **Mie 210 domande cieche, lette a mano:** 111 giuste contro 99. «Perché» e «come»: 31 su 84.
- **Nella pagina vera:** nessun errore, mondo identico alla 6.5.8, crisi e dosi mortali invariate. 2,14 GB, 3,5–3,8 secondi a risposta su quattro processori, 5–7 GB di memoria con tutte le lingue in uso.

## 20. Joi 6.6: la metacognizione (MAC)

Nove componenti che cercano e leggono dicono ognuno quanto è probabile che la risposta sia giusta; MAC 2.1.0 (file dell'utente, non modificato) confronta le loro stime con com'è andata, corregge chi si crede troppo e dà più peso a chi sbaglia meno in quel genere di domande. Parte da circa 5000 risposte con esito noto e impara quando chi parla con Joi dice «esatto» o «sbagliato». Joi ne parla in sette lingue: «sei sicura?», «dove sbagli di più?».

- **Prova cieca, 900 domande mai usate:** sulla fiducia nessuna differenza dimostrata (Brier 0,1740 contro 0,1757, intervallo [−0,0049; +0,0014]). Dice 32 risposte sbagliate in meno e 8 giuste in meno. Non sa di più.
- **Dove Joi sbaglia più del solito** le correzioni servono: Brier da 0,201 a 0,091 dopo 40 domande (persona simulata, dati di sviluppo).
- Crisi e salute: risposte di aiuto identiche alla 6.5.9.

Tutto il resto, limiti compresi: `metacognizione/LEGGIMI.md`.

## 21. Joi 6.7: le reti allargate e il filo del discorso

- **Brain da 512 a 4096 neuroni:** 1024 «di adesso» più 3072 di memoria, calcolati in WebAssembly. Riconosce una frase di un turno fa con AUC 0,92 (era 0,54) e di due turni fa con 0,79 (era 0,52). Omeostasi e modello di sé restano sui valori della 6.6. Un passo costa 9 ms contro 38, il salvataggio 7 MB contro 34.
- **La memoria del Brain nel dialogo è stata provata e non aiuta** (−0,56 ± 0,27 punti nello scegliere di chi si parla): non è collegata.
- **Filo del discorso:** «Chi è Einstein?» … «Dove è nato?». Una piccola rete capisce a che cosa si riferisce una domanda di seguito, nelle sette lingue. Sul test di ConvMix (28.280 domande) le risposte giuste del modulo dei fatti passano dallo 0,1% al 9,4%, come con la domanda completata da una persona (9,3%), con qualche errore in più. Con tutta la catena, su un campione piccolo (24 domande per sette lingue), dal 4,2% al 28,0%; completata da una persona 37,5%.
- **Rete di contesto** (GRU 128) accanto alla rete a impulsi: prevede il livello successivo della frase nel 57,2% dei casi contro il 49,8%.
- Crisi e salute: risposte di aiuto identiche alla 6.6.

Tutto il resto, limiti compresi: `reti67/LEGGIMI.md`.

## 22. Joi 6.8: la rete del grafo e le domande di seguito

Cartella `grafo68/` (`LEGGIMI.md`, `PROTOCOLLO.md`). Pagina ricavata dalla 6.7, che resta com'è.
- Una piccola rete sceglie, fra le righe delle schede di Wikidata, quella che risponde alla domanda; un'altra sceglie il valore giusto quando sono tanti. Parla solo se è più credibile dei fatti e della lettura.
- Il filo del discorso è riaddestrato su domande di persone in sette lingue e su conversazioni vere (CANARD). «Lì» può essere la risposta appena data: «capitale della Francia?» «Parigi» «quanta gente ci abita?» parla di Parigi.
- Un salvataggio della 6.6 o più vecchio: il Brain nuovo rilegge le conversazioni salvate.
- Prove cieche (protocollo scritto prima): domande di seguito giuste 25,3% → 33,8%; conversazioni vere in inglese (ConvQuestions) 40,4% → 45,0%; domande intere 34,2% → 34,2%, nessun cambiamento; in CANARD la cosa di cui si parla è giusta nel 50,0% dei casi contro il 19,5%.

## 23. Joi 6.9: attenzione, energia e dinamica dell'insieme

Cartella `insieme69/` (`LEGGIMI.md`, `PROTOCOLLO.md`). Pagina ricavata dalla 6.8, che resta com'è.
- Attenzione ed energia erano ferme (1 e 0): ora l'attenzione misura quanto una frase si scosta dall'abituale, l'energia cala con l'attività e torna con riposo e sonno.
- Cinque moduli si influenzano (motore in WebAssembly): ritmi agganciati, uno stato comune che dura, poche dimensioni effettive (circa 10 su 800 contro 103 senza influenza). È una dinamica fra moduli, non una prova di coscienza.
- Lo stato comune tiene aperto l'ascolto quando una frase da sola non basta; «che bella notizia» non si dice più a chi racconta una difficoltà.
- Prove cieche nella pagina definitiva, 257 frasi italiane nuove: sfoghi accolti 71,9% → 95,7%, «che bella notizia» negli sfoghi 23,7% → 1,4%. Altre sei lingue: 88,1% → 96,6%. Crisi, salute e domande di controllo identiche alla 6.8.
- Tre previsioni sbagliate su 18, elencate in `insieme69/LEGGIMI.md`.

## 24. Joi 6.9.1: cenni e ascolto

Cartella `insieme691/` (`LEGGIMI.md`, `PROTOCOLLO.md`). Pagina ricavata dalla 6.9, che resta com'è.
- Un cenno («sì, posso provarci», «boh») dopo uno sfogo non fa più cadere l'ascolto: dopo uno, due, tre cenni Joi ascolta ancora nell'85, 71, 60% dei casi (6.9: 31, 11, 4%).
- Una lettura addestrata decide se una frase resta nell'ascolto, al posto delle soglie scritte a mano: sfoghi isolati 92,5% → 93,9% (6.8: 96,9%), frasi di dolore di persone vere 48,6% → 55,3%.
- Il costo: ascolto a torto nei dialoghi interi 2,8% → 3,1%, subito dopo uno sfogo 9,4% → 12,9%.
- L'aggancio dei ritmi continua a non dare un guadagno misurabile. Crisi, salute e domande di controllo identiche alla 6.9.
- Prova cieca: 8 previsioni su 10 reggono. In `insieme691/persone/` c'è la prova da fare con persone vere.

## 25. Joi 6.9.2: la relazione con chi parla

Cartella `relazione692/` (`LEGGIMI.md`, `PROTOCOLLO.md`). Pagina ricavata dalla 6.9.1, che resta com'è.
- **Chi dice di avere meno di 18 anni** riceve solo amicizia, per regola fissa: 91 frasi su 91 riconosciute, nessun adulto scambiato su 111.
- **Joi dice sempre di essere un programma** e non si dà un'età: domanda riconosciuta nel 91–97% dei casi (prova cieca, sette lingue). Non festeggia dipendenza e isolamento. Nascosto il 4% della banca (età, «sono umana», incontri, ricordi finti, sesso).
- **Affetto:** 34 situazioni con risposte scritte a mano. Su 120 messaggi veri mai letti, risposte adatte dal 48,3% al 65,0% (cieca, un solo giudice). Il primo tentativo non aveva retto (47,5% contro 60% previsto).
- **Ricordi:** ritrova il fatto giusto fra otto nell'89–96% dei casi e salva il 90% dei fatti raccontati. «Dimentica quello che ti ho raccontato» cancella tutte le memorie.
- Ancora aperto: una risposta su tre è fuori tema, e quando si racconta un fatto la risposta viene dalla banca ed è spesso strana.

## 26. Joi 7.0: il grafo di sinergia scrive la risposta

Cartella `sinergia70/` (`LEGGIMI.md`, `PROTOCOLLO.md`). Pagina ricavata dalla 6.9.2, che resta com'è.
- **Il grafo di sinergia dell'autore è collegato direttamente a Joi**, senza nessun modello linguistico: 60 aperture e 44 chiusure scritte a mano in sette lingue, energia per ogni coppia, Z esatto, temperatura tarata. Parla dove prima rispondevano la banca o un'enciclopedia fuori tema.
- **Prova cieca su 160 messaggi veri mai letti** (secondo giro): voto medio da 0,23 a 0,97 su 2, risposte fuori luogo dall'80% al 37%. La soglia di 1,00 fissata prima non è raggiunta. Un terzo delle risposte è un rifiuto onesto («è fuori dalla mia portata»): contandolo la metà, la media è 0,71. Un solo giudice, che ha scritto le frasi.
- **I pollici insegnano** con la regola `contrasto_sfera` del prototipo.
- Ancora aperto: più di una risposta su tre fuori luogo; le frasi sono poche e in una conversazione lunga si ripetono.

## 27. Joi 6.9.4: risposte a tema

Dettagli in `risposte694/LEGGIMI.md`. Parte dalla 6.9.2 con i moduli in C++ della 6.9.3 (`moduli693/LEGGIMI.md`), senza vg.

- **Che cosa fa:** una rete riconosce fra 106 argomenti di che cosa parla ogni frase e che cosa si chiede a Joi; la risposta si compone con frasi scritte a mano in sette lingue. Prende il posto della banca di frasi e delle risposte di ripiego, mai di crisi, salute, relazione, ricordi e promemoria.
- **Prova cieca:** voto medio 0,52 → 1,12 su 2 (+0,61 [0,37; 0,82]); risposte in cui Joi parla come una persona da 28 a 1 su 89; fatti dati per scontati invariati (4 → 5).
- **Frasi sulla famiglia:** non bastano più a far scattare una correzione (35 frasi nuove: 12 → 1 falsi allarmi); per le frasi problematiche davvero ci sono risposte sincere scritte a mano. Corretto dopo la prova cieca.
- **Promemoria:** mai in anticipo, al più 59 secondi dopo.
- **Peso:** circa 108 MB in meno, perché i testi della banca scartati non ci sono più.

## 28. Joi 6.9.5: i due corpi collegati

Il corpo fisico (MuJoCo) e quello fisiologico (Physiomodel) si parlano nei due versi. I muscoli mandano i joule spesi, il ritmo e la postura; cuore, respiro, calore e
zucchero li pagano. Indietro tornano quanto in fretta i muscoli si stancano e recuperano (ossigeno, lattato), il respiro del torace, il colore della pelle, e il
comportamento scelto dal sé, che a scheda aperta diventa un movimento vero. Joi ripete un movimento quante volte le si chiede, in sette lingue, si ferma da sola prima di
cadere e dice come si sente. Energia e fatica dei 416 muscoli sono in C++ (WebAssembly). Lungo la strada sono stati corretti quattro errori della 6.5.3 (pompa muscolare al contrario,
limite di 40 W, respiro che non seguiva lo sforzo, calore e lattato). Misure, limiti e che cosa è tarato e che cosa è validato: `../corpo695/LEGGIMI.md`.

## 29. Joi 6.9.6: le scelte sono una gara (RL-ARD)

Le scelte di Joi non prendono più sempre il punteggio migliore, né tirano a sorte: le alternative corrono verso una soglia, spinte dall'urgenza, dal vantaggio sulle
altre e dalla somma dei valori, e dopo ogni esito i valori si correggono. È il modello RL-ARD di Miletić e altri (2021, eLife 10:e63055, CC BY), riscritto in C++
(WebAssembly) dalle equazioni. Decide l'iniziativa in chat, quale risposta dire fra quelle quasi pari, che cosa fa il corpo e quanto dura la pausa prima di parlare.
Crisi, salute, dosi, minorenni, promemoria e risposte fisse non passano mai dalla gara. Misure, limiti e che cosa è tarato e che cosa è validato:
`../decisione696/LEGGIMI.md`.

```
python3 decisione696/strumenti/pagina696.py <pagina 6.9.5> <uscita>      # modulo già compilato in decisione696/dati/; per rifarlo: strumenti/compila.sh (serve emsdk)
```

## 30. Joi 6.9.7: si muove da sola, vede, a 100 Hz

Fra il sé e i muscoli c'è uno strato nuovo, il controllo motorio predittivo (PMC). Il sé ha un bisogno in più, muoversi. Quando cresce, il PMC immagina 192 movimenti, una
rete neurale addestrata sul corpo simulato prevede per ognuno caduta, energia, fatica e precisione, contando anche il ritorno in piedi, e vince quello che toglie più bisogno
con meno rischio. Il piano (passi, baricentro, posa, forze sotto i piedi) si rifà ogni 10 ms e va al CMC, che come prima sceglie quali dei 416 muscoli attivare. Joi cammina
per la stanza fino alle cose che la incuriosiscono.

I due occhi guardano la stanza disegnata, mai una fotocamera: pupilla, messa a fuoco, coni e bastoncelli, adattamento al buio, profondità dalla differenza fra i due occhi,
saccadi, palpebre. La mappa della corteccia visiva entra nei 1024 neuroni del Brain; chi le chiede che cosa vede riceve ciò che ha visto davvero, in sette lingue.

Il motore del corpo è stato ricompilato (ottimizzazione su tutto il programma, istruzioni SIMD più veloci se il browser le ha) per reggere 100 cicli di comando al secondo.
Misure, limiti e che cosa è tarato e che cosa è validato: `../movimento697/LEGGIMI.md` e `../occhi697/LEGGIMI.md`.

```
python3 movimento697/strumenti/pagina697.py <pagina 6.9.6> <uscita>      # motori, occhi e reti già compilati nel repository
```

## 31. Joi 6.9.8: ogni terreno, e rialzarsi dopo una caduta

Il pavimento piatto diventa un suolo qualunque: una quota e un materiale per ogni punto, letti dalla fisica, dal controllo motorio e dalla pagina. Joi appoggia ogni piede
con l'inclinazione che trova, cerca un posto senza spigoli, sceglie da dove passare e, prima di camminare, prova nella mente i prossimi sei passi in una copia esatta della sua fisica:
se cadrebbe cambia dove, quando e come mette i piedi.

Dopo una caduta si lascia andare finché è ferma, poi pensa: prova a mente, una tappa alla volta, come girarsi, mettersi a quattro zampe, in ginocchio e in piedi, tiene ciò che riesce e torna
indietro quando non riesce. Trovato il modo, lo fa. Se il computer ha più processori, altri Web Worker cercano con lei. Ci vogliono minuti, non secondi.
In piano, senza terreno, il cammino resta quello della 6.9.7. Misure, limiti e difetti trovati: `../terreno698/LEGGIMI.md`.

```
python3 terreno698/strumenti/pagina698.py <pagina 6.9.6> <uscita>        # parte dalla 6.9.6, come la 6.9.7
```

## Ricostruire

```
# 1) MuJoCo e il motore in WebAssembly (Emscripten)
(cd motore_c && EMSDK=/percorso/emsdk ./compila_wasm.sh && EMSDK=/percorso/emsdk ./compila_wasm_pagina.sh)
# 2) corpo del test cieco (joi_cmc.mjb, parametri, episodi) e skin per la pagina
python strumenti/esporta_motore_c.py corpo/joi_corpo.xml motore_c/dati
python strumenti/esporta_pagina_corpo.py motore_c/dati/joi_cmc.mjb /tmp/pagina_corpo
# 3) la pagina unica
python3 strumenti/assemble65.py Joi_6_4_mondo_dialogo_sonno_gpl-3.0.html . /tmp/pagina_corpo Joi_6_5_corpo_aspetto_movimento_gpl-3.0.html
# 4) Joi 6.5.1: il Brain a 512 neuroni
python3 strumenti/brain651.py Joi_6_5_corpo_aspetto_movimento_gpl-3.0.html Joi_6_5_1_brain512_corpo_gpl-3.0.html
# 5) Joi 6.5.2: il sé con la vista compressa (previsione65.js della 6.5.1: git show d68d971:joi_matrix/joi65/previsione65.js)
python3 strumenti/se652.py Joi_6_5_1_brain512_corpo_gpl-3.0.html previsione65_6_5_1.js joi65/previsione65.js Joi_6_5_2_vista_brain512_corpo_gpl-3.0.html
# 6) Joi 6.5.3: l'omeostasi. Prima il corpo (OpenModelica + Emscripten), poi l'innesto.
(cd omeostasi && EMSDK=/percorso/emsdk strumenti/prepara_librerie.sh && EMSDK=/percorso/emsdk strumenti/costruisci_corpo.sh)
python3 strumenti/omeostasi653.py Joi_6_5_2_vista_brain512_corpo_gpl-3.0.html /percorso/del/corpo Joi_6_5_3_omeostasi_gpl-3.0.html
# 7) Joi 6.5.4: la pragmatica (RSA)
python3 strumenti/rsa654.py Joi_6_5_3_omeostasi_physiomodel_gpl-3.0.html Joi_6_5_4_pragmatica_rsa_gpl-3.0.html
# 8) Joi 6.5.5: le conversazioni (dati, traduzione, addestramento ed esportazione: sft/LEGGIMI.md, «Riprodurre»)
python3 strumenti/sft655.py Joi_6_5_4_pragmatica_rsa_gpl-3.0.html /percorso/esportato Joi_6_5_5_conversazioni_sft_gpl-3.0.html
# 9) Joi 6.5.6: l'ambito psicologico (psico/LEGGIMI.md, «Rifare tutto»)
python3 psico/strumenti/psi656.py Joi_6_5_5_conversazioni_sft_gpl-3.0.html /percorso/psico/esportato Joi_6_5_6_psicologia_gpl-3.0.html
# 10) Joi 6.5.7: le conoscenze avanzate (sapere/LEGGIMI.md, «Rifare tutto»)
python3 sapere/strumenti/sapere657.py Joi_6_5_6_psicologia_gpl-3.0.html /percorso/vitae/esportato Joi_6_5_7_conoscenze_mixturevitae_conceptnet_gpl-3.0.html
# 11) Joi 6.5.8: fatti, domande umane, emozioni (vere/LEGGIMI.md, «Rifare tutto»)
python3 vere/strumenti/vere658.py Joi_6_5_7_conoscenze_mixturevitae_conceptnet_gpl-3.0.html /percorso/vere/esportato Joi_6_5_8_domande_vere_fatti_emozioni_gpl-3.0.html /percorso/vere/sapere658
# 12) Joi 6.5.9: trovatore, lettori, fiducia (lettore/LEGGIMI.md, «Rifare tutto»)
python3 lettore/strumenti/pagina659.py Joi_6_5_8_domande_vere_fatti_emozioni_gpl-3.0.html Joi_6_5_9_lettura_onesta_gpl-3.0.html /percorso/v659/pagina /percorso/v659
# 13) Joi 6.6: la metacognizione (metacognizione/LEGGIMI.md, «Rifare tutto»)
python3 metacognizione/strumenti/pagina660.py Joi_6_5_9_lettura_onesta_gpl-3.0.html Joi_6_6_metacognizione_gpl-3.0.html metacognizione/dati/esperienza.bin.gz
# 14) Joi 6.7: Brain a 4096 neuroni, rete di contesto, filo del discorso (reti67/LEGGIMI.md, «Rifare tutto»)
python3 reti67/strumenti/pagina670.py Joi_6_6_metacognizione_gpl-3.0.html Joi_6_7_brain4096_filo_del_discorso_gpl-3.0.html reti67/dati/filo670.bin.gz
# 15) Joi 6.8: rete del grafo, filo riaddestrato, ripasso del Brain (grafo68/LEGGIMI.md, «Rifare tutto»)
python3 grafo68/strumenti/pagina680.py Joi_6_7_brain4096_filo_del_discorso_gpl-3.0.html Joi_6_8_grafo_dei_fatti_gpl-3.0.html
# 16) Joi 6.9: attenzione, energia, dinamica dell'insieme (insieme69/LEGGIMI.md, «Rifare tutto»)
python3 insieme69/strumenti/pagina690.py Joi_6_8_grafo_dei_fatti_gpl-3.0.html Joi_6_9_dinamica_dei_moduli_gpl-3.0.html
# 17) Joi 6.9.1: cenni e ascolto (insieme691/LEGGIMI.md, «Rifare tutto»)
python3 insieme691/strumenti/pagina691.py Joi_6_9_dinamica_dei_moduli_gpl-3.0.html Joi_6_9_1_cenni_e_ascolto_gpl-3.0.html
# 18) Joi 6.9.2: la relazione con chi parla (relazione692/LEGGIMI.md, «Rifare tutto»)
python3 relazione692/strumenti/pagina692.py Joi_6_9_1_cenni_e_ascolto_gpl-3.0.html Joi_6_9_2_relazione_gpl-3.0.html
# Joi 7.0: il grafo di sinergia
python3 sinergia70/strumenti/pagina700.py Joi_6_9_2_relazione_gpl-3.0.html Joi_7_0_sinergia_gpl-3.0.html
# Joi 6.9.4: risposte a tema, dalla 6.9.2 (risposte694/LEGGIMI.md, «Ricostruire»)
python3 risposte694/strumenti/pagina694.py Joi_6_9_2_relazione_gpl-3.0.html Joi_6_9_4_risposte_gpl-3.0.html <cartella con modulo, rete e banca>
```

## Licenze

- Joi è GPL-3.0.
- MuJoCo e MyoSuite (MyoBody) sono Apache-2.0, compatibile con la GPL-3.0.
- La forma del corpo viene da MakeHuman/MPFB2 (CC0).
- Gli spettri dell'emoglobina vengono da Prahl (uso libero con citazione).
- Le fonti dei parametri biologici sono in `biologia/risultati/fonti.csv`.
- `gnomon65.js` è un'opera derivata da gnomon-forecast 1.4.0 (Apache-2.0, compatibile con la GPL-3.0); la wheel originale serve solo alla prova di parità. Dettagli in `vendor/NOTICE.md`.
- Physiomodel 1.0.0 sta sotto «Physiomodel License 1.0», che è la GPL-3.0 per chiunque non sia un partner commerciale dell'autore; Physiolibrary 2.3.2 sotto BSD 3-Clause; OpenModelica sotto OSMC-PL o GPL-3.0 a scelta; Emscripten sotto MIT/NCSA.
- `omeostasi/js/ctcs_hrrl.js` è una riscrittura dell'algoritmo dell'articolo CTCS-HRRL (IEEE TNNLS, CC BY 4.0), non del suo codice.
- Dati delle conversazioni (6.5.5), opere derivate (selezione, «Hannah» → «Joi», traduzione, filtri): Hannah-Datasets
  (CC BY 4.0), Persona-Chat (MIT), SODA (CC BY 4.0), Conversation Chronicles (CC BY 4.0), ProsocialDialog (CC BY 4.0);
  traduzioni con i modelli OPUS-MT dell'Università di Helsinki (CC BY 4.0) eseguiti con CTranslate2 (MIT, solo come
  strumento). Attribuzioni anche nella pagina, in testa a `sft655.js`. Empathetic Dialogues (CC BY-NC 4.0) è esclusa.
- Dati dell'ambito psicologico (6.5.6), opere derivate (selezione, filtri, traduzione): CACTUS (GPL), MentalChat16K (MIT), counsel-chat
  (MIT dichiarata), traduzioni OPUS-MT (CC BY 4.0). Psy-Insight ed ESConv sono esclusi.
- Dati delle conoscenze avanzate (6.5.7), opere derivate (selezione, abbreviazione): Wikipedia (CC BY-SA 4.0 e 3.0) da MixtureVitae-v1, `wikimedia/wikipedia` e
  `legacy-datasets/wikipedia`; ConceptNet 5.7 (CC BY-SA 4.0); Stack Exchange (CC BY-SA, solo addestramento); traduzioni OPUS-MT (CC BY 4.0). Fonte e
  licenza compaiono sotto ogni risposta. La CC BY-SA 4.0 è compatibile a senso unico con la GPL-3.0.
- Dati della 6.5.8, opere derivate (selezione, abbreviazione, traduzione): Wikidata (CC0), Aya Dataset e OASST2 (Apache 2.0), GoEmotions (Apache 2.0, solo addestramento e prova), Mintaka
  (CC BY 4.0) e MKQA (CC BY-SA 3.0), questi due solo per addestramento e prova; traduzioni OPUS-MT (CC BY 4.0).
- Dati e modelli della 6.5.9: Wikipedia (CC BY-SA 4.0), Wikidata (CC0), Multilingual-MiniLM (MIT), XLM-RoBERTa base addestrato su SQuAD 2.0 da deepset (MIT), SQuAD 2.0 (CC BY-SA 4.0), Mintaka (CC BY 4.0) e MKQA
  (CC BY-SA 3.0), Aya Dataset (Apache 2.0), Natural Questions Open di Google (CC BY-SA 3.0; solo la parte di validazione, per tarare la fiducia dei fatti e per la prova P4; quella di addestramento è esclusa, perché MKQA viene da lì).
- `metacognizione/js/mac2.js` (6.6): MAC 2.1.0, fornito dall'utente senza licenza dichiarata nel file; distribuito con il progetto sotto GPL-3.0. Esperienza di partenza: solo numeri ricavati da Mintaka (CC BY 4.0), MKQA e Natural Questions Open (CC BY-SA 3.0).
- Filo del discorso (6.7): nella pagina ci sono solo i pesi, addestrati su ConvMix di Christmann, Saha Roy e Weikum (CC BY 4.0; selezionato, tradotto con OPUS-MT, CC BY 4.0), MKQA (CC BY-SA 3.0), Mintaka (CC BY 4.0), Hannah-Datasets (CC BY 4.0) e dialoghi costruiti da Wikidata (CC0).
- Rete del grafo e filo riaddestrato (6.8): nella pagina ci sono solo i pesi, addestrati su ConvMix (CC BY 4.0), MKQA (CC BY-SA 3.0), Mintaka (CC BY 4.0), CANARD di Elgohary, Peskov e Boyd-Graber (2019, CC BY-SA 4.0) e dialoghi costruiti da Wikidata (CC0).
- Letture dei moduli (6.9): nella pagina ci sono solo i pesi, addestrati su Persona-Chat (MIT), CACTUS (GPL), ConvMix (CC BY 4.0), counsel-chat e MentalChat16K (MIT), Mintaka (CC BY 4.0) e sulle conversazioni della 6.5.5; traduzioni OPUS-MT (CC BY 4.0).
- Letture dei cenni e dell'ascolto (6.9.1): nella pagina ci sono solo i pesi, addestrati sulle stesse fonti della 6.9 più GoEmotions (Apache 2.0) e MASSIVE di Amazon (CC BY 4.0); traduzioni OPUS-MT (CC BY 4.0). LanguageTool (LGPL 2.1) è servito solo come strumento di controllo e non è distribuito.
- Relazione (6.9.2): nella pagina ci sono solo i pesi e le risposte scritte a mano. Addestramento e prove su R-U-A-Robot (MIT), Multi-Session Chat (MIT), INTIMA (CC BY 4.0), ai-girlfriend-chat-dataset (MIT), Hannah-Datasets (CC BY 4.0) e MASSIVE (CC BY 4.0); CompanionSafe (MIT) solo per cercare risposte dannose; traduzioni OPUS-MT (CC BY 4.0).
- Grafo di sinergia (7.0): nella pagina ci sono solo i pesi e le frasi scritte a mano. Etichette e prove su WildChat (Allen AI, ODC-BY 1.0), Multi-Session Chat (MIT), INTIMA (CC BY 4.0), ai-girlfriend-chat-dataset (MIT), MKQA (CC BY-SA 3.0); traduzioni OPUS-MT (CC BY 4.0).
- Risposte a tema (6.9.4): nella pagina ci sono solo i pesi e le frasi scritte a mano. Addestramento su Persona-Chat (MIT), SODA, Conversation Chronicles, ProsocialDialog e Hannah-Datasets (CC BY 4.0), Mintaka (CC BY 4.0) e MKQA (CC BY-SA 3.0); prove su Multi-Session Chat (MIT); traduzioni OPUS-MT (CC BY 4.0). Emscripten (MIT), parti di musl (MIT) e libc++ (Apache 2.0 con eccezione LLVM) nel modulo compilato.
- Movimento e occhi (6.9.7): codice scritto per Joi (GPL-3.0); le reti hanno imparato solo da movimenti e stanze simulati qui, senza dati di persone. MuJoCo (Apache-2.0), Emscripten e musl (MIT), libc++ (Apache 2.0 con eccezione LLVM). Le misure umane di confronto vengono da articoli citati; la regressione di Winn è trascritta dal pacchetto R `CVD` (GPL-3).
- Terreni e rialzarsi (6.9.8): codice scritto per Joi (GPL-3.0). Le idee vengono da articoli, non dal loro codice: predictive sampling (Howell e altri 2022) e Go-Explore (Ecoffet e altri 2021). La modifica a MuJoCo (Apache-2.0) è in `motore_c/mujoco_joi.patch`.
- Le licenze della parte 6.4 restano quelle del README della 6.4.
