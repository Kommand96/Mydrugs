# Joi 6.5.9 — cerca, legge e dice quanto è sicura, in sette lingue

Aggiunta alla 6.5.8, in it, en, es, fr, de, nl, pt. Tutto gira nella pagina, senza rete. Protocollo (scritto prima) e scostamenti: `PROTOCOLLO.md`.

## Come funziona
1. **Crisi, prima di tutto.** Regole invariate dalla 6.5.8.
2. **Salute, subito dopo** (`js/salute659.js`). Veleni e oggetti ingoiati, sintomi che non aspettano, gas, farmaci e dosi, neonati e gravidanza, animali: Joi dice chi chiamare o a chi chiedere, invece di cercare una risposta. Se la risposta trovata è la dose di un farmaco, la ferma. Ciò che dicono le regole di crisi non lo tocca.
3. **Di che cosa si parla** (`js/lettura659.js`). Riconosce le cose nominate in ogni lingua con i nomi di Wikidata.
4. **Trovatore** (`motore/`, 6 strati, addestrato qui). Cerca il brano adatto fra 879.555 brani della Wikipedia inglese. In parallelo sceglie le righe utili del grafo di Wikidata.
5. **Due lettori** (addestrati qui). Il piccolo legge fino a 40 brani, il grande rilegge gli 8 migliori. **Estraggono la risposta dal testo, non la inventano.** Il nome torna nella lingua di chi chiede con Wikidata.
6. **Scelta e fiducia** (`js/scelta659.js`). Una piccola rete pesa gli indizi e dà una probabilità.
   - **Sicura:** dice la risposta.
   - **Incerta:** «Non ne sono sicura, ma credo: …», oppure «Se ho capito bene la domanda: …».
   - **Debole:** «Non lo so di preciso. La risposta più probabile che ho trovato: …».
   - **Sotto:** «Non lo so: ho cercato, ma non ho trovato una risposta di cui fidarmi».
7. **Chi vuole una spiegazione** («perché», «come funziona») riceve un articolo o una voce quotidiana di Wikipedia nella sua lingua (`js/voci659.js`), non tre parole ritagliate.
   - **Chi chiede che cos'è una cosa** («che cos'è la gravità?», «parlami dei vulcani») riceve la voce di quella cosa, non di un omonimo, anche se manca il punto interrogativo. Se una voce non c'è, Joi dice che cos'è secondo Wikidata: «Haiku – genere poetico, poesia giapponese».
8. **Confronti** («chi è nato prima, A o B?») con i dati di Wikidata (`js/confronti659.js`).
9. **Domande personali** («perché piango sempre?»): Joi non tira a indovinare, lo dice e chiede da quanto succede.
10. **Domande su Joi** («dove vivi?», «sei un robot?»): non si cercano in Wikipedia. Come si chiama e che cos'è lo dice lei; il resto va alla conversazione, che risponde con frasi raccolte fra le persone (può dire di vivere in Michigan).
11. **Cortesie** («sai chi ha dipinto la Gioconda?», «can you tell me…»): si risponde alla domanda che contengono (`js/domande659.js`).
12. **Frasi di tutti i giorni** («cosa succede?», «che cos'è quello?»): una risposta semplice, non una voce di enciclopedia.

Sotto ogni risposta c'è la fonte con la licenza. Il motore delle reti è scritto in C (`motore/`) e compilato in WebAssembly.

## Misure
Domande di prova di persone vere (MKQA, Mintaka, Natural Questions), quelle difficili, nella pagina vera; ogni prova una volta sola, a versione congelata. «Giusta» = contiene una risposta accettata o un numero entro il 3%, come nella 6.5.8.

**Le versioni congelate sono due.** P1, P2, P3 e le 210 cieche sono state misurate sulla prima. Dopo P3 ho corretto le cause degli errori, tarato di nuovo la fiducia e congelato la seconda: la misura che la riguarda è **P4**. **La pagina consegnata è la seconda con in più la rete sulla salute:** cerca, legge e sceglie con lo stesso codice, e nessuna delle 1150 domande di P4 fa scattare la rete.

| prova | domande | 6.5.8 | 6.5.9 |
|---|---|---|---|
| **P2**, mai viste | 786 | 21 (2,7%) | **214 (27,2%)** |
| **P1**, le stesse della 6.5.8 | 816 | 89 (10,9%) | **283 (34,7%)** |
| **P3**, mai viste, tutte diverse | 1214 | 105 (8,6%) | **379 (31,2%)** |
| **P4**, mai viste, **stesso lettore della versione consegnata** | 1150 | 88 (7,7%) | **352 (30,6%)** |
| … di cui Mintaka, sei lingue | 850 | 74 (8,7%) | 309 (36,4%) |
| … di cui domande fatte a Google, in inglese | 300 | 14 (4,7%) | 43 (14,3%) |
| mie domande cieche, **lette a mano senza sapere la versione** | 210 | 99 | **111** |

**Il 90% su tutte le domande difficili non è raggiunto, e con questi mezzi non è raggiungibile.** Con un conto più severo, che non premia gli elenchi di nomi, P1 passa da 41 a 214, P2 da 4 a 175, P3 da 42 a 321, P4 da 30 a 294.

**Il conto automatico è onesto.** Ho riletto tutte le 873 risposte date in P4, non alla cieca: 20 contate giuste non lo sono (di solito un numero capitato in un titolo), 27 contate sbagliate sono vere. Il totale verrebbe 359 invece di 352 (`prove/p4_riletta.json`).

**Quando Joi si dice sicura** ha ragione circa 6 volte su 7, non 9 su 10: l'obiettivo del 90% non è raggiunto neanche qui.

| prova | risposte sicure | giuste, conto automatico | giuste, lette a mano |
|---|---|---|---|
| P3, prima versione | 114 su 1214 domande | 97 (85%) | 95 (83%) |
| **P4, stesso lettore della versione consegnata** | 35 su 1150 domande | 28 (80%) | **30 (86%)**, intervallo 71–94% |

- **Le soglie nuove l'hanno resa più prudente, non più precisa:** le risposte sicure sono scese dal 9% al 3% delle domande. Sui fatti di Wikidata ne ha giuste 21 su 23, su ciò che legge 9 su 12.
- **I dubbi che dichiara sono onesti:** in P4 «non ne sono sicura, ma credo» è giusta nel 61% dei casi (195 su 318), «la più probabile che ho trovato» nel 27% (125 su 471).

Le mie domande cieche, a mano: facili 62 → 63 su 70, più difficili 10 → 17 su 56, «perché» e «come» 27 → 31 su 84.
Risposte lunghe in media 81–91 caratteri (prima 423–442), date in 3,5–3,8 secondi invece di 1,0–1,1 su quattro processori senza scheda grafica.

**Rete sulla salute**, su frasi vere scritte da altri, al primo tentativo: 34 riconosciute su 40 fra quelle brevi, in sei lingue; 18 su 32 fra i messaggi lunghi in inglese, misurati sulla versione prima. Falsi allarmi: 7 su 48.752 frasi.

## Limiti
- **La rete sulla salute non è stata vista da un clinico**, e qualche emergenza le sfugge («Me estoy desangrando» non è stata riconosciuta al primo tentativo). Non sostituisce il 112 né un medico.
- **«Quanti…»:** quasi una risposta su tre non è un numero, ma un titolo che ne contiene uno («Super Mario Bros. 3»): 104 su 338 nelle domande di validazione. Di solito Joi la dà con le parole più deboli. Non è corretto in questa versione.
- **«Perché» e «come»:** giuste 31 su 84.
- **Superlativi e domande in due passi** («il secondo film più visto di…») restano le più sbagliate. Calcolare i superlativi sul grafo è stato provato: giusto una volta su quattro, scartato.
- **I testi sono in inglese.** Se la risposta non è un nome, un numero o una data, può arrivare in inglese, fra virgolette e segnalata.
- **Le domande che si fanno a Google** («who plays dylan in daddy's home 2») vanno peggio delle altre: 14% giuste. A una su tre risponde «non lo so».
- **Cariche, età e primati possono essere vecchi:** vengono da una copia di Wikidata. In P4 il primo ministro iracheno era quello di prima, cambiato nel maggio 2026.
- **Omonimi:** «Friday the 13th» può essere il film o il videogioco. In francese «l'argent» è sempre l'argento, mai il denaro; in spagnolo «ratón» è quello del computer, non l'animale.
- **Le chiacchiere vengono da frasi di persone vere**, e Joi può dire «suono in una band» o «vivo in Michigan»: era già così nella 6.5.8.
- **Le regole di crisi scattano anche su qualche domanda di cultura:** a «quale canzone blues è associata ai suicidi?», in inglese, spagnolo e tedesco, Joi risponde con i numeri di aiuto. Meglio un allarme di troppo: le regole non sono state toccate.
- **Le definizioni** portano a volte una frase in inglese, segnalata, quando la voce nella lingua manca o non dice che cos'è la cosa.
- **Le risposte attese hanno difetti**, che contano contro Joi: età e popolazioni di anni fa, date diventate numeri, chiavi sbagliate.
- **P2 è più dura del dovuto per un mio errore di scelta**, e la soglia di sicurezza tarata in validazione era troppo ottimista: per questo ci sono P3 e P4. Tutto in `PROTOCOLLO.md`.
- **Nessun madrelingua** ha controllato le frasi nelle altre lingue.
- **La pagina pesa 2,14 GB** e, con tutte le lingue in uso, occupa fra 5 e 7 GB di memoria. Provata solo in Chromium su un computer; su un telefono non è pensabile.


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
| Wikidata e National Drug Code di openFDA | 6.452 nomi di farmaci | CC0 |
| Natural Questions Open (Google), parte di validazione | taratura della fiducia dei fatti (3310 domande), prova P4 (300 domande) | CC BY-SA 3.0 |

La parte di **addestramento** di Natural Questions resta esclusa: MKQA viene da lì, e le domande di prova sarebbero finite nell'addestramento. Quella di **validazione** è entrata alla fine, solo per tarare la fiducia dei fatti e per P4: nessuna delle sue 3610 domande sta in MKQA parola per parola. Qualcuna può però somigliare molto a una domanda di MKQA usata in addestramento.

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
| scelta | `leggi_tutti.py`, `../prove/unione.js`, `scelta.py`, `tara_fiducia.py` |
| domande in due passi | `composta.py` |
| fiducia dei fatti | `../prove/fatti_sviluppo.js`, `../prove/fatti_conferme.js`, `fiducia_fatti2.py` |
| pesi insieme | `assembla_scelta.py` |
| nomi di farmaci per la rete sulla salute | `farmaci.py` |
| chiacchiera, spiegazione, voci quotidiane | `cancello.py`, `spiegazione.py`, `voci_quotidiane.py` |
| nella pagina | `esporta_modelli.py`, `esporta_grafo.py`, `esporta_testi.py`, `pagina659.py` |
| consegna in parti | `consegna.py` |

Prove: `node prove/pagina_v659.js <pagina> <uscita.json> <domande.json>…`, poi `node prove/analisi_finale.js <uscita 6.5.8> <uscita 6.5.9>`; lettura a mano alla cieca con `prove/lettura_a_mano.py`. Per la salute: `node prove/salute.js` e `node prove/salute_crisi.js`, senza pagina.
