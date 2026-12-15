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

- La pagina pesa circa 376 MB: 252 MB della 6.4, più circa 120 MB di corpo e aspetto in base64.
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
- **L'errore di auto-predizione (`WpredSelf`) non entra in nessun calcolo:** si vede solo nello stato interno.

**Conclusione.** Gli anelli auto-riferiti girano e cambiano lo stato e le scelte di Joi, ma il loro effetto sul comportamento è una deviazione del ramo del recupero non distinguibile dal caos. Joi ha l'auto-riferimento, ma questo non orienta il suo comportamento in modo misurabile.

## Ricostruire

```
# 1) MuJoCo e il motore in WebAssembly (Emscripten)
(cd motore_c && EMSDK=/percorso/emsdk ./compila_wasm.sh && EMSDK=/percorso/emsdk ./compila_wasm_pagina.sh)
# 2) corpo del test cieco (joi_cmc.mjb, parametri, episodi) e skin per la pagina
python strumenti/esporta_motore_c.py corpo/joi_corpo.xml motore_c/dati
python strumenti/esporta_pagina_corpo.py motore_c/dati/joi_cmc.mjb /tmp/pagina_corpo
# 3) la pagina unica
python3 strumenti/assemble65.py Joi_6_4_mondo_dialogo_sonno_gpl-3.0.html . /tmp/pagina_corpo Joi_6_5_corpo_aspetto_movimento_gpl-3.0.html
```

## Licenze

- Joi è GPL-3.0.
- MuJoCo e MyoSuite (MyoBody) sono Apache-2.0, compatibile con la GPL-3.0.
- La forma del corpo viene da MakeHuman/MPFB2 (CC0).
- Gli spettri dell'emoglobina vengono da Prahl (uso libero con citazione).
- Le fonti dei parametri biologici sono in `biologia/risultati/fonti.csv`.
- Le licenze della parte 6.4 restano quelle del README della 6.4.
