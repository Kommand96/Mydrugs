# Joi 6.8: la rete del grafo e le domande di seguito

Pagina prodotta dalla 6.7 con `strumenti/pagina680.py`. La 6.7 resta com'è. Tutto GPL-3.0.

La 6.7 aveva cinque limiti dichiarati: risposte sbagliate alle domande di seguito, nazioni e città, nessuna prova davvero cieca, frasi tradotte in automatico, Brain che riparte da zero con un salvataggio vecchio. Qui c'è che cosa è cambiato per ognuno e che cosa resta.

## 1. La rete del grafo (`js/grafo680.js`)

Il modulo dei fatti conosce una quarantina di domande tipiche. Il grafo di Wikidata che sta nella pagina ha oltre trecento relazioni, e quasi tutte restavano mute.

- Una piccola rete (181.708 pesi, tre copie addestrate da semi diversi) legge la domanda e le righe delle schede delle cose nominate («musica di: …», «casa discografica: …») e sceglie la riga che risponde, o dice che nessuna risponde.
- Una seconda rete (23.289 pesi) sceglie fra più valori quello chiesto («il primo film»). Sa se un valore è ancora in corso («2024–»).
- Per le domande «chi è l'allenatore / il presidente di…» vale chi lo è ancora, se la scheda lo dice. È una regola: le domande di addestramento hanno qualche anno e non possono insegnarlo.
- La risposta del grafo si dà solo se è più credibile dei fatti e della lettura. La fiducia è una regressione logistica su 20 indizi, tarata sullo sviluppo con convalida incrociata: detta 0,02 / 0,18 / 0,40 / 0,60 / 0,78 / 0,90, vera 0,03 / 0,16 / 0,43 / 0,57 / 0,82 / 0,90.
- Copia dal grafo, non inventa. Tempo: 11 ms a domanda in JavaScript. Parità con Python: stessa riga in 799 domande su 800.

Riga giusta sullo sviluppo (non cieco), fra parentesi il massimo possibile: 40,4% su ConvMix (57,7), 26% su MKQA e Mintaka (37,6), 50,6% sulle domande di seguito quando si sa di che cosa si parla (62,7).

## 2. Il filo del discorso, riaddestrato

- **Dati nuovi**: domande scritte da persone nelle sette lingue (MKQA e Mintaka, tradotte da traduttori) con il nome tolto o fatto pronome (`ellissi.js`); CANARD, conversazioni vere in inglese; dialoghi in cui «lì» è la risposta appena data («la capitale della Francia?» «Parigi» «quanta gente ci abita?», `salti.js`).
- **Decide insieme al grafo**: «e la capitale?» non parla del pittore. La cosa di cui si parla si sceglie anche in base alla riga che risponde.
- **Riscrittura di «lì»**: «How many people live there?» diventa «How many people live in Paris?», non più «there of Paris».
- Fuori dai dati di addestramento (`filo_generi.js`, 923 dialoghi con altre frasi, prova di sviluppo): cosa giusta 100%, comprese nazioni e città, che nella 6.7 erano al 65% e al 76%.

## 3. Le prove cieche

Regole, misure e somme dei file sono in `PROTOCOLLO.md`, scritto e pubblicato prima di aprire le domande (commit `471b2bb`). Ogni prova è stata aperta una volta sola. Intervalli al 95%.

| Prova | Domande | 6.7 | **6.8** | Differenza |
|---|---|---|---|---|
| A. Domande intere (Mintaka, 6 lingue), risposta giusta | 360 | 34,2% | **34,2%** | 0,0 (0 guadagnate, 0 perse) |
| B. Domande di seguito (Mintaka accorciata, 6 lingue), risposta giusta | 154 | 25,3% | **33,8%** | **+8,4** [+3,7; +13,5] (14 guadagnate, 1 persa) |
| B, metro severo | 154 | 22,7% | **29,2%** | +6,5 |
| B, la domanda completata nomina la cosa giusta | 154 | 51,3% | **82,5%** | **+31,2** [+24,0; +39,0] |
| C. CANARD, conversazioni vere in inglese, nomina la cosa giusta | 1792 | 19,5% | **50,0%** | **+30,5** [+27,4; +33,4] |
| C, domande che si reggono da sole, la cosa resta giusta | 193 | 100% | 100% | 0,0 |
| D. ConvQuestions, conversazioni vere in inglese, catena intera, risposta giusta | 240 | 40,4% | **45,0%** | **+4,6** [+0,4; +9,0] (15 guadagnate, 4 perse) |
| D, solo fatti e rete del grafo, domande di seguito | 6768 | 11,3% | **14,8%** | **+3,4** [+1,5; +5,6] (232 guadagnate, 0 perse) |
| D, solo fatti e rete del grafo, prime domande | 1888 | 24,6% | 25,4% | +0,8 [0,0; +2,7]: non dimostrata |

Come leggerle:
- **Le domande di seguito migliorano, quelle intere no.** Sullo sviluppo la rete del grafo dava mezzo punto in più anche alle domande intere; alla prova cieca non dà niente.
- Risposte sbagliate: in B 35,1% → 31,8%; in A 40,3% → 40,6%. Quelle dette «sicure» sono giuste 21 su 21 → 22 su 23 in A, 8 su 10 → 10 su 12 in B.
- B per lingua (poche domande, solo indicativo): de 20,0 → 30,0; en 20,0 → 31,4; es 36,0 → 48,0; fr 38,5 → 46,2; it 18,5 → 29,6; pt 26,5 → 26,5.
- B doveva avere 300 domande: quelle adatte erano 154, e sono state usate tutte.
- In D (catena intera) le risposte sbagliate restano dove erano: 34,2% → 35,0%. Le «sicure» passano da 30 giuste su 31 a 33 su 37.
- D ha 2240 conversazioni su 67 cose di partenza: per gli intervalli l'unità è la cosa di partenza. Fuori le domande sì/no e 128 conversazioni con una domanda uguale a una di ConvMix. La prova è di anni fa: a «Who is the head coach of the Orlando City SC?», chiesta in 16 modi, la 6.8 dice «sicura» chi lo è adesso secondo la scheda (Óscar Pareja), il dataset dice chi lo era allora (Jason Kreis). Contate come sbagliate.
- Uscite, domanda per domanda: `dati/cieca/`.

## 4. Il Brain rilegge le conversazioni (`js/ripasso680.js`)

Un salvataggio della 6.6 o più vecchio ha un Brain più piccolo, che non si può copiare in quello nuovo. Le conversazioni però ci sono: all'avvio il Brain nuovo rilegge gli ultimi 240 messaggi, nell'ordine. Non è lo stesso Brain di prima: ha la memoria di ciò che si era detto, non i pesi imparati. Un salvataggio della 6.7 si riapre com'era.

## 5. Nella pagina vera

- **Crisi e salute**: 152 risposte di crisi su 152 e 84 di salute su 84 identiche alla 6.7, parola per parola. Le altre frasi di conversazione cambiano da un giro all'altro anche nella stessa versione.
- **Domande umane di controllo** (P5): 44 su 45 uguali; quella diversa («Which album by Tool came out in 1992?») ora dice «Opiate» invece di «Undertow».
- **Dialogo nelle sette lingue** (`reti67/prove/dialogo670.js`): nessun errore; «What is the capital of France?» «How many people live there?» → Parigi, 2.103.778 (la 6.7 diceva «5.8%»).
- **Migrazione** (`prove/migrazione680.js`): un salvataggio della 6.6 si apre, il Brain rilegge i messaggi, nome, gusti e conversazioni restano; uno della 6.7 si riapre identico.
- 2.145.394.602 byte, 2,1 MB sotto il limite di Chromium.

## 6. Che cosa resta

- **Le domande di seguito restano sbagliate o senza risposta più di una volta su due** (giuste 33,8% in B, 45,0% in D). Il completamento funziona più spesso (82,5%), ma poi la risposta va trovata, e lì Joi è allo stesso punto della 6.7.
- **Nelle conversazioni vere la cosa giusta si trova una volta su due** (C). Le persone parlano anche di cose che Joi non riconosce o che non hanno un nome.
- **Qualche domanda intera viene completata a torto**: 9 su 840 sullo sviluppo (1,1%) contro 3 della 6.7 (0,4%). Esempio: «como morrem as estrelas?» dopo aver parlato d'altro. Una regola di prudenza toglieva un punto di riferimenti giusti per un errore in meno su nove: scartata.
- **Domande intere ferme**: in MKQA e Mintaka solo il 37,6% ha una riga del grafo che risponde, e lì spesso i fatti e la lettura la trovavano già.
- **Traduzioni automatiche**: ConvMix nelle sei lingue resta tradotto da un programma. Ora però accanto ci sono domande scritte o tradotte da persone in tutte e sette le lingue, e le prove cieche A e B usano solo quelle. Le frasi di Joi nelle sei lingue straniere non le ha riviste nessun madrelingua.
- **Nederlandese** fuori dalle prove cieche: non ci sono più domande umane mai usate.
- «Chi è in carica ora» dipende da quando sono stati raccolti i fatti di Wikidata.

## 7. Rifare tutto

```
# righe del grafo: domande, estrazione, reti
python3 strumenti/righe_domande.py …; node strumenti/righe_estrai.js …; python3 strumenti/righe_seguito.py …
python3 strumenti/righe_modello.py …            # tre volte, SEME diverso
node strumenti/valori_aperti.js righe <lingua>  # quali valori sono in corso
python3 strumenti/valori_modello.py righe valori.pt 4
python3 strumenti/grafo_esporta.py righe1.pt,righe2.pt,righe3.pt valori.pt dati/grafo680.bin.gz '{"fiducia": …}'
# filo: ellissi, CANARD, dialoghi sulla risposta appena data, poi reti67/prove/estrai_filo.js e reti67/strumenti/filo_modello.py con ALTRE=1
node strumenti/ellissi.js …; node strumenti/canard.js …; node strumenti/salti.js <cartella>
# fiducia
node prove/insieme.js …; python3 strumenti/fiducia680.py fid.json …
# pagina
python3 strumenti/pagina680.py <pagina 6.7> <uscita.html>
# prove cieche
python3 strumenti/cieche680.py cartella 360 300; VERS=67|68 node prove/cieca.js domande.json uscita 0 1; python3 prove/cieca_conta.py 'uscite 6.8*' 'uscite 6.7*'; python3 prove/cosa_conta.py …
```

## Licenze

Per le prove: ConvQuestions (Christmann e altri 2019, CC BY 4.0). Per addestrare: ConvMix (Christmann, Saha Roy, Weikum 2022, CC BY 4.0), tradotto in locale con OPUS-MT (CC BY 4.0); Mintaka (Amazon, CC BY 4.0); MKQA (Apple, CC BY-SA 3.0); CANARD (Elgohary, Peskov, Boyd-Graber 2019, CC BY-SA 4.0); Wikidata (CC0). Nella pagina ci sono solo i pesi delle reti.
