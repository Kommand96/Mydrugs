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
