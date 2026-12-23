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
