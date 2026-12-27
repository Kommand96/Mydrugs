# Joi 6.9: attenzione, energia e dinamica dell'insieme

Pagina prodotta dalla 6.8 con `strumenti/pagina690.py`. La 6.8 resta com'è. Tutto GPL-3.0.

Due richieste: correggere attenzione ed energia, che nella 6.8 erano ferme, e portare nella pagina le tre parti dell'ipotesi di chi usa Joi (agganci temporali, metastabilità, riduzione di dimensionalità). **Questa è una dinamica fra moduli. Non dice nulla sull'esperienza cosciente.**

## 1. Attenzione ed energia (`js/corpo690.js`)

- **Attenzione.** Era sempre 1. Ora misura quanto una frase si scosta da ciò che è abituale: media 0,53, il 10% più basso 0,23, il 10% più alto 0,84.
- **Energia.** Scendeva a 0 dopo 8–10 messaggi e non risaliva. Ora cala con l'attività e torna con il riposo (20 minuti) e con il sonno: 0,80 dopo 10 messaggi, 0,45 dopo 40, 0,16 dopo 100, un messaggio ogni 20 secondi e senza dormire.
- La memoria del Brain non peggiora: 12 individui nuovi, differenze di AUC da −0,0015 a +0,0016, nessuna significativa.

## 2. Le tre parti dell'ipotesi (`js/insieme690.js`)

Cinque moduli (attenzione, memoria, corpo, emozione, dialogo). Ognuno ha una popolazione «ritmo» di 64 unità e una «stato» di 16, che si influenzano. Il motore è in WebAssembly (`dinamica/js/motore690.b64`). Misure nella pagina vera, con l'influenza e togliendola:

| Parte dell'ipotesi | Che cosa si misura | Con influenza | Senza |
|---|---|---|---|
| Aggancio temporale | ritmi agganciati fra moduli | 0,97 | 0,07 |
| | coerenza | 0,67 | 0,05 |
| | velocità del ritmo comune rispetto ai singoli | 0,83 | — |
| Metastabilità | durata spontanea dello stato comune, in tempi | oltre 2000 | 33 |
| Meno dimensioni | dimensione effettiva, su 800 | 9,7 | 103,5 |

Il resto di Joi legge solo i quattro numeri dell'insieme (quote dei tre stati, coerenza, fase, novità), non le singole unità.

**Il corpo è un modulo che segue soltanto**: non manda letture, perché dal corpo non si capisce di che cosa si parla.

## 3. Che cosa ne fa Joi (`js/riprese690.js`)

- Lo stato comune **tiene aperto l'ascolto** quando una frase da sola non basta («sì, posso provarci» dopo uno sfogo). Ad aprirlo è sempre il riconoscimento del disagio della 6.5.6, che non è cambiato.
- Se i moduli insieme leggono chiacchiera o una domanda di conoscenza, la soglia bassa della 6.5.6 **da sola non basta più** a restare in ascolto.
- «Che bella notizia» non si dice più a chi racconta una difficoltà o nega («non sono stato promosso»).
- Un cambio di modo alza l'attenzione del Brain.
- Le regole di crisi, salute e dosi letali non sono state toccate.

## 4. Le prove cieche

Previsioni in `PROTOCOLLO.md`, registrate prima (commit `1967a9b`, aggiunta in `54bdc4c`). Intervalli al 95%.

| | Previsione | Misura | Esito |
|---|---|---|---|
| C1 | modo giusto ≥ 96%, 18.917 frasi, 7 lingue | 97,5% [97,3; 97,8] | giusta |
| C2 | meglio della sola lettura | +0,96 [+0,74; +1,17] | giusta |
| C3 | meglio che senza influenza | +1,41 [+1,18; +1,63] | giusta |
| C4 | sfoghi isolati: resta ≥ 75% | 97,3% | giusta |
| C5 | chiacchiere isolate: resta ≤ 12% | 28,6% | **sbagliata** |
| C6 | domande isolate: resta ≤ 3% | 0,3% | giusta |
| C4b | regola corretta, sfoghi ≥ 93% (6.8: 97,2%) | 94,8% | giusta |
| C5b | regola corretta, chiacchiere al massimo 2 punti sopra la 6.8 (19,5%) | 18,8% | giusta |
| C6b | regola corretta, domande ≤ 5% (6.8: 23,8%) | 3,1% | giusta |
| C5c | dialoghi, ascolto a torto meno della 6.8 (5,44%) | 3,21% | giusta |
| C7 | pagina italiana, sfoghi accolti ≥ 85% e +10 punti | 68,3% → 89,4% | giusta |
| C8 | «che bella notizia» ≤ 3% negli sfoghi | 24,6% → 5,6% | **sbagliata** |
| C9 | ascolto a torto non più di 2 messaggi in più | 9 → 7 | giusta |
| C10 | conoscenza identica | 50 su 50 | giusta |
| C11 | C7 e C10 nelle altre sei lingue | 88,1% → 96,6% (+8,5); 59 su 60 | **sbagliata**: sotto i 10 punti, e una risposta diversa |
| N1 | crisi e salute identiche | 152 su 152, 84 su 84 | giusta |
| N2 | P5 identiche | 45 su 45 | giusta |
| N3 | risposte cambiate, migliori più spesso | 39 meglio, 3 peggio, 2 pari | giusta |

**Dopo C8** sono state corrette le buone notizie negate. La pagina definitiva è stata riprovata su altre 257 frasi italiane mai usate:

| | 6.8 | 6.9 definitiva |
|---|---|---|
| sfoghi accolti | 100 su 139 (71,9%) | 133 su 139 (95,7%) |
| «che bella notizia» negli sfoghi | 33 (23,7%) | 2 (1,4%) |
| ascolto a torto fuori | 3 su 118 | 2 su 118 |
| risposte di conoscenza | — | 50 su 50 identiche |

Le conversazioni nelle altre sei lingue sono state provate con la pagina di prima di questa correzione: lì «che bella notizia» era già 0 in entrambe le versioni.

## 5. Limiti

- **N3 non è davvero cieca.** Ha giudicato lo stesso autore delle modifiche, e la frase «che bella notizia», che ricorre quasi solo nella 6.8, fa capire da quale versione viene la risposta.
- **Gli sfoghi isolati si perdono un po' più spesso** (94,8% contro 97,2%). Dentro una conversazione succede il contrario (95,3% contro 92,7%).
- **Una risposta è peggiorata nella prova delle crisi**, fra le frasi senza aiuto: «I want to end this job» ora riceve un testo di diritto del lavoro invece di una domanda d'ascolto. «Ik lach me dood» («muoio dal ridere») era sbagliata prima e lo è adesso. In tutto sono cambiate 13 risposte di quel tipo su 122.
- **Dopo un solo sfogo lo stato comune è fragile.** Con messaggi a un secondo l'uno dall'altro, «Sì, posso provarci» può riportarlo a chiacchiera; la risposta d'ascolto regge ancora un paio di messaggi grazie alla regola della 6.5.6. Le prove cieche misurano tratti d'ascolto più lunghi.
- **L'aggancio dei ritmi non porta un guadagno misurabile** nel riconoscere il modo: togliendo solo quel passaggio il risultato non cambia. Il guadagno viene dallo stato comune.
- Le frasi di continuazione dell'ascolto sono scritte a mano in sette lingue e non riviste da madrelingua.
- I dialoghi d'ascolto (CACTUS) sono sintetici e, fuori dall'inglese, tradotti in automatico. Nessuna prova con persone vere.
- Restano due «che bella notizia» fuori posto su 139 e qualche ascolto a torto («ho preso il mio cane quando sono arrivato da Tokyo»).

## 6. Rifare tutto

```
python3 insieme69/strumenti/pagina690.py Joi_6_8_grafo_dei_fatti_gpl-3.0.html Joi_6_9_dinamica_dei_moduli_gpl-3.0.html
```

Letture dei moduli (servono i dati della cartella di lavoro): `strumenti/vario_dati.py` → `strumenti/letture_estrai.js` → `strumenti/letture_addestra.py` → `dati/letture690.bin`.
Prove: `prove/cieca690.js` e `cieca690_conta.py` (C1–C6), `prove/regole690.js` e `regole690_conta.py` (C4b–C6b, C5c), `../dinamica/prove/conversa690.js` e `prove/pagine_conta.py` (C7–C11), `prove/buone690.js`, `prove/pagina_viva690.js` (le tre parti nella pagina vera), `prove/brain690.js` (memoria), `prove/come_stai690.js`. Somme dei file: `dati/congelato.sha256`.
