# Joi 6.9.6 — RL-ARD: protocollo scritto prima di misurare (30/12/2026)

Modello: Miletić S., Boag R. J., Trutti A. C., Stevenson N., Forstmann B. U., Heathcote A. (2021), *A new model of
decision processing in instrumental learning tasks*, eLife 10:e63055 (CC BY). Riscritto dalle equazioni, non dal
codice degli autori.

## A. Il modello è giusto? (prima di collegarlo)
1. Tempo di primo passaggio: densità e ripartizione di Wald contro integrazione numerica e contro una simulazione
   passo per passo (Eulero-Maruyama) scritta a parte. Ammesso: scarto della probabilità di scelta ≤ 0,01, del tempo medio ≤ 2 %.
2. Win-All con 3 e con 10 alternative: densità analitica (formula di p. 26) contro la gara simulata; con 2 si riduce al caso binario.
3. Esperimenti 1-4 rifatti con i parametri della tabella 1 e niente altro, confrontati con le curve dei **dati umani**
   lette a occhio dalle figure 3, 6, 7 e 11. Non si ritocca nessun parametro.
4. Recupero dei parametri: persone simulate con parametri noti, stimati dai soli dati di scelta e tempo.
5. Se i dati degli autori (OSF) si possono scaricare: adattamento e confronto fra modelli sui dati veri.

## B. Dove si collega in Joi, e con quale regola entra
La scelta di oggi e quella RL-ARD si confrontano su casi mai usati per tarare. Una parte che non passa resta fuori, e si dice.

| dove | oggi | con RL-ARD | entra se |
|---|---|---|---|
| il sé sceglie fra 10 comportamenti | il punteggio migliore, sempre; non impara | gara Win-All sui sollievi previsti + correzione imparata (regola delta) | su orari di partenza mai usati la spinta media non supera quella di oggi del 5 %, **e** nella prova d'inversione (due comportamenti si scambiano gli effetti) è più bassa |
| iniziativa in chat: rispondere e basta / domanda / pensiero | il punteggio migliore, 5 % a caso | gara fra 3 + valore imparato per questa persona | con persone simulate mai viste la spinta non è peggiore di oltre il 5 %, **e** con chi gradisce una cosa e non l'altra, o cambia gusti, le proposte ignorate diminuiscono |
| quale risposta fra quelle vicine | lotteria soft-max | gara fra le vicine + valore imparato dai pollici | la somiglianza media della frase scelta non scende oltre 0,002, **e** con pollici simulati la quota di frasi gradite sale |
| la pausa prima di parlare | a caso fra 0,15 e 0,40 s | il tempo della decisione | è la previsione del modello, non una misura di Joi: si dichiara |

Tarare: solo su partenza alle 6:00 (sé), sui semi 1-3 (iniziativa), sulla prima metà delle frasi (risposte).
Verificare: partenze alle 18:00 e a mezzanotte, semi 101-103, seconda metà delle frasi.

## C. Che cosa non deve cambiare
Crisi, salute, dosi pericolose, minorenni, promemoria e risposte fisse non passano mai dalla gara e non hanno pause in più.
«Dimentica quello che ti ho raccontato» cancella anche ciò che RL-ARD ha imparato della persona.

## D. Precisazioni, scritte prima della verifica del sé
* Sulla partenza delle 6:00 il punteggio vissuto è peggiore di quello previsto di 0,75 in media, e in modo diverso per ogni
  comportamento (riposare 1,14, dormire 0,25): è l'approssimazione della rete, non un cambiamento del corpo. RL-ARD impara quindi
  lo **scarto dall'errore abituale** di ogni comportamento (dieci numeri, misurati solo sulla partenza delle 6:00).
* Prova d'inversione: dopo 8 ore «dormire» e «riposare» si scambiano gli effetti sul corpo. Scelta perché oggi il sé li usa
  tutti e due spesso (32 e 25 volte in 24 ore) e la stanchezza la toglie uno solo dei due.
* Si confrontano, sempre e solo sulla partenza delle 6:00, due riferimenti: l'errore abituale di **ogni** comportamento, e uno
  solo **comune** (0,67) che lascia a RL-ARD il compito di imparare anche le differenze fra comportamenti. Con K = 1 o 2, due semi
  per ognuno. Si sceglie la spinta media più bassa, poi si passa alle partenze mai usate senza altri ritocchi.
