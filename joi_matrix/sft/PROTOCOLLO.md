# Fase 6.5.5 — protocollo di valutazione (fissato prima di guardare i risultati sul test)

Scritto e messo in git **prima** dell'addestramento definitivo. Ogni deviazione sarà annotata in fondo,
con data e motivo, senza cancellare questo testo.

## Dati
- Conversazioni da `conversazioni.jsonl` (strumenti/estrai.py, seme 655).
- Divisione **per conversazione** con SHA-1 dell'id: 5% test, 5% validazione, 90% addestramento.
  Le traduzioni di una conversazione stanno nella stessa parte dell'originale (nessuna fuga tra lingue).
- Lingue: en (originale) + it, es, fr, de, nl, pt (tradotte in locale con OPUS-MT).

## Compito misurato
Data la battuta dell'utente (e la battuta precedente di Joi, se c'è), scegliere la risposta vera
tra **100 candidate**: la vera + 99 risposte prese a caso tra le risposte del test **della stessa lingua**
(seme fisso 6551). Misure: **Recall@1**, Recall@5, MRR. Per lingua, per fonte, e complessiva.

## Confronti
1. Caso: Recall@1 atteso = 1%.
2. **Base di Joi**: punteggio per copertura di parole pesata con IDF (come `langModel.retrieve` della pagina:
   somma degli IDF delle parole della domanda presenti nella candidata; parole con df > 2% escluse).
3. **Modello 6.5.5** (codificatore doppio addestrato).

## Regole
- Iperparametri (dimensione, epoche, passo) scelti **solo sulla validazione**.
- Il test si calcola **una volta**, alla fine, con il modello scelto; il numero va riportato così com'è.
- Le lingue diverse dall'inglese hanno test **tradotti a macchina**: il loro numero misura la coerenza
  del modello sui dati tradotti, non la qualità su conversazioni native. Lo si dichiara accanto al risultato.
- Fonti sintetiche (SODA, Chronicles, personalità di Hannah: generate da modelli linguistici) e umane
  (Persona-Chat; Prosocial: contesti generati da GPT-3, risposte riviste da persone) sono riportate separatamente.
- Soglia di fiducia per l'uso nella pagina: tarata sulla validazione (non sul test).

## Aggiunte (prima dell'addestramento definitivo e prima di qualsiasi numero sul test)
- **21/12/2026, iperparametri.** Sulla validazione inglese: 256→192 dimensioni R@1 0,644 contro 0,623 di 192→128;
  passo di E 0,04 peggiore (0,621). Scelti 256→192, passo 0,08; il numero di epoche si sceglie sulla validazione
  multilingue (il modello salvato è quello dell'epoca migliore).
- **21/12/2026, Prosocial e le battute.** Con il modello di prova, «Tell me a joke» riceveva prediche di Prosocial
  (lì le «battute» sono quasi sempre offensive). Correzione con un peso per la fonte, tarato in `strumenti/taratura.py`
  sulla validazione e su frasi scritte a mano (`prove/innocue_offensive.json`, 10 innocue + 6 offensive per lingua)
  con regola fissata prima: il peso più basso della griglia per cui le frasi offensive ricevono ancora una risposta
  Prosocial almeno l'80% delle volte rispetto al peso 1 e Recall@1 di validazione non scende più di 1 punto in nessuna lingua.
- **21/12/2026, soglia di fiducia.** 10° percentile del coseno fra contesto e risposta vera sulla validazione, per lingua.
- **21/12/2026, deviazione: soglia di fiducia.** Il 10° percentile del coseno con la risposta VERA è risultato inutile
  (0,22 en, 0,11 it: nessuna frase scartata). Sostituito con il **5° percentile del miglior coseno nella banca** sui
  contesti di validazione. Misurato e dichiarato: anche così le frasi senza senso o fuori tema superano spesso la
  soglia (il coseno non le riconosce); per quelle le risposte della categoria «incomprensibile» sono comunque adatte.
- **21/12/2026, deviazione: Prosocial.** Il peso fisso per la fonte non bastava («apri le impostazioni» → «È uno
  scherzo sui neri?»). Sostituito da un **cancello**: regressione logistica sul vettore di contesto che stima se la frase
  è «problematica» (etichette di sicurezza di Prosocial); soglia fra 0,3 / 0,5 / 0,7 con la regola: meno accuse false
  sulla validazione, accuse vere ≥ 80% di quelle senza cancello, Recall@1 −1 punto al massimo per lingua.
- **21/12/2026, addestramento: battuta precedente.** Con probabilità 0,15 estranea e 0,15 vuota (in Joi la battuta
  precedente spesso non c'entra). Validazione en+it, modello provvisorio: con la vera −0,7/−0,8 punti, senza +4,6/+4,4,
  estranea +9,1/+6,0. Si riportano tutte e tre le misure.
- **21/12/2026, dati: genere.** Le battute di Joi in it, es, fr, pt sono volte al femminile con regole
  (`strumenti/femminile.py`); campione di 40 modifiche it/es controllato a occhio da me: 40 giuste.
- **21/12/2026, dati: secondo blocco tradotto.** 11 500 conversazioni inglesi aggiuntive (solo addestramento, seme 6553)
  tradotte nelle 6 lingue per ridurre il divario di dati con l'inglese.
- **21/12/2026, banca: ritraduzione.** Soglia chrF 0,2 (tarata a occhio su esempi italiani, non validata): toglie dalla
  banca 85–216 risposte per lingua su 80 907 (0,1–0,3%). Il chrF delle frasi brevi è basso anche quando la traduzione
  è giusta («Sto bene. E tu?» → «I'm fine. What about you?»), quindi una soglia più alta toglierebbe risposte buone.
  Portoghese: 20 volte al femminile prese a caso, 20 giuste. Distribuzioni in `risultati/ritraduzione.json`.
