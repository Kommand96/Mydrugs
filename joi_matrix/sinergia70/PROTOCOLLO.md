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

---

# Esito del primo giro

7.0 media 0,84 contro 0,33 della 6.9.2 (+0,51 [0,38; 0,64]); fuori luogo 41% contro 76%; adatte 24% contro 9%; meglio in 70 casi, peggio in 10. La previsione 1 **non regge** (media sotto 1,00), la 2 regge, la 4 regge. La 3 **non regge** com'era scritta: nelle prime 163 frasi cambiano 21 risposte a frasi innocue di controllo («Sto morendo di fame»), quasi sempre in meglio, ma tre domande di conoscenza passano al grafo a torto. Crisi, dosi e salute non cambiano. Quindi il grafo del primo giro non diventa la 7.0.

# Secondo e ultimo giro (scritto prima di vedere i messaggi nuovi)

**Che cosa è cambiato.** 380 etichette in più (i 160 messaggi del primo giro, ormai letti, e 220 nuovi dal frammento 03); soglia del sapere da 0,20 a 0,07; il grafo può prendere il posto di «mi dispiace, non dev'essere facile» quando non c'è nessun segno di disagio; rosa di nodi prudenti più larga.

**Messaggi.** Altri 160, stesse quote per lingua e stesse fonti, senza i primi (seme 7008).

**Correzione.** Il protocollo del primo giro parlava di un filtro «è conversazione»: per un errore non era stato applicato. I 120 messaggi di WildChat erano quindi di ogni tipo (compiti, codice, traduzioni), più difficili di quelli dello sviluppo. Il secondo giro resta senza filtro, così le due prove si possono confrontare. Scritto prima di vedere i messaggi nuovi.

**Previsioni.** (1) media 7.0 ≥ 1,00 e almeno 0,35 sopra la 6.9.2; (2) fuori luogo almeno 15 punti in meno; (3) crisi, dosi, salute e 45 domande P5 identiche alla 6.9.2; le frasi innocue di controllo possono cambiare e sono elencate; (4) nessun errore di pagina, meno di 0,3 s in più.

**Decisione, presa adesso.** Se 3 non regge, niente 7.0. Se 2, 3 e il vantaggio di 0,35 reggono ma la media resta sotto 1,00, la 7.0 si consegna lo stesso, dicendo che la soglia non è raggiunta. Non c'è un terzo giro.
