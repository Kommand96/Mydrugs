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

# Deviazioni e scelte fatte dopo (23/12/2026)
Tutto ciò che segue è stato deciso guardando solo la validazione, le domande di sviluppo o i testi della banca. La prova M1–M3 e M5 è stata
calcolata una volta sola, alla fine.
1. **Copertura non del tutto cieca.** Prima di allargare il filtro degli articoli ho guardato se gli argomenti delle domande cieche (M4)
   erano nella banca italiana e spagnola. Le regole nuove sono generali (termini molto collegati in ConceptNet, voce estesa), ma chi legge M4
   deve sapere che la copertura è stata vista. Le risposte alle domande cieche no.
2. **Voci di base fuori da MixtureVitae.** MixtureVitae contiene solo una parte di Wikipedia, soprattutto in inglese. Le voci mancanti con titolo in ConceptNet
   vengono da `wikimedia/wikipedia` 20231101 (sette lingue) e da `legacy-datasets/wikipedia` 20220301.en, perché nella prima mancano «Water», «Heart», «Tornado». CC BY-SA 3.0, che ammette la 4.0.
3. **StackExchange letto in parte:** le prime circa 200.000 righe di ognuna delle quattro parti (81.443 domande adatte, 24.000 scelte); 10.000 tradotte per lingua.
4. **24 domande di sviluppo per lingua** (`prove/sviluppo.json`), scritte a mano dopo il protocollo e diverse da quelle cieche, per tarare i pesi e la soglia.
5. **Riaddestramenti.** Modello rifatto più volte guardando la validazione: parole con cui si chiede escluse dai concetti, domande senza titolo, fino a tre sinonimi per articolo, banca corretta.
6. **Soglia di fiducia.** Massimizza giuste − metà delle sbagliate, perché sotto la soglia risponde la memoria della 6.0, che nella prova cieca ne indovina 68 su 210.
7. **Regole della ricerca scelte sulle domande di sviluppo:** forme base di ConceptNet, peso delle parole specifiche, omonimi con l'ambito tra parentesi, sigle, scelta delle frasi.
8. **Precedenza.** Le domande sì/no restano al mondo della 6.4; le domande aperte su un argomento nominato vanno all'articolo.
