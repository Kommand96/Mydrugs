# Idee da bioinformatica e neuroscienze per ripartire dalla 6.9.2 (28/12/2026)

Prove rapide sui 640 candidati della banca votati in `sinergia70/prove/reranker` (80 messaggi della seconda prova cieca, un solo giudice). **Esplorative, non validate; nessuna pagina modificata.** Numeri in `esito.txt`. `bio.py` va lanciato nella cartella con `estratti.json`, `voti.txt`, `ordine.json`, `scelti.json` e `misura.py`.

| Idea | Misura | Esito |
|---|---|---|
| Sé / non-sé (sistema immunitario): riconoscere le frasi in cui Joi si inventa una vita | AUC fuori campione 0,90 con 183 esempi; togliendone il 90% si perde il 30% delle buone | **promettente**, servono più etichette |
| Parlare o trattenersi (gangli della base), con le sole letture della banca | AUC 0,72 (solo coseno 0,74): tenendo l'81% delle buone si ferma il 46% di quelle fuori luogo | utile come primo pezzo, da solo non basta |
| Consenso fra i candidati (allineamento multiplo) | AUC nel messaggio 0,60 contro 0,56 | piccolo, entro il rumore |
| Statistica di BLAST (E-value, fondo per frase, CSLS) | AUC nel messaggio 0,47 contro 0,56 | **scartata**: peggiora |

Nella 6.9.2 quale modulo risponde lo decide una catena fissa di «se… altrimenti»: sui 160 messaggi della prova cieca quasi ogni ramo è fuori luogo (banca 23 volte su 26).
