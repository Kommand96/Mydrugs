# Joi 6.8: protocollo della prova cieca

Scritto prima di aprire le domande. Da qui in poi non si cambiano più reti, soglie né regole della 6.8. Ogni prova si apre una volta sola e si riporta comunque vada.

## Che cosa si confronta

La 6.7 com'è stata consegnata e la 6.8 congelata (somme sha256 in fondo), nella stessa catena in Node che usa la pagina (`prove/nodo680.js`: capire, fatti, lettura dei testi, metacognizione, filo del discorso e, nella 6.8, la rete del grafo). La storia della conversazione è quella vera del dataset, uguale per tutte e due.

## Prove

| Prova | Domande | Lingue | Che cosa si misura |
|---|---|---|---|
| A. Domande intere | 360 di Mintaka, parte di prova, mai usate in nessuna fase | it, en, es, fr, de, pt (traduttori umani) | risposta giusta |
| B. Domande di seguito | 300 ricavate da altre domande di Mintaka mai usate: il nome della cosa è tolto o diventa un pronome (`ellissi.js`, seme nuovo) | come sopra | risposta giusta; la domanda completata nomina la cosa giusta |
| C. CANARD, parte di prova | tutte | en | la domanda completata nomina la cosa giusta; domande che si reggono da sole lasciate come sono |
| D. ConvQuestions, parte di prova, se il sito si può raggiungere | tutte con i soli fatti e la rete del grafo; 240 con la catena intera | en | risposta giusta |

Le domande sono scelte da un seme fisso (`strumenti/cieche680.py`), senza guardarle.

## Misure

- **Misura principale**: risposte giuste con il metro largo già usato per P1–P5 (`lettore/prove/valuta.js`, `giusta`), 6.8 meno 6.7, sulle stesse domande, con intervallo al 95% per ricampionamento delle conversazioni (2000 volte). Si riporta anche il metro severo (`stretta`).
- **Seconde misure**: risposte sbagliate dette; precisione di quelle dette «sicure».
- Un miglioramento si dice tale solo se l'intervallo non comprende lo zero. Se lo comprende si scrive «nessuna differenza dimostrata».

## Limiti noti prima di cominciare

- Il nederlandese non ha più domande umane mai usate: resta fuori dalla prova cieca.
- In B la domanda è di una persona ma l'ellissi è fatta da un programma, lo stesso che ha preparato parte dei dati di addestramento: è una prova sul mondo, non sul modo di accorciare le frasi. Quella vera, sul modo di parlare delle persone, è C (e D).
- In C la cosa giusta è riconosciuta dal collegatore di Joi: dove non la trova, la domanda non conta per nessuna delle due versioni.
- La fiducia della rete del grafo è tarata su domande di sviluppo già viste. La regola «chi è in carica ora» non è tarata su esempi.

## Somme sha256 dei pezzi congelati

```
7102d16fc02f350a4d27315a599e3a43573ed2efc1853a9b17b3d35856cc2ad2  grafo68/dati/filo680.bin.gz
ce2a41ce26679dee030754d3a1c0f8d06a48b3446a53438e29fef0fd3490898d  grafo68/dati/grafo680.bin.gz
7ee993f560713003bd3cb9dd7a8dbc2e75b2ad610cef2f37baf9d2c3af1b8b2a  grafo68/js/grafo680.js
46ed685347483c5b9adbf6a6fd6665ba8c22a35254e3b97f8dcbf3e29cd3f94f  grafo68/js/ripasso680.js
be87b0ca232516fe5117d3809f86eb811d72567ba0bad0389aba4c93f3f68e11  grafo68/strumenti/innesti680.json
5c5ff29389f795cf5f62400329d34c0f316a1e1cc08e554e963ac75fe31f1f67  grafo68/strumenti/cieche680.py
3ffba6719802e15f993788f309f3f46fa326cd75343849daee184154d7952241  grafo68/strumenti/canard_cieca.py
c3ab0183f9f085fe337d91f26ab94bc9240bb2321e54d3084a31a5b92b0031d4  grafo68/strumenti/canard.js
d67bd3a9ce64e44771971a13537f70a421e779b6ce6e7c89eddc1f442c63a9c9  grafo68/strumenti/ellissi.js
ddba7c11254fff00a564d45ea17dd73cf4386a8e1c2917a1299cfc98f150565b  grafo68/prove/cieca.js
a42d6bbac813b97498836a423a8c81d671b3a12503384cdd59bc370750fd187d  grafo68/prove/cieca_conta.py
f83fa12e0d91404d550b260ed9f6e50952e723385faa893f91e9db0efe430b97  grafo68/prove/nodo680.js
ca08c17c3fb63be123aaca255f94875fa040e27d83278b1f2a5f543826a75742  reti67/js/filo670.js
ff84d1e463e2967032878ba6af9886d1efa8296ee47915e3c3a2d9197016a5bb  reti67/dati/filo670.bin.gz
```

Per riferimento, sullo sviluppo (168 domande di seguito, 12 per lingua e genere, catena intera): ConvMix 26,2% → 29,8%, ellissi 33,3% → 35,7%; risposte sbagliate 33,3% → 36,9% e 21,4% → 28,6%, quasi tutte dette al livello «debole» («non lo so di preciso…»).

## Dopo l'apertura

- A, B, C e D aperte una volta sola, con i pezzi qui sopra (ricontrollati prima di D). Esiti in `LEGGIMI.md`, sezione 3.
- B: le domande adatte erano 154, non 300. D: `strumenti/convquestions_cieca.py`, scritto dopo il congelamento perché il formato del dataset non si conosceva; senza guardare le domande.
- Dopo A, B e C ho provato una regola di prudenza contro le domande intere completate a torto, sullo sviluppo: non conveniva, scartata. La versione consegnata è quella congelata.
