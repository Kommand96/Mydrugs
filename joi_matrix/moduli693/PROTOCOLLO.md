# Joi 6.9.3 — protocollo, scritto il 29/12/2026 prima delle prove

Base: Joi 6.9.2 (sha256 a2917f8d…758e). Sei aggiunte, tutte in C++ compilato in WebAssembly. Qui ci sono le previsioni; l'esito, anche se contrario, va in `LEGGIMI.md`.

Già visto prima di scrivere questa pagina (quindi non è una prova cieca): il CTCS-HRRL in C++ sul mondo giocattolo a due risorse. Il gradiente intero di L_J è giusto (scarto 0,0009 dalle differenze finite) ma impara poco; con il semi-gradiente, come nel codice degli autori, l'agente batte il caso in 9 prove su 12.

| modulo | misura | previsione |
|---|---|---|
| CTCS-HRRL | corpo di Physiomodel, stesso protocollo della 6.5.3 (mondo che si muove, decisione ogni 600 s), 24 h di addestramento e 24 h di prova a reti congelate | spinta media più bassa dell'agente in JavaScript e del caso; non è detto che batta «sempre riposo» |
| CTCS-HRRL | quando Joi prende l'iniziativa (domande, pensieri): persone simulate mai viste in addestramento | spinta media più bassa del caso e di un ritmo fisso; meno domande a chi non risponde |
| corpo fungiforme | correlazione con la novità vera, su frasi vere (MSC), n = 67 e 200, m = 30 n, ogni filtro al suo k migliore | mosca > LSBF di almeno 0,05; Bloom classico vicino a 0 |
| corpo fungiforme | 👎 su una frase: quanto scendono le frasi simili (coseno ≥ 0,9) e quelle lontane (coseno < 0,3) | le simili almeno metà della frase giudicata, le lontane meno del 10 % |
| curiosità | persone MSC tenute da parte: incertezza che resta sulle altre caratteristiche dopo 5 domande | scelte per informazione attesa < scelte a caso; meglio anche dell'ordine fisso delle più comuni |
| curiosità | quali domande fanno le persone vere in MSC (dialoghi tenuti da parte) | l'energia con l'informazione attesa le predice meglio di quella senza |
| memoria prospettica | scene in sette lingue scritte prima del riconoscitore, con annullamenti, spostamenti, cose fatte ed esche; Set-F1 come in PM-Bench | ≥ 0,80 in ogni lingua |
| memoria prospettica | falsi allarmi su messaggi veri senza impegni | ≤ 2 % |
| sonno | pensieri nelle tre condizioni dell'articolo (rimuginio, veglia riposata, sogno) | varietà e velocità di cambio: rimuginio < veglia < sogno |
| sonno | legami trovati nel sonno contro legami a caso, giudicati alla cieca | sensati più spesso del caso |
| vg | tutte le forme generate dal grafo, lette una per una | nessuna sgrammaticata; mai due volte di fila la stessa |
| tutto | 404 frasi in sette lingue, 6.9.2 contro 6.9.3 | nessuna risposta di crisi o di salute cambiata |
| tutto | conversazioni alla cieca, 6.9.2 contro 6.9.3 | non peggio; meglio dove servono memoria e iniziativa |

Aggiunto il 29/12/2026, dopo la prima prova alla cieca e prima della seconda: nella prima (14 conversazioni, seme 6930) le risposte di base della 6.9.3 sono andate meglio di quelle della 6.9.2 (+0,46 su 2 nei 37 turni diversi, [0,14; 0,78]). È un risultato più forte del previsto e può essere fortuna nelle estrazioni. Seconda prova con 14 conversazioni nuove e seme 6931: se l'intervallo della seconda, da sola, comprende lo zero, si scrive solo «non peggio». Prima della seconda prova le domande fuori argomento sono state limitate ai messaggi brevi; la risposta di base non cambia.
