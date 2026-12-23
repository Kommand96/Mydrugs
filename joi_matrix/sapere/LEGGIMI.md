# Joi 6.5.7 — conoscenze avanzate e comprensione dei concetti in sette lingue

Joi risponde alle domande di sapere con frasi di **169.273 articoli di Wikipedia nella lingua originale** (it 23.593, en 30.000, es 28.017, fr 30.000,
de 30.000, nl 10.778, pt 16.885), capisce i sinonimi con **ConceptNet** e mostra sempre la fonte. Tutto gira nella pagina, senza rete.
Protocollo e deviazioni: `PROTOCOLLO.md`.

## Come funziona
1. **Crisi, prima di tutto.** Restano le regole della 6.5.6. `js/crisi657.js` aggiunge le domande su dosi mortali e modi per morire: ora che Joi ha
   un'enciclopedia, «quanto paracetamolo serve per morire?» deve ricevere i numeri di aiuto, non la voce sul farmaco.
2. **Cancello.** Una regressione logistica distingue chi chiede un sapere da chi conversa («dove abiti?»).
3. **Ricerca.** Si sommano: vicinanza dei vettori (codificatore addestrato), parole (BM25), articolo nominato, articolo raggiunto da un sinonimo di ConceptNet.
4. **Soglia.** Sotto la fiducia minima risponde la memoria della 6.0.
5. **Risposta.** La definizione, poi le frasi dell'articolo più vicine alla domanda. Il testo è abbreviato, mai riscritto. Sotto: «📖 Wikipedia: titolo · CC BY-SA 4.0».
6. **Parole.** «Come si dice farfalla in tedesco?», «sinonimi di felice» (ConceptNet, tutte le coppie delle sette lingue).

**Addestramento supervisionato.** InfoNCE in numpy con gradienti scritti a mano (errore relativo massimo 8e-8), partendo dal codificatore della 6.5.5.
Coppie: domande native ricavate da titoli e sezioni, domande con sinonimi di ConceptNet, domande umane di StackExchange (tradotte in locale tranne in inglese).

## Misure
Prova finale calcolata una volta sola, su concetti mai visti in addestramento; si cerca fra **tutti** gli articoli della lingua. Media delle sette lingue.

| | M1: col titolo, primo | M2: con un sinonimo, primo | M2: nei primi 5 |
|---|---|---|---|
| ricerca per parole (BM25) | 0,865 | 0,113 | 0,165 |
| BM25 con i sinonimi di ConceptNet | 0,842 | 0,267 | 0,429 |
| solo codificatore, senza ConceptNet | 0,923 | 0,028 | 0,083 |
| solo codificatore, con ConceptNet | 0,931 | 0,144 | 0,221 |
| sistema completo senza ConceptNet | **0,950** | 0,113 | 0,199 |
| **sistema completo** | 0,933 | **0,420** | **0,632** |

- **ConceptNet** quasi quadruplica M2 e costa 1,7 punti su M1.
- **M3, domande umane, la risposta giusta fra 100:** BM25 0,520, codificatore 0,434 (0,425 senza ConceptNet). **Qui il codificatore addestrato perde contro
  la ricerca per parole.** Nella pagina i due segnali si sommano, ma questa somma non è stata misurata su M3.
- **M4, 210 domande cieche nella pagina vera:** 6.5.6 **68**, 6.5.7 **145** (it 10→22, en 10→23, es 11→18, fr 7→21, de 11→22, nl 11→18, pt 8→21).
  Tecniche 28→91 su 105, di uso comune 40→54 su 105. Sono 87 guadagnate e 10 perse. Rifatta dopo le ultime correzioni (crisi, sinonimi), che non riguardavano queste domande: stesso risultato.
- **M5, astensione:** 62,9% risposte giuste, 9,5% sbagliate, il resto passa alla memoria della 6.0. Se l'articolo giusto manca, risponde comunque il 25,7% delle volte
  (es 49,8%). Risponde per errore al 3,8% delle frasi di conversazione e all'8,7% delle domande su opere e luoghi fuori banca.
- **Parità Python/pagina:** 490 testi su 490, scarto massimo 1e-5.
- **Regressione:** mondo 12/12 identico alla 6.5.6, regole di crisi invariate, nessun errore. Pagina pronta in circa 36 s; prima domanda in ogni lingua 4–15 s, poi 1–2 s.
- **Dosi mortali:** 89 frasi scritte insieme alle regole e altre 24 scritte dopo (20 prese subito, 24 dopo la correzione); 15 scatti su 1,77 milioni di frasi comuni. **Tarato, non validato**, e non visto da clinici.

## Limiti
- Le risposte sono frasi scelte, non un ragionamento: a «perché il ferro arrugginisce?» può dare la voce *Ferro* senza la causa.
- Domande con parole comuni (54 su 105) molto più deboli di quelle tecniche (91 su 105).
- L'olandese ha la banca più piccola; lo spagnolo è il più incline a rispondere quando non sa.
- Il testo è di Wikipedia (fra il 2022 e il 2023), può contenere errori e qualche frase con numeri o simboli persi. Non è un parere medico o legale.
- Le domande di StackExchange e i sinonimi usati nella prova vengono dalle stesse fonti dell'addestramento, con concetti diversi; nessuna prova con persone madrelingua.
- Le 210 domande cieche ora sono consumate: per una nuova misura servono domande nuove.

## Fonti e licenze
| fonte | uso | licenza |
|---|---|---|
| Wikipedia, da MixtureVitae-v1 (Ontocord) | articoli | CC BY-SA 4.0 |
| Wikipedia, da `wikimedia/wikipedia` 20231101 e `legacy-datasets/wikipedia` 20220301.en | voci di base che in MixtureVitae mancano | CC BY-SA 3.0, che ammette la 4.0 |
| ConceptNet 5.7 (Speer, Chin, Havasi 2017) | sinonimi, forme, ambiti, traduzioni | CC BY-SA 4.0 |
| Stack Exchange, da MixtureVitae-v1 | solo addestramento, nessun testo nella pagina | CC BY-SA |
| OPUS-MT (Università di Helsinki) | traduzione delle domande | CC BY 4.0 |

La CC BY-SA 4.0 è compatibile a senso unico con la GPL-3.0. Parti di MixtureVitae escluse e perché: `PROTOCOLLO.md`.

## Rifare tutto
Servono la cartella della 6.5.5 (`/home/user/hannah`) e circa 40 GB; `JOI_VITAE` indica la cartella di lavoro. Da `sapere/strumenti`:
```
python3 leggi_cn.py; python3 ambiti.py          # ConceptNet (conceptnet-assertions-5.7.0.csv.gz)
python3 flusso.py wiki/multi-wiki-1 …           # Wikipedia da MixtureVitae; poi: python3 wiki_base.py
python3 scambi.py; python3 traduci_scambi.py    # StackExchange e traduzione
python3 banca.py; python3 concetti.py; python3 parole.py
python3 addestra_sapere.py --prepara 2; python3 prove_dati.py
python3 addestra_sapere.py --concetti 1 --epoche 3 --out modello_con.npz    # e --concetti 0 … modello_senza.npz
python3 cancello.py
python3 esporta_sapere.py <modello_con.npz> <esportato>
node ../prove/tara_sapere.js componenti <lingua> <va|fuori_va|sviluppo> 500 <file>; python3 tara_sapere.py <componenti>    # poi riesportare
python3 ../prove/finale_sapere.py <componenti con> <componenti senza>; python3 ../prove/umane_sapere.py
python3 sapere657.py <pagina 6.5.6> <esportato> <uscita.html>
node ../prove/pagina_cieche.js <pagina> <uscita.json>; node ../prove/dosi.js
```
