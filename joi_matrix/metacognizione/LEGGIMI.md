# Joi 6.6 — metacognizione: quanto fidarsi di sé, e imparare dai propri errori

Aggiunta alla 6.5.9. Usa MAC 2.1.0 (Mutual Adaptive Calibration), il file ricevuto dall'utente, **senza modifiche** (`js/mac2.js`). Tutto gira nella pagina. Protocollo scritto prima della prova: `PROTOCOLLO.md`.

## Come funziona
1. **Nove componenti dicono quanto ci credono.** Dopo aver cercato e letto, ognuno stima la probabilità che la risposta sia giusta: chi sceglie, i due lettori, chi valuta i brani, chi valuta il punto del testo, il trovatore, il grafo, chi controlla il tipo di risposta, i fatti di Wikidata (`js/meta660.js`).
2. **MAC le confronta.** Corregge chi si crede troppo o troppo poco e dà più peso a chi sbaglia meno in quel genere di domande: persone, luoghi, opere, numeri, date, altro, fatti di Wikidata, dati che cambiano.
3. **Il risultato si fonde a metà con la fiducia della 6.5.9** e decide se Joi dice la risposta come sicura, incerta o probabile, o se dice «non lo so»; e, quando Wikidata e la lettura non sono d'accordo, a chi credere. **Non cambia le risposte trovate, e quindi non insegna fatti nuovi.**
4. **Parte con un'esperienza:** circa 5000 risposte a domande vere, di cui si sa se erano giuste. Occupa 170 kB.
5. **Impara da chi parla con lei.** «Esatto», «sbagliato», «no, è Canberra», subito dopo una risposta trovata cercando, sono un esito. «Grazie», «ok», «sì» da soli no.
   - Ciò che impara dalla persona conta solo se le fa prevedere meglio della base, che resta ferma.
   - Chi dice sempre «giusto» non può rendere «sicura» una risposta che non lo era già.
   - Se è molto sicura e le si dice che sbaglia, lo segna ma non si dà torto.
6. **Ne parla** (`js/parla660.js`, sette lingue): «sei sicura?», «come fai a saperlo?», «dove sbagli di più?», «hai una metacognizione?». Le frasi sono scritte a mano, i numeri sono veri.
7. **Si salvano solo numeri:** stime, genere, giusto o sbagliato, al massimo 400 esiti. Mai le parole.

Le regole di crisi e la rete sulla salute vengono prima e non passano di qui.

## Misure
@MISURE@

## Limiti
- La metacognizione vale solo per le risposte **cercate** (fatti di Wikidata e lettura). Conversazione, ascolto, senso comune, articoli e voci restano come prima.
- «Persona simulata» non è una persona: con persone vere non è stata provata.
- Con le opzioni predefinite MAC peggiora le stime di Joi (Brier 0,173 contro 0,160 sulla validazione): le opzioni usate stanno in `OPZIONI`, in `js/meta660.js`.
- Le percentuali che Joi dice sono arrotondate al 5% e valgono in media su molte domande, non per la singola risposta.
- Frasi nelle sei lingue straniere non riviste da madrelingua.
- Il file `mac2.js` non dichiara una licenza: è trattato come dell'utente e distribuito con il progetto, GPL-3.0.

## Rifare tutto
```
python3 strumenti/fatti_fuori_campione.py buone3.jsonl fatti_oof.jsonl
node prove/esperienza.js esp_0.jsonl 0 4 p3.json p4.json          # quattro parti; la catena vera, 15-20 s a domanda per filo
node strumenti/esperienza660.js val.jsonl fatti_oof.jsonl p34_T.json dati/esperienza.bin.gz esp_?.jsonl
python3 strumenti/pagina660.py Joi_6_5_9_lettura_onesta_gpl-3.0.html Joi_6_6_metacognizione_gpl-3.0.html dati/esperienza.bin.gz
node prove/parole660.js                                            # le frasi, 223 mie; con elenchi di frasi vere non deve prenderne nessuna
node prove/persona660.js dati/esperienza.bin.gz esperienza.eventi.jsonl nicchia
node prove/dialogo660.js Joi_6_6_metacognizione_gpl-3.0.html dialogo.json      # nella pagina, sette lingue, poi si ricarica
python3 prove/scegli_p5.py nq_val.parquet; node prove/cieca660.js …; node prove/analisi660.js …      # P5 è consumata
```
