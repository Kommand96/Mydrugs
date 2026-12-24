# Joi 6.5.8 — protocollo (scritto il 23/12/2026, prima di costruire e addestrare)

**Richiesta:** «procedi con tutti e tre gli ambiti elencati con i relativi dataset»: domande di persone vere, fatti precisi, emozioni sfumate. Lingue: it, en, es, fr, de, nl, pt.

## Fonti ammesse
| fonte | licenza | uso |
|---|---|---|
| Aya Dataset (Cohere Labs) | Apache 2.0 | domande e risposte scritte da persone nelle sette lingue |
| OASST2 (OpenAssistant) | Apache 2.0 | domande e risposte scritte da persone; nl quasi assente |
| Mintaka (Amazon) | CC BY 4.0 | domande su fatti, tradotte da persone (manca nl) |
| MKQA (Apple) | CC BY-SA 3.0 secondo gli autori (la scheda su Hugging Face dice CC BY 3.0) | domande cercate davvero su Google, tradotte da persone in tutte e sette le lingue |
| Wikidata, dalle tabelle `permutans/wikidata-*` | CC0 | fatti, nomi e altri nomi |
| GoEmotions (Google) | Apache 2.0 | 27 emozioni, commenti inglesi, tradotti in locale con OPUS-MT (CC BY 4.0) |

Apache 2.0, CC BY 4.0, CC BY-SA 4.0 (e 3.0, che ammette la 4.0) e CC0 sono compatibili con la GPL-3.0.

## Che cosa si costruisce
1. **Fatti:** tabella di fatti di Wikidata per le entità presenti in tutte e sette le Wikipedia o nella banca della 6.5.7 (scelta fatta senza guardare le domande).
   Una domanda diventa (entità, proprietà); un classificatore addestrato riconosce la proprietà. Se l'una o l'altra manca, non si risponde.
2. **Domande vere:** (a) il codificatore della 6.5.7 riaddestrato anche su domande umane di MKQA, Mintaka, Aya e OASST2; (b) banca di risposte scritte da persone (Aya, OASST2), usata solo se la domanda è molto vicina.
3. **Emozioni:** classificatore delle 27 emozioni più «neutro» in sette lingue; Joi nomina l'emozione quando è sicura. Le crisi restano prima di tutto.

## Divisione
- MKQA e OASST2/Aya: SHA-1 della domanda (inglese per MKQA) modulo 100: < 10 prova, < 20 validazione, il resto addestramento. Mintaka e GoEmotions: le parti degli autori.
- Le stesse domande in lingue diverse stanno nella stessa parte.

## Misure
- **V1, fatti:** domande di prova di MKQA (risposta entità, data, numero) e di Mintaka nella pagina vera, 6.5.7 contro 6.5.8, stesso campione per tutte le lingue. Giusta se il testo contiene la risposta o un suo altro nome. Si riportano anche le risposte sbagliate del modulo dei fatti.
- **V2, domande cieche:** 30 per lingua (`prove/cieche.json`: 15 fatti, 15 domande di tutti i giorni) scritte prima di costruire; 6.5.7 contro 6.5.8.
- **V3, recupero su domande umane:** quelle della 6.5.7 (StackExchange, la giusta fra 100) e quelle nuove di prova: BM25, codificatore 6.5.7, codificatore nuovo, **somma dei due** (mai misurata prima).
- **V4, emozioni:** F1 media sulle 28 classi sulla prova di GoEmotions, in inglese (nativo) e nelle traduzioni; confronto con la classe più frequente e con un elenco di parole. Le traduzioni non dicono come va su testo nativo.
- **Regressione:** mondo, crisi (tutte le prove), dosi mortali, e le 210 domande cieche della 6.5.7 (già viste: solo per controllare che non peggiori).

## Decisioni prese in anticipo
- Il codificatore nuovo sostituisce il vecchio solo se sulla **validazione** migliora le domande umane senza perdere più di 1 punto su titolo e sinonimo.
- Il modulo dei fatti risponde solo se sulla validazione la precisione supera l'80%.
- La banca di risposte umane entra solo se non peggiora le domande di sviluppo della 6.5.7.
- L'emozione viene nominata solo per le classi con precisione di validazione di almeno il 60%.
- La prova si calcola una volta sola, alla fine.

## Deviazioni dal protocollo (scritte alla fine)
- **Modelli di domanda scritti a mano** (`strumenti/modelli_mano.py`), aggiunti all'addestramento del classificatore: le domande umane coprivano poche proprietà. Scritti senza guardare le cieche né la prova.
- **Regole del modulo dei fatti** (superlativi, ordinali, omonimi, parole non spiegate, lingue ufficiali di una sola parte del Paese) aggiunte guardando gli errori di **validazione**.
  La precisione di validazione (82,1%) è quindi tarata: sulla prova scende al 70,9%. La regola dell'80% parlava della validazione ed è rispettata alla lettera, ma la prova non la conferma.
- **Precisione solo sulle risposte confrontabili:** per i fatti che cambiano nel tempo (popolazione, capi di Stato, stagioni…) un valore diverso da quello del dataset non conta né giusto né sbagliato.
- **Vincolo sul sinonimo nella ritaratura:** la prima taratura dei pesi perdeva 1,3 punti sul sinonimo; rifatta con un minimo di 0,4195 (un punto in meno della 6.5.7) e 500 domande per misura.
- **Soglia della banca di risposte (0,70)** scelta guardando le domande di sviluppo, le 210 cieche della 6.5.7 (già consumate) e la validazione di StackExchange.
- **Banca di risposte ridotta e spostata.** Il protocollo la metteva prima degli articoli. La lettura di 100 risposte a caso ne ha trovata circa una su dieci difettosa (falsa, inutile, scritta da un
  modello, capovolta dalla traduzione); i voti dei volontari non bastano a scartarle. Secondo vaglio in `strumenti/scarti.py`; ora parla solo se Wikidata e Wikipedia tacciono, con la dicitura «non verificate».
  Deciso prima di ogni prova finale.
- **Aya e OASST2 non sono solo di persone:** alcune risposte vengono da modelli linguistici. Quelle riconoscibili sono tolte, le altre possono esserci ancora.
- **Emozioni:** oltre al classificatore c'è un elenco di parole dette in prima persona («sono arrabbiato»), scritto a mano insieme alle frasi di sviluppo: tarato, non validato. Fuori da uno sfogo già
  riconosciuto Joi parla solo per gioia, entusiasmo o parole esplicite. La prova V4 misura il classificatore, non quando Joi decide di parlare.
- **Prova delle emozioni** fatta prima di scrivere l'elenco di parole; il classificatore non è più cambiato.
- **`sapere/`** è stato toccato: `tara_sapere.py` accetta una quarta misura, un vincolo e un'altra cartella dei risultati; `sapere657.js` espone le tavole; `pagina_cieche.js` accetta un altro file di domande.
