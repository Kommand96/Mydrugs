# Idee da bioinformatica e neuroscienze per ripartire dalla 6.9.2 (28/12/2026)

Prove rapide sui 640 candidati della banca votati in `sinergia70/prove/reranker` (80 messaggi della seconda prova cieca, un solo giudice). **Esplorative, non validate; nessuna pagina modificata.** Numeri in `esito.txt`. `bio.py` va lanciato nella cartella con `estratti.json`, `voti.txt`, `ordine.json`, `scelti.json` e `misura.py`.

| Idea | Misura | Esito |
|---|---|---|
| Sé / non-sé (sistema immunitario): riconoscere le frasi in cui Joi si inventa una vita | AUC fuori campione 0,90 con 183 esempi; togliendone il 90% si perde il 30% delle buone | **promettente**, servono più etichette |
| Parlare o trattenersi (gangli della base), con le sole letture della banca | AUC 0,72 (solo coseno 0,74): tenendo l'81% delle buone si ferma il 46% di quelle fuori luogo | utile come primo pezzo, da solo non basta |
| Consenso fra i candidati (allineamento multiplo) | AUC nel messaggio 0,60 contro 0,56 | piccolo, entro il rumore |
| Statistica di BLAST (E-value, fondo per frase, CSLS) | AUC nel messaggio 0,47 contro 0,56 | **scartata**: peggiora |

Nella 6.9.2 quale modulo risponde lo decide una catena fissa di «se… altrimenti»: sui 160 messaggi della prova cieca quasi ogni ramo è fuori luogo (banca 23 volte su 26).

## Seconda parte della ricerca (28/12/2026) — cartella `ricerca2/`

Stessi 80 messaggi (40 per lo splicing), un solo giudice, sola lettura della 6.9.2. **Esplorativa, non validata.** Media 0–2, messaggi di WildChat pesati tre volte come nella prova cieca.

| Domanda | Misura | Esito |
|---|---|---|
| Un arbitro PERFETTO fra i moduli della 6.9.2 quanto renderebbe? (`proposte.js`, `misura_prop.py`) | 0,38 contro 0,26 di oggi; con la banca 0,83 | **ridimensionato**: i moduli quasi mai hanno una risposta adatta da farsi scegliere |
| Saper riconoscere una richiesta che non si sa soddisfare (`limiti.py`) | 35 messaggi su 80 sono richieste; AUC 0,90, riconosciute 26 su 35, 3 scambi su 45. Ammettendolo: 0,26 → 0,69 [guadagno 0,30–0,56] | **il più utile**. Il valore 1 dato a «non so farlo» è un'ipotesi, non un voto cieco |
| Filtro «non-sé» con 527 etichette nuove (`nonse.py`) | AUC 0,89; lingua mai vista 0,83–0,96; togliendone il 90% si perde il 29% del resto | regge in tutte le lingue; **più etichette non lo migliorano** (prima 0,90 con 183) |
| Splicing: comporre la risposta con due pezzi di frasi diverse (`esoni.py`, `splicing.py`) | la migliore di 3 coppie 0,29, di 5 pezzi singoli 0,71, di 8 frasi intere 0,80 | **scartato**: i pezzi non stanno insieme |
| Un «quadro di te» ricavato nel sonno aiuta a scegliere la frase? (`sonno.py`, MSC, 4000 risposte vere fra 100) | MRR +0,000; il fatto singolo più vicino +0,0015 ± 0,0035 | **scartato** per scegliere le frasi; il controllo positivo dà solo +0,005, quindi la prova è poco sensibile |

Le etichette deboli di `limiti.py`: messaggi di WildChat mai letti contro turni di dialoghi fra persone. Gli 80 messaggi di prova non sono nell'addestramento.
