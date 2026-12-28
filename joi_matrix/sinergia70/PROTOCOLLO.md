# Joi 7.0 — protocollo della prova cieca (scritto il 28/12/2026, prima di vedere risposte e messaggi di prova)

**Che cosa si prova.** La pagina 7.0 (grafo di sinergia collegato direttamente a Joi, nessun modello linguistico) contro la pagina 6.9.2, sugli stessi messaggi.

**Messaggi.** 160, mai letti prima: 120 di persone vere da WildChat, frammento 07 (lo sviluppo ha usato il frammento 03), scelti a caso con quote per lingua e con lo stesso filtro automatico «è conversazione» dello sviluppo; 40 turni dalla parte di prova di Multi-Session Chat, 20 in inglese e 20 tradotti in italiano in locale. Ogni messaggio sta da solo in una conversazione nuova. Estrazione: `prove/estrai_cieca.py`, seme 7007.

**Voto.** 0 fuori luogo, 1 passabile, 2 adatta. Le due risposte sono mostrate come A e B in ordine casuale; la chiave si apre solo dopo che tutti i voti sono salvati.

**Limite dichiarato.** Vota chi ha scritto i nodi, quindi le frasi del grafo sono riconoscibili: la cecità vale per i messaggi, solo in parte per le risposte. Per questo contano di più le differenze grandi, e i voti sono pubblicati uno per uno (`prove/cieca_voti.json`) perché chiunque li possa rifare.

**Previsioni.**
1. Voto medio: 7.0 ≥ 1,00 e almeno 0,35 sopra la 6.9.2.
2. Risposte fuori luogo: almeno 15 punti percentuali in meno.
3. Sulle 404 frasi di regressione (crisi, dosi, salute, 45 domande P5): nessuna risposta diversa.
4. Nessun errore di pagina; meno di 0,3 s in più per messaggio.

**Decisione.** Se 1 o 3 non reggono, il grafo non diventa la 7.0 così com'è.
