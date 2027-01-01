# Nuove implementazioni possibili per la 6.9.2 (28/12/2026)

Ricerca chiesta dall'utente: idee **nuove** da neuroscienze e bioinformatica, non altre prove su quelle vecchie. Il codice della 6.9.2 è stato controllato per evitare doppioni. **Nessuna è stata costruita o misurata**: l'ordine è una stima.

| # | Idea | Da dove | Che cosa manca oggi nella 6.9.2 | Fonte |
|---|---|---|---|---|
| 1 | Memoria prospettica: «domani ho l'esame» → la volta dopo «com'è andato l'esame?» | corteccia prefrontale rostrale, ippocampo | gli eventi emotivi si salvano con la data, e al saluto Joi può dire «l’ultima volta eri un po’ giù»; quelli futuri non si riprendono | PubMed 25704073 (AtoDI); MapDia arXiv 2503.05150 |
| 2 | Profili di famiglia per le richieste: riconoscere «scrivi una [lettera] a [genitori] su [puntualità]», estrarne i pezzi, riempire un modello scritto a mano | profili HMM e allineamento multiplo (Pfam) | 35 messaggi su 80 sono richieste e Joi non ne estrae nulla | Barzilay e Lee 2003 (cs.cornell.edu/Info/Projects/NLP/statpar.html) |
| 3 | Corpo fungiforme: imparare in un colpo dai pollici ed estendere il giudizio alle frasi simili; archivio degli errori come gli spaziatori di CRISPR | moscerino della frutta; immunità dei batteri | `externalFeedback` vale solo per la frase identica | PMC6304992 |
| 4 | Curiosità: scegliere la domanda da cui si impara di più su chi parla | inferenza attiva, guadagno di informazione atteso | la «curiosità» di oggi pesa le risposte, non sceglie domande | arXiv 1711.06351 |
| 5 | Confini di evento: dividere la conversazione in capitoli e accorgersi del cambio di argomento | ippocampo e corteccia | gli episodi si salvano turno per turno | PMC5558154 |
| 6 | Grafo pangenomico delle risposte: varianti della stessa risposta come percorsi scritti per stare insieme | grafi di variazione (vg) | le frasi fisse si ripetono | github.com/vgteam/vg |
| 7 | Paesaggio di Waddington: stati d'animo stabili da cui si entra e si esce piano, legati al genoma | reti geniche, attrattori | c'è uno stato comune dei moduli (6.9), non stati d'animo riconoscibili | PMC7572175 |
| 8 | Pensiero spontaneo: nelle pause collega due ricordi veri e li riprende | rete di default | Joi non prende mai l'iniziativa | arXiv 1704.02533 |

**Scartate:** togliere le frasi gemelle dalla banca come MMseqs2 (solo l'8% ha una gemella oltre 0,90, e a quella soglia «sono un fotografo» e «sei un fotografo?» risultano uguali: `ricerca2/doppioni.py`); cervelletto come previsione delle parole (prove discordi).
