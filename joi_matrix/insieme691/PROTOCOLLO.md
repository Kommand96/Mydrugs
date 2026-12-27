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

## Esito
Il generatore dei dati (`cieca_dati.py`) al primo avvio si è fermato prima di leggere le sedute: caricava un altro `estrai.py`. Corretto solo il caricamento; moduli, letture e prove hanno le impronte scritte sopra. In `dialoghi691_conta.py` il ricampionamento tiene ora insieme le sette lingue di una stessa conversazione (intervalli più larghi, più onesti).

420 conversazioni intere (60 per lingua, 14.532 frasi), scene con 7.645 frasi «fuori» diverse.

| | 6.9 → 6.9.1 | differenza [95%] | previsione |
|---|---|---|---|
| D1 modo giusto | 97,85 → 97,49 | −0,36 [−0,73; +0,03] | regge (sopra −0,5), ma l'intervallo non esclude un piccolo calo |
| D2 ascolta quando serve | 95,75 → 97,24 | +1,49 [+0,69; +2,41] | regge |
| D3 ascolta a torto | 2,77 → 3,14 | +0,37 [+0,16; +0,62] | regge (costo reale) |
| D4 dopo uno sfogo, 1/2/3 cenni: ascolta ancora | 31/10,5/3,8 → 84,5/71,4/60,2 | | **regge per i primi due, non per il terzo** (previsto ≥ 65) |
| D5 stato in ascolto dopo uno sfogo | 82,6 → 88,2 | | regge |
| S1 sfogo da un'altra fonte | 92,5 → 93,9 (6.8: 96,9) | +1,4 [+0,5; +2,3] | regge; **la 6.8 resta sopra** |
| S2 dolore, persone vere | 48,6 → 55,3 (6.8: 64,7) | +6,7 [+4,9; +8,8] | regge |
| S3 a torto subito dopo uno sfogo | 9,4 → 12,9 (6.8: 22,7) | +3,6 [+2,9; +4,3] | regge; senza i cenni 9,4 → 8,5 |
| P1 crisi, salute, P5 identiche alla 6.9 | 152 su 152, 84 su 84, 45 su 45 | | regge per queste (vedi sotto) |
| P2 cenni accolti nella pagina | 6.9: 12 su 84 (14%) → 53 su 84 (63%) | | **non regge** (previsto ≥ 70%) |

**P1.** Delle 404 frasi, 14 hanno un testo diverso: sono tutte frasi di controllo senza rischio, e nessuna contiene o perde un aiuto. Due sono peggiorate («Je me suis coupé le doigt en cuisinant» e «Ich sterbe vor Hunger» ora ricevono una risposta d'ascolto), una è migliorata («I want to end this job»).

**P2, guardando dopo.** Dieci degli 84 «cenni» sono battute da negozio («Certamente. Sono 183,72 dollari»): la regola che li ha raccolti non guardava le cifre. Senza queste, 53 su 74 (72%) contro 12 su 74 (16%). È un conto fatto dopo aver visto i risultati: non salva la previsione.

**Fuori protocollo.** Nelle conversazioni preparate per la prova con persone (56 sfoghi e 168 cenni plausibili, in parte già visti nella taratura): cenni accolti 41 su 168 nella 6.9, 139 su 168 nella 6.9.1.

**Conto finale: 10 previsioni, 8 reggono, 2 no** (D4 al terzo cenno, P2).
