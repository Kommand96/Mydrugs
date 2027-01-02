# Joi 6.9.8 — protocollo delle misure cieche

Scritto il 2 gennaio 2027, prima di eseguirle. I parametri si congelano prima; i semi qui sotto non sono mai stati usati nella taratura.
Tutto il resto riportato altrove è «sviluppo»: semi usati per trovare i difetti e per tarare.

## A. Rialzarsi
- 24 cadute in piano: 12 da sdraiata con angolo di rotolamento a caso (0–360 gradi) e posizione a caso fino a 10 m dal centro, semi 10000–10011; 12 dopo una spinta vera di 0,25 s mentre è in piedi, direzione a caso, 300–600 N, semi 10100–10111.
- Riuscita: in piedi da sola e ancora in piedi 2,5 s dopo, guidata dal controllo normale. Il piano pensato si esegue nella stessa fisica della pagina.
- Tempo per pensare: 900 s di movimento immaginato per tentativo. Se non trova, un secondo tentativo con un altro seme: si riportano separatamente «al primo» e «entro il secondo».

## B. In piedi sui pendii
- 24 prove da 10 s: pendenza a caso fra 0 e 35 gradi, direzione della salita a caso, materiale a caso fra i nove, semi 10200–10223. Si riporta la riuscita per fasce di pendenza (0–15, 15–25, 25–35).
- Dove il pendio di traverso supera 11 gradi si mette rivolta a monte o a valle (`jv_verso`), come nella pagina: la direzione chiesta quindi può cambiare.
- Dove l'attrito del materiale è minore della tangente della pendenza nessuno può stare in piedi: queste prove si contano a parte.

## C. In piedi e in cammino sui sei terreni di prova
- Sei terreni con forma nuova (semi 10300–10305), 6 prove ciascuno: punto, direzione e meta a caso, 3 s in piedi e poi 1–2 m di strada. Si riportano «in piedi» e «arrivata».
- Come nella pagina: la strada la sceglie `sentiero698.js` (le mete a cui non c'è una strada percorribile non si estraggono), e Joi la pensa a tratti di sei passi prima di farla (`joi_strada`). Se si mette in piedi a cavallo di uno spigolo può spostarsi fino a 25 cm.
- C2. 12 camminate pensate di 1,5 m su piani inclinati, pendenza a caso 0–30 gradi, direzione della meta a caso, già voltata verso la meta se il pendio lo permette, semi 10250–10261. Nessun obiettivo prefissato: è una misura del limite.

## D. Rialzarsi sui terreni
- 12 cadute sdraiata su pendii di 5 e 10 gradi, direzione della salita a caso, semi 10400–10411, 900 s di pensiero, un tentativo. Nessun obiettivo prefissato: è una misura del limite.

- D2 (aggiunta il 2/1/2027 dopo avere letto D, prima di misurarla): 12 cadute vere sui sei terreni di prova con forma nuova (semi dei terreni 10500-10505), due per terreno, spinta di 300-600 N come in A, semi 10500-10511, 900 s di pensiero, un tentativo. Nessun obiettivo prefissato.

- D3 (aggiunta dopo avere letto D2, 3 su 12 al primo tentativo, prima di misurarla): per le nove cadute di D2 non risolte, fino ad altri tre tentativi con semi del pensiero +500, +1000, +1500, fermandosi al primo che riesce. Quattro tentativi sono un giro di pensiero nella pagina con tre aiutanti.

## E. Niente peggioramenti in piano
- 18 episodi lunghi e le misure della 6.9.7 (camminate singole, energia, 100 Hz) con semi 9900–9999: gli stessi numeri o migliori, entro il rumore.
- In piano senza terreno il cammino deve dare gli stessi risultati della 6.9.7 passo per passo.
