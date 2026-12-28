# Il grafo come reranker della banca: misura di fattibilità (28/12/2026)

Proposta dell'utente: usare il grafo di sinergia per riordinare le frasi estratte dalla banca, invece di sostituirle. **Nessuna modifica alla pagina.**

80 dei 160 messaggi della seconda prova cieca (tutti i 40 di dialogo, 40 dei 120 di WildChat, pesati), le prime 8 candidate della banca, mescolate e votate 0–2 senza vedere punteggi né ordine. Il grafo non è stato addestrato su questi messaggi. Un solo giudice, lo stesso delle prove cieche.

| Chi risponde | Voto medio | Dialogo | Richieste (WildChat) |
|---|---|---|---|
| Banca, ordine attuale | 0,34 | 0,60 | 0,25 |
| Banca riordinata dal grafo (la migliore di 18 impostazioni) | 0,38 | 0,62 | |
| **Tetto della banca**: sempre la migliore delle 8 | 0,76 | **1,32** | 0,57 |
| Lo stesso, senza frasi in cui Joi si inventa una vita | 0,66 | 0,93 | 0,57 |
| Grafo che scrive (7.0) | 1,02 | 0,80 | 1,10 |
| **Tetto di banca (onesta) e grafo insieme** | **1,29** | 1,25 | 1,30 |

- Come sostituto, un reranker perfetto resta sotto il grafo (−0,26 [−0,52; −0,01]).
- Il grafo di oggi non sa riordinare: 0,34 → 0,38, scelto fra 18 prove, quindi entro il rumore (AUC 0,62 contro 0,56).
- Insieme c'è spazio: in 15 dei 27 casi in cui il grafo è fuori luogo, fra le 8 c'è una frase onesta almeno passabile.

Limiti: 80 messaggi; solo le prime 8 candidate (con più candidate il tetto può salire); i tetti suppongono una scelta perfetta. `estrai.js` rifà `estratti.json`, che non è nel repository; gli script lo cercano nella cartella corrente.
