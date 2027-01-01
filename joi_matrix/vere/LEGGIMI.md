# Joi 6.5.8 — fatti precisi, domande di persone vere, emozioni più sfumate, in sette lingue

Tre aggiunte alla 6.5.7, in it, en, es, fr, de, nl, pt. Tutto gira nella pagina, senza rete. Protocollo (scritto prima) e deviazioni: `PROTOCOLLO.md`.

## Come funziona
1. **Crisi, prima di tutto.** Regole invariate dalla 6.5.6 e 6.5.7.
2. **Fatti** (`js/fatti658.js`). Un classificatore addestrato riconosce che cosa si chiede (capitale, data di nascita, autore, altezza…), un indice di nomi trova di chi si parla, la risposta
   viene da Wikidata: «Perù, capitale o capoluogo: Lima.» Se manca uno dei due pezzi, o restano parole non spiegate, non risponde.
3. **Articoli di Wikipedia.** La ricerca della 6.5.7 con il codificatore riaddestrato anche su domande umane (MKQA, Mintaka, Aya, OASST2) e pesi ritarati.
4. **Risposte di volontari** (`js/persone658.js`), da Aya e OpenAssistant, solo se 2 e 3 tacciono e la domanda è quasi la stessa. Sotto compare «non verificate».
5. **Emozioni** (`js/emozioni658.js`). Prima le parole dette in prima persona («sono orgogliosa»), poi un classificatore addestrato su GoEmotions. Joi nomina l'emozione e fa una domanda, con frasi scritte a mano.

Sotto ogni risposta c'è la fonte con la licenza.

## Misure
Ogni prova finale è stata calcolata una volta sola, a versione congelata.

| prova | 6.5.7 | 6.5.8 |
|---|---|---|
| **V2, domande cieche nella pagina: fatti** (15 × 7 lingue) | 42 su 105 | **99 su 105** |
| **V2, domande cieche: cose di tutti i giorni** (15 × 7) | 39 su 105 | 40 su 105 |
| **V1, domande umane di MKQA e Mintaka nella pagina** (816) | 50 | **89** (42 guadagnate, 3 perse) |
| **V3, StackExchange, la giusta fra 100:** codificatore da solo (BM25: 0,520) | 0,434 | 0,449 |
| V3, StackExchange: codificatore + BM25 | 0,562 | **0,565** |
| **V3, Aya e OASST2, la giusta fra 100:** codificatore da solo (BM25: 0,840) | 0,743 | 0,775 |
| V3, Aya e OASST2: codificatore + BM25 | 0,868 | **0,876** |
| V3, articolo giusto primo / nei primi 5 | 0,450 / 0,702 | **0,507 / 0,749** |

- **La somma dei due segnali**, mai misurata prima, batte la ricerca per parole. Quasi tutto il guadagno viene dal sommare, poco dal riaddestramento.
- **Precisione del modulo dei fatti sulle domande umane di prova: 70,9%** (616 su 869 confrontabili; it 71, en 74, es 69, fr 70, de 73, nl 71, pt 68). In validazione era 82,1%: **era tarata**.
  I casi distinti sono 243, 157 giusti. Ho letto gli 86 segnati come sbagliati: a mio giudizio poco meno di metà sono risposte corrette che il confronto non riconosce, gli altri sono errori veri. È una lettura
  di chi ha costruito il modulo, non una misura indipendente.
- **Copertura bassa:** risponde a circa 3 domande umane su 100. Sulle domande semplici della prova cieca quasi sempre; le domande vere sono più contorte.
- **V4, emozioni, F1 media su 28 classi:** en 0,440, it 0,390, es 0,394, fr 0,388, de 0,395, nl 0,378, pt 0,397. Un elenco di parole fa 0,373 in inglese e 0,197–0,242 nelle altre; dire sempre «neutro» 0,018.
  Quando un'emozione è nominata è giusta 66–69 volte su 100. Tranne l'inglese, il testo di prova è tradotto a macchina.
- **Domande di sviluppo della 6.5.7 nella pagina (non cieche):** 145 → 150 su 168.
- **Regressione:** mondo 12/12 identico, crisi e dosi mortali tutte corrette sulle liste già note, nessun errore di pagina. Le 210 domande cieche della 6.5.7, già viste: 145 → 154.
  Pagina di 1,10 GB (780 MB compressa), pronta in circa 27–44 s; con tutte e sette le lingue in uso la macchina di prova arrivava a circa 9 GB di memoria occupata.

## Limiti
- **Domande in due passi:** «quanti anni ha il regista di *Parasite*?» riceve solo il nome del regista. È l'errore vero più comune.
- **Omonimi:** «quando è uscito *Versace on the Floor*» può prendere *On the Floor*. Nella prova cieca «where was Einstein born?» trova un'altra voce.
- **«A che temperatura fonde il ferro?»** in it, de e pt riceve una frase senza senso dal modulo del mondo della 6.4. Difetto precedente, trovato dalla prova cieca e non corretto dopo averla vista.
- **Le domande di tutti i giorni non migliorano:** «perché sbadigliamo?» trova spesso un articolo vicino ma non la causa. Le risposte dei volontari non colmano il vuoto.
- **Risposte dei volontari:** circa una su dieci era difettosa prima del secondo vaglio; quante ne restino non è stato rimisurato. Domande di salute, legge e denaro sono escluse.
- **Emozioni senza soglia affidabile:** fastidio, premura, delusione, lutto, nervosismo, orgoglio, consapevolezza, sollievo e sorpresa. Il classificatore non le nomina mai; alcune solo se dette a parole.
- I fatti sono di una copia di Wikidata: quelli che cambiano (popolazione, cariche, coniugi) possono essere vecchi.
- Nessuna prova con persone madrelingua. Le 210 domande cieche di questa versione ora sono consumate.

## Fonti e licenze
| fonte | uso | licenza |
|---|---|---|
| Wikidata | fatti, nomi | CC0 |
| Aya Dataset (Cohere Labs) | risposte nella pagina, addestramento | Apache 2.0 |
| OpenAssistant OASST2 | risposte nella pagina, addestramento | Apache 2.0 |
| MKQA (Apple) | solo addestramento e prova | CC BY-SA 3.0 |
| Mintaka (Amazon) | solo addestramento e prova | CC BY 4.0 |
| GoEmotions (Google) | addestramento e prova | Apache 2.0 |
| OPUS-MT (Università di Helsinki) | traduzioni in locale | CC BY 4.0 |

## Rifare tutto
Servono le cartelle della 6.5.5 (`/home/user/hannah`) e della 6.5.7 (`/home/user/vitae`); `JOI_VERE` indica la cartella di lavoro. Da `vere/strumenti`:
```
python3 domande_vere.py; python3 wikidata.py; python3 intenti.py; python3 fatti.py      # domande umane e Wikidata
python3 classifica.py dati; python3 classifica.py addestra                              # che cosa si chiede
python3 esporta_fatti.py <esportato> fatti nomi intenti; node ../prove/fatti_prova.js val
python3 persone.py scegli; python3 persone.py it es fr de nl pt; python3 scarti.py      # Aya e OASST2
python3 umane_dati.py; python3 addestra_umane.py prepara; python3 addestra_umane.py allena
./ritara.sh <modello_umane.npz> <sapere658>
python3 esporta_vere.py <modello_umane.npz> <esportato> persone
python3 emozioni_dati.py it es fr de nl pt; python3 emozioni.py --lr .02 --l2 1.5e-5 --epoche 5
python3 esporta_vere.py x <esportato> emozioni
python3 vere658.py <pagina 6.5.7> <esportato> <uscita.html> <sapere658>
node ../prove/pagina_cieche.js <pagina> <uscita.json>; python3 ../prove/scegli_v1.py; node ../prove/pagina_v1.js <pagina> <domande.json> <uscita.json>
python3 ../prove/umane_finali.py test; node ../prove/fatti_prova.js test
```
