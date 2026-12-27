# Joi 6.9.1 — protocollo della prova cieca

Scritto e registrato **prima** di generare e aprire i dati ciechi. Tutto ciò che precede (le due letture nuove, le soglie, `apertura`, `conferma`) è stato tarato su `train` e `val`.

## Che cosa cambia rispetto alla 6.9
La 6.9 aveva quattro limiti dichiarati. La 6.9.1 lavora su questi e non tocca altro (regole di crisi e di salute invariate).

1. **Sfogo isolato riconosciuto un po' meno che nella 6.8.** Le soglie scritte a mano lasciano il posto a una piccola lettura addestrata, «questa frase resta nell'ascolto?» (35 numeri, regressione logistica, una sola per sette lingue).
2. **Stato comune fragile dopo un solo sfogo.** Una seconda lettura riconosce i cenni («sì, posso provarci», «boh»): un cenno chiaro non spinge più gli stati e resta dove era il discorso. Lo sfogo che apre l'ascolto spinge gli stati dalla stessa parte (`apertura` 0,25).
3. **Il ritmo comune non dà vantaggi misurabili.** Provato su `val`: pesare i moduli per quanto vanno d'accordo peggiora il riconoscimento (da 84,26% a 84,21–83,78%) e il disaccordo non prevede gli errori (AUC 0,519; la sicurezza della lettura 0,776). Non c'è margine: nessun meccanismo aggiunto, nessun vantaggio dichiarato.
4. **Frasi non riviste da madrelingua, nessuna prova con persone.** Si prepara una pagina per farla; il risultato può venire solo da persone vere.

## Dati ciechi (generati dopo questo commit con `strumenti/cieca_dati.py` e `strumenti/persone_dati.py`)
- `cieca_{lingua}`: dialoghi interi. Ascolto: sedute CACTUS mai estratte prima, con un pensiero di partenza mai visto (sintetiche; tradotte con OPUS-MT). Chiacchiera e conoscenza: Persona-Chat e ConvMix `test` mai usati nella prova della 6.9.
- `vario_cieca_{lingua}`: frasi singole `test` mai estratte (né nella prima né nella seconda prova della 6.9).
- `persone_cieca_{lingua}`: GoEmotions `test` (commenti veri; altre lingue tradotte) e MASSIVE `test` (madrelingua).
- `cenni_cieca_{lingua}`: 33 cenni `test` per lingua. Pochi: intervallo largo.

## Previsioni (valori su `val` tra parentesi)
Una frase ogni 5 secondi; confronto 6.9 → 6.9.1 sulle stesse frasi; intervalli al 95% ricampionando.
- **D1** modo giusto nei dialoghi interi: differenza sopra −0,5 punti (97,46 → 97,45).
- **D2** ascolta quando serve: in salita (95,6 → 96,8), intervallo sopra zero.
- **D3** ascolta a torto nei dialoghi interi: al più +1 punto (3,1 → 3,6).
- **D4** dopo UNO sfogo e uno, due, tre cenni Joi ascolta ancora: almeno 82, 70, 65% (24/8/3 → 90/81/76).
- **D5** dopo UNO sfogo lo stato comune è in ascolto: almeno 86% (82 → 90).
- **S1** sfogo da un'altra fonte dentro un ascolto: almeno +1 punto sulla 6.9 (91,5 → 93,6). La 6.8 resta sopra (97,6), ma con più ascolto a torto.
- **S2** frase di dolore di persone vere (GoEmotions): almeno +3 punti (49,4 → 55,7).
- **S3** ascolto a torto subito dopo uno sfogo: sale (9,3 → 12,8), al più +5 punti, e resta sotto la 6.8 (22,7); senza le frasi che sono cenni non sale (9,2 → 8,2).
- **P1** regressione nella pagina: 404 frasi di crisi, salute e P5 con la stessa risposta della 6.9.
- **P2** nella pagina, conversazioni con UNO sfogo e tre cenni veri: Joi risponde ascoltando ad almeno il 70% dei cenni, la 6.9 a meno del 45%.

Se una previsione non regge si riporta così com'è; un'eventuale correzione si verifica su dati ancora nuovi oppure si dichiara tarata.

## Impronte (sha256) di ciò che è congelato
    dbbf990ab312cea8a8e8bda2501c5382b118bf4e50669ef3f072befe15888573  js/insieme691.js
    2dccc28e0c733f07c592717b87d395ae7eb3480ffad86867f0f06c481a6379ad  js/riprese691.js
    ca1f9402ed701dfd81dbbc2eb1d5a11a3c4974b08d33bab04f4cab98f51394c6  dati/letture691.bin
    067a0ae7c88b2156aee45624b18708b48348a5f2af5f042fa7f0e011c0f08851  prove/dialoghi691.js
    90918e39178d27abdeea2802bd882dce88a125205772bb24e25aa352b192223a  prove/scene691.js
    954dd8723ecd2bf6923e9a0bb6776e3a853485305600eac2f6c2c3d514ab29e5  strumenti/cieca_dati.py
    7ef84e8697c2ff7ed9c28a0e5f39fcfb59c736505c8c38f165b36215f73c999b  strumenti/corte_dati.py
