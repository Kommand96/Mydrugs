# Joi 6.5.9 — cerca, legge e dice quanto è sicura, in sette lingue

Aggiunta alla 6.5.8, in it, en, es, fr, de, nl, pt. Tutto gira nella pagina, senza rete. Protocollo (scritto prima) e scostamenti: `PROTOCOLLO.md`.

## Come funziona
1. **Crisi, prima di tutto.** Regole invariate dalla 6.5.8.
2. **Di che cosa si parla** (`js/lettura659.js`). Riconosce le cose nominate in ogni lingua con i nomi di Wikidata.
3. **Trovatore** (`motore/`, 6 strati, addestrato qui). Cerca il brano adatto fra 879.555 brani della Wikipedia inglese. In parallelo sceglie le righe utili del grafo di Wikidata.
4. **Due lettori** (addestrati qui). Il piccolo legge fino a 40 brani, il grande rilegge gli 8 migliori. **Estraggono la risposta dal testo, non la inventano.** Il nome torna nella lingua di chi chiede con Wikidata.
5. **Scelta e fiducia** (`js/scelta659.js`). Una piccola rete pesa gli indizi e dà una probabilità.
   - **Sicura:** dice la risposta.
   - **Incerta:** «Non ne sono sicura, ma credo: …», oppure «Se ho capito bene la domanda: …».
   - **Debole:** «Non lo so di preciso. La risposta più probabile che ho trovato: …».
   - **Sotto:** «Non lo so: ho cercato, ma non ho trovato una risposta di cui fidarmi».
6. **Chi vuole una spiegazione** («perché», «come funziona», «che cos'è») riceve un articolo o una voce quotidiana di Wikipedia nella sua lingua (`js/voci659.js`), non tre parole ritagliate.
7. **Confronti** («chi è nato prima, A o B?») con i dati di Wikidata (`js/confronti659.js`).
8. **Domande personali** («perché piango sempre?»): Joi non tira a indovinare, lo dice e chiede da quanto succede.

Sotto ogni risposta c'è la fonte con la licenza. Il motore delle reti è scritto in C (`motore/`) e compilato in WebAssembly.

@MISURE@

## Fonti e licenze
| fonte | uso | licenza |
|---|---|---|
| Wikipedia in inglese (brani) e in sette lingue (voci quotidiane) | testi nella pagina | CC BY-SA 4.0 |
| Wikidata | grafo, nomi | CC0 |
| Multilingual-MiniLM (Microsoft) | base del trovatore e del lettore piccolo | MIT |
| XLM-RoBERTa base addestrato su SQuAD 2.0 (deepset) | base del lettore grande | MIT |
| SQuAD 2.0 | addestramento | CC BY-SA 4.0 |
| Mintaka (Amazon) | addestramento, validazione, prova | CC BY 4.0 |
| MKQA (Apple) | addestramento, validazione, prova | CC BY-SA 3.0 |
| Aya Dataset (Cohere Labs) | addestramento delle due regole «chiacchiera» e «spiegazione» | Apache 2.0 |

Natural Questions è escluso: MKQA viene da lì, e le domande di prova sarebbero finite nell'addestramento.

## Rifare tutto
Servono le cartelle di lavoro della 6.5.5, 6.5.7 e 6.5.8; quella nuova è `/home/user/v659`. Gli argomenti di ogni strumento stanno nelle sue prime righe («Uso: …»). L'ordine è questo; **la catena intera non è stata rifatta da capo**, ogni passo è stato eseguito una volta, alcuni con le ripetizioni descritte in `PROTOCOLLO.md`.

| passo | strumenti (`strumenti/`) |
|---|---|
| Wikidata: grafo, nomi, notorietà | `fatti_larghi.py`, `grafo.py`, `etichette.py` |
| testi inglesi e nomi nelle domande | `voci_inglesi.py`, `testi.py`, `legami.py`, `legami_larghi.py` |
| esempi di addestramento | `vocabolario.py`, `oro.py`, `squad_trad.py`, `dati_lettore.py`, `relazioni.py` |
| trovatore, indice dei brani, teste | `addestra_trovatore.py`, `esporta_testi.py`, `codifica_brani.py`, `teste.py`, `tipi.py` |
| lettore piccolo | `addestra_lettore.py`, poi `fase2.py` e un secondo giro |
| lettore grande | `base_grande.py`, poi `addestra_lettore.py` |
| confronti | `confronti.py`, `esporta_confronti.py` |
| scelta e fiducia | `leggi_tutti.py`, `../prove/unione.js`, `scelta.py`, `tara_fiducia.py`, `fiducia_fatti.py` |
| chiacchiera, spiegazione, voci quotidiane | `cancello.py`, `spiegazione.py`, `voci_quotidiane.py` |
| nella pagina | `esporta_modelli.py`, `esporta_grafo.py`, `esporta_testi.py`, `pagina659.py` |
| consegna in parti | `consegna.py` |

Prove: `node prove/pagina_v659.js <pagina> <uscita.json> <domande.json>…`, poi `node prove/analisi_finale.js <uscita 6.5.8> <uscita 6.5.9>`; lettura a mano alla cieca con `prove/lettura_a_mano.py`.
