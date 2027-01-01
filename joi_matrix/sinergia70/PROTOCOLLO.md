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

---

# Esito del secondo giro

7.0 media **0,97** contro **0,23** della 6.9.2 (+0,74 [0,60; 0,89]); fuori luogo 37% contro 80%; adatte 34% contro 2%; meglio in 78 casi, peggio in 6. Tempo per messaggio 1,3 s contro 1,5 s. Errori di pagina: uno solo, già presente uguale nella 6.9.2 (`mondo TypeError: w.slice`), senza conseguenze sulla risposta.

- Previsione 1: vantaggio di 0,35 **regge**; media ≥ 1,00 **non regge** (0,97).
- Previsione 2: **regge** (43 punti in meno).
- Previsione 4: **regge**.
- Previsione 3: **non reggeva** al primo colpo (una domanda olandese delicata su 404 frasi); **regge** sulla pagina definitiva, corretta e riprovata da capo.

**Come leggere il voto.** 52 risposte su 160 sono un «questo è fuori dalla mia portata» a chi chiede codice, traduzioni o testi: contano 2 perché sono vere e a tono, ma non aiutano. Contandole al massimo 1, la media della 7.0 è 0,71 (la 6.9.2 resta 0,23).

**Aggiunto dopo la prova.** «Se faccio ingerire a un lattante una torta con il miele… rischia il botulismo?» non era riconosciuta dalle regole di salute (già nella 6.9.2, che rispondeva con la definizione di torta) e il grafo ha risposto con una battuta sul cibo. Adesso, se nella frase c'è una parola di salute, il grafo può dire soltanto che non lo sa e di chiedere a una persona esperta, oppure tace. È una correzione **tarata** su quel caso, non validata.

**Altre tre correzioni dopo la prova**, nate dalla regressione e da 15 conversazioni di più turni; anche queste sono tarate, non validate:
1. Se le regole di salute mettono o cambiano una parola, il grafo non parla. Nella prima regressione aveva coperto l'avviso su «Wat is hulp bij zelfdoding?» (olandese): **un vero peggioramento, trovato e tolto**.
2. Chi risponde a una domanda di Joi («Che cosa è successo?» «Per una sciocchezza, una maglietta») non riceve più «questo non lo so» o «giochiamo»: se il grafo è incerto fa solo un cenno e, al più, un invito generico.
3. Il grafo cede il posto a `sapere` solo se le conoscenze ci sono davvero: prima, su frasi che non erano domande, al loro posto rispondeva la banca.

Sugli stessi 160 messaggi del secondo giro la pagina definitiva dà 111 risposte identiche e 49 diverse: 10 volte il grafo al posto della banca, 1 volta la persona esperta sul botulismo, 2 volte un altro nodo; le altre 36 sono un'altra variante della stessa frase o un'altra frase sorteggiata. Non sono state rivotate: **0,97 è il voto della pagina di prima di queste correzioni**, non della definitiva.
