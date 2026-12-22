# Joi 6.5.7 — protocollo (scritto il 22/12/2026, prima di addestrare)

**Richiesta:** «integrazione di mixturevitae per le conoscenze avanzate e sft training e concept net per la comprensione, sempre tenendo
conto di tutte le lingue di Joi». Lingue: it, en, es, fr, de, nl, pt.

## Fonti ammesse
| fonte | parte | licenza | uso |
|---|---|---|---|
| MixtureVitae-v1 | `wiki/multi-wiki-*`, `wiki/wiki-1..5`: Wikipedia in lingua originale | CC BY-SA 4.0 (compatibile a senso unico con GPL-3.0) | banca delle conoscenze, coppie di addestramento |
| MixtureVitae-v1 | `stackexchange/*`: domande e risposte scritte da persone | CC BY-SA 2.5/3.0/4.0 (le versioni precedenti ammettono la successiva, quindi 4.0 → GPL-3.0) | coppie SFT; il testo non entra nella pagina |
| ConceptNet 5.7 | sinonimi, forme, ambiti | CC BY-SA 4.0 e CC BY 4.0 | comprensione |

**Escluse:** `fineweb`, `nemo_maga` (testi web, diritti non accertabili); `glaiveai-reasoning` (generato con un modello Llama, licenza con vincoli
aggiuntivi); `nemo_science_math` (manca la domanda); `wiki-0` (traduzioni automatiche scadenti); brevetti, sentenze, codice, matematica
generata (non servono a rispondere a domande); MixtureVitae2 (licenza «other»).

## Che cosa si costruisce
1. **Banca:** articoli su argomenti avanzati nella lingua originale, scelti con gli ambiti di ConceptNet; testo di Wikipedia abbreviato, mai riscritto.
2. **Comprensione con ConceptNet:** ogni parola porta con sé i suoi concetti (perni inglesi condivisi dalle sette lingue) e il suo ambito. Servono
   all'addestramento e all'allargamento della ricerca con i sinonimi. In più: «come si dice…», sinonimi e contrari.
3. **SFT:** codificatore doppio domanda → testo (InfoNCE), addestrato su coppie supervisionate: domande native ricavate da titoli e sezioni di
   Wikipedia, e domande umane di StackExchange con la loro risposta, tradotte in locale con OPUS-MT.
4. **Risposta:** frasi scelte dall'articolo trovato. Sotto una soglia di fiducia Joi usa la memoria che aveva già.

## Divisione
SHA-1 del concetto (titolo inglese o proprio) modulo 100: < 8 prova, < 16 validazione, il resto addestramento. Gli articoli di prova restano nella
banca (vanno trovati) ma le loro domande non si vedono in addestramento. I sinonimi usati nelle domande di prova non compaiono in addestramento.

## Misure (una volta sola, alla fine)
- **M1** Trovare l'articolo giusto fra **tutti** quelli della banca, domanda col titolo: Recall@1 e @5.
- **M2** Come M1, ma la domanda usa un sinonimo di ConceptNet mai visto al posto del titolo: è la misura della comprensione.
- **M3** Domande umane di StackExchange: la risposta giusta fra 100, Recall@1 (tradotte, tranne in inglese).
- **Confronti:** BM25 sulle parole; BM25 con sinonimi; codificatore senza ConceptNet (stesso addestramento); sistema completo.
- **M4** Nella pagina vera: 30 domande avanzate per lingua scritte a mano con la risposta attesa, prima di vedere le uscite; 6.5.6 contro 6.5.7.
- **M5** Astensione: domande senza articolo in banca; quante ricevono comunque una risposta dal nuovo modulo.
- **Regressione:** mondo, crisi, ascolto e conversazione come nella 6.5.6.

## Decisioni prese in anticipo
- ConceptNet resta nel codificatore solo se migliora M2 sulla **validazione**; altrimenti resta solo dove aiuta, e si dice.
- Il nuovo modulo va davanti alla memoria vecchia solo se M4 non peggiora in nessuna lingua.
