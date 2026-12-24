# Joi 6.5.9 — protocollo (scritto il 23/12/2026, prima di costruire e addestrare)

**Richiesta:** «procedi nel miglioramento dove ci sono i limiti che hai elencato e raggiungi come minimo il 90% nelle domande umane vere più difficili».

## Che cosa si può promettere
Misurato sulla validazione prima di costruire:
- la risposta sta nei primi 5 articoli trovati dalla 6.5.8 nel 34% dei casi in inglese e nel 15–24% nelle altre lingue; nei primi 20 nel 47% e 25–35%;
- sta nell'articolo inglese di un'entità nominata nella domanda nel 50% (en), 40% (it), 36% (de), 35% (nl);
- un modello linguistico aperto a memoria: Qwen3 1,7 miliardi 28% (en) e 14% (it); Qwen3 4 miliardi (3,8 GB) 43% e 31% (58 domande per lingua). Serve solo da paragone, non entra nella pagina.

**Il 90% di risposte giuste su tutte le domande non è raggiungibile con questi mezzi.** Gli obiettivi sono due, misurati separatamente:
- **A.** quante domande su tutte ricevono la risposta giusta: il più possibile;
- **B.** precisione di almeno il **90%** sulle risposte che Joi dà come **sicure**; le altre le presenta come incerte.

## Che cosa si costruisce
1. **Testi:** voci inglesi di Wikipedia (CC BY-SA) delle entità di Wikidata già in tabella. Il nome si trova in ogni lingua attraverso Wikidata.
2. **Lettore:** un codificatore multilingue piccolo (Multilingual-MiniLM, MIT) addestrato qui a trovare nel brano le parole che rispondono. **Estrae, non genera.** La risposta si riporta nella lingua della domanda con i nomi di Wikidata.
3. **Percorsi nel grafo:** due passi, senso inverso, confronti, ordinali, conteggi; quale percorso segue la domanda lo impara un classificatore.
4. **Fusione** dei candidati e **fiducia tarata**.
5. **Difetti:** «a che temperatura fonde il ferro?», domande in due passi, omonimi.

## Dati ammessi
SQuAD 2.0 (CC BY-SA 4.0), Mintaka (CC BY 4.0), MKQA (CC BY-SA 3.0), parti di **addestramento**. **Natural Questions è escluso:** MKQA viene da lì, le domande di prova ci sarebbero dentro.
Le risposte della prova non entrano in nessun modo nella pagina, né nella scelta delle voci.

## Prove finali, una volta sola, a versione congelata
- **P1:** le 816 domande della V1 (6.5.7: 50, 6.5.8: 89), stessa regola. Di alcune ho letto gli errori del modulo dei fatti dopo la prova della 6.5.8: non sono del tutto cieche.
- **P2:** altre 816 domande, dalle stesse parti di prova, mai estratte prima e senza quelle di cui ho letto gli errori. **È la misura che conta.** 6.5.8 contro 6.5.9.
- Regola del «giusto» invariata. Per non premiare risposte lunghe, si riporta anche la lunghezza media e il conto sulla **prima frase** soltanto.
- **Precisione delle risposte sicure** su P2: è l'obiettivo B.
- **Regressione:** mondo, crisi, dosi mortali, cieche della 6.5.8 (già viste).

## Decisioni prese in anticipo
- Ogni pezzo entra solo se migliora la validazione. Soglie e pesi si scelgono solo sulla validazione.
- La soglia di «sicura» è quella che dà almeno il 92% in validazione (due punti di margine).
- Se l'obiettivo B non è raggiunto su P2, lo si scrive.

## Scostamenti e incidenti (scritti man mano, prima delle prove finali)

- **P2 ha 786 domande, non 816**: di Mintaka ne restavano solo 51 per lingua mai viste, invece di 56. Nessuna sovrapposizione con la prova V1.
- **Trovatore, primo addestramento buttato** (23/12/2026). Usava come esempi negativi in più una coda di 3072 brani recenti. Dal passo 300, quando la coda entrava in gioco, la perdita è salita da 1,95 (passo 250) a 3,87 (500) e 7,07 (750), e i vettori diventavano tutti simili (coseno medio fra brani diversi 0,80 al passo 500). Rifatto da capo con lo stesso seme e senza coda: identico fino al passo 250, poi 1,44 al passo 500. Misure di validazione, brano giusto fra i primi dieci su 400 domande: passo 250 en .718, it .625, de .627; passo 500 en .733, it .703, de .688. Ora ogni 250 passi si controlla la validazione, si tiene il modello migliore e ci si ferma da soli se peggiora.
- **Bilancio dei testi** scelto con conteggi sulle sole domande di addestramento (`strumenti/esporta_testi.py`): 237.769 voci, 879.555 brani, 449 milioni di caratteri. Copertura stimata: circa l'83% delle risposte che stanno nei testi completi.
- **Corretto «a che temperatura fonde il ferro?»** (it, de, pt): il modulo del mondo riconosceva le domande aperte solo dalla prima parola, quindi «a che…», «bei welcher…», «a que…» passavano per domande da sì o no. Una sola regola per tutte le lingue (`js/domande659.js`). Provato sulla pagina: 1.538 °C nelle tre lingue; cinque domande da sì o no con risposta giusta. Corretto anche il collegamento alla fonte che spariva in italiano quando il nome comincia con la minuscola.
- **Trovatore finito** (5000 passi, finito alle 17:19 UTC del 23/12/2026). Validazione su 400 domande, brano giusto primo / fra i primi dieci: en .460/.868, it .453/.840, de .453/.830 al passo 4250, quello tenuto; al passo 5000 .465/.853, .450/.838, .417/.838. Differenze così piccole fra gli ultimi controlli sono rumore. Il modello è stato **scelto** su questa validazione: sono misure di sviluppo, non una prova. L'insieme in cui cerca è piccolo (circa 4000 brani): fra gli 880.000 della pagina sarà più difficile.
- **Versione compressa a 8 bit:** su 150 domande di validazione stesse misure di quella piena (primo .413, primi dieci .880), coseno medio .9986, minimo .9962.
- **Lettore:** partito dopo il trovatore, prima fase di 6000 passi. Un avvio alle 16:23 è stato interrotto dopo pochi secondi, senza modelli salvati.
- **Riconoscimento dei nomi, due difetti corretti** (trovati con una prova generale della catena con pesi provvisori): «dove è *nato* Beethoven?» portava alla NATO; fra i candidati c'erano pagine di disambiguazione, categorie ed elenchi. Ora le maiuscole contano, se chi scrive le usa, e le pagine di servizio sono escluse. Regole e pesi scelti su 1500 domande di addestramento, verificati su 1641 di validazione (`prove/collegamenti.js`). Misura: la risposta giusta compare in una scheda delle prime 7 entità, a un passo. Prima: it .601, en .629, de .566. Dopo: it .622, en .650, de .597 (es .625, fr .624, pt .623, nl .510 su 416 domande). È un tetto per le schede, non la quota di risposte giuste.
- **Lettore, prima fase** (6000 passi, finita alle 19:15 UTC). Brano giusto sempre fra quelli da leggere, 120 domande di validazione per lingua, risposta indicata esattamente: passo 5000 (tenuto) en .558, it .525, de .558; passo 6000 .558/.492/.500. Ha visto circa 48.000 esempi su 137.768. Non è una misura della catena: nella pagina il brano giusto può mancare.
- **Scelta della relazione** (che cosa si chiede di una cosa nominata), validazione, giusta prima / fra le prime cinque / fra le prime dieci: en .645/.855/.906, it .653/.849/.902, de .654/.842/.903, nl .576/.809/.864.
- **Confronti** («chi è nato prima, A o B?»), 690 domande di validazione con il codice della pagina: giusta .570 su tutte, .627 nei tre quarti più netti, .736 nella metà, .820 nel quarto più netto. Un errore di esportazione (la frase spezzata in lettere) aveva dato 48%: trovato perché Python e pagina non coincidevano, corretto.
- **Riordinare gli articoli con il trovatore non serve** per le domande quotidiane (it, 69 domande già viste: .768 prima, .768 dopo, meno con pesi più alti). La causa è un'altra: la voce manca (daltonismo, cipolla, zanzara) o la domanda usa un'altra parola («sbadigliamo» per «Sbadiglio»). Perciò le domande «perché/come» passano da un percorso nuovo (`js/voci659.js`): brano inglese più vicino, poi la stessa voce nella lingua di chi chiede. Voci comuni aggiunte da Wikipedia (CC BY-SA 4.0), scelte solo per notorietà, senza guardare le domande di prova.
- **Validazione larga** per la fiducia: 13.219 domande nel formato delle prove finali, divise per domanda in metà «t» (taratura) e metà «c» (controllo). Nessuna è in P1 o P2.
- **Codifica dei brani** finita alle 21:25 UTC. Indice compresso da 768 a 48 byte per brano: coseno medio con l'originale .956.
- **Domande «perché/come», secondo percorso** (il primo, descritto sopra, è stato scartato: passo giusto solo nel 20% dei casi in italiano, perché il trovatore è addestrato su domande di fatti). Ora: indice per parole (BM25) delle voci quotidiane di Wikipedia nella lingua di chi chiede, poi finestre di frasi, poi scelta con parole coperte, trovatore e segni di causa. 69 domande per lingua **già viste** in sviluppo: voce giusta prima .88 (it) e .86 (en), passo giusto .634 su tutte (it .667, en .696, es .623, fr .609, de .623, nl .594). Sulle 105 della prova cieca «c» della 6.5.8 il 40%, come la 6.5.8.
- **Vecchi articoli e nuove voci sbagliano su domande diverse**: 6.5.7 da sola .613, voci nuove da sole .623, almeno una delle due .787 (483 domande già viste). Regola scelta: articolo della 6.5.7 se il suo punteggio è almeno 1,5, altrimenti la voce quotidiana: .714 (fra .702 e .714 per soglie da 1,2 a 1,6). Sotto il punteggio 3 la voce non si dà: lì ne sarebbe giusta una su tre.
- **Copertura della catena** sui brani veri della pagina (validazione): la risposta è fra le 6 schede e i 10 brani nel 62–74% (Mintaka) e nel 41–59% (MKQA); con 8 schede e 34 brani nell'82% e nel 66% (contando anche le coincidenze di numeri e nomi). È il tetto del lettore.
- **Lettore, seconda fase** (4400 passi sui brani che la pagina leggerebbe, tenuto il 2750). 960 domande di validazione, regola delle prove finali: giusta .28 circa come prima risposta, .49 fra le prime cinque. Il limite è il lettore, non la ricerca.
- **Secondo lettore, più grande, deciso il 24/12/2026 dopo questa misura:** XLM-RoBERTa base già addestrato su SQuAD 2.0 (deepset, licenza MIT; Natural Questions non è fra i suoi dati), vocabolario ridotto agli stessi 59.931 pezzi. Senza addestramento nostro .200 (480 domande) contro .292 del piccolo. Si addestra sugli stessi esempi della seconda fase, 3000 passi. Nella pagina il piccolo legge tutto e il grande rilegge gli 8 brani migliori. **Entra solo se in validazione migliora la catena.**
- **Scelta fra le risposte** (`js/scelta659.js`, `strumenti/scelta.py`): una piccola rete pesa le letture, il tipo di cosa chiesta (testa addestrata sulle domande di addestramento, tipo giusto al primo posto .813), i legami nel grafo, i confronti. Impara sulla metà «t» della validazione, si controlla sulla metà «c».
- **Modulo dei fatti della 6.5.8** sulle stesse 4016 domande di validazione: risponde a 221, precisione .756. Si toglie se la nuova catena lo copre.
- **Grandezza della pagina:** un file di prova da 2,14 GB si apre in Chromium in 13 secondi. Uno da 2,5 GB ha esaurito la memoria di questa macchina: il limite vero non è noto. La pagina deve restare sotto 2.147.483.647 byte.
- **Domande cieche nuove** (`prove/cieche.json`, 30 per lingua: 10 fatti, 8 fatti più difficili, 12 «perché/come»), scritte il 24/12/2026 prima di costruire la pagina e mai provate sui moduli.
- **Scelta fra le risposte, misure con il solo lettore piccolo** (4016 domande di validazione; la rete impara sulla metà «t», a gruppi di domande, e si controlla sulla metà «c»): risposta giusta al primo posto da .289 a .317 (t) e da .290 a .310 (c). Precisione delle risposte più sicure su c: primo 5% .912, 10% .844, 15% .752, 20% .720; su t .847, .714, .677, .636. La differenza fra le due metà dice quanto è incerta la stima: con questi numeri il 90% vale solo per una fascia piccola. Con sole 376 domande la rete imparava a memoria (.247 contro .298): serve tutta la validazione.
- **Modulo dei fatti della 6.5.8 insieme alla catena:** dove risponde (221 domande) la catena da sola è giusta nel .67, il modulo nel .756. Usarlo quando la catena ha fiducia sotto .5 porta il totale da .3145 a .3185; 29 domande sono giuste solo grazie a lui. Guadagno piccolo.
- **Lettore grande, primo giro** (3000 passi, finito alle 03:19 UTC del 24/12/2026; ha visto circa 24.000 esempi su 34.000). Stesse 240 domande di validazione del piccolo, media dei due insiemi: passo 1000 .262, 2500 .279, 3000 .287; il piccolo .279. Da solo è quasi pari.
- **I due lettori insieme** (il piccolo legge 40 brani, il grande rilegge gli 8 migliori), 4016 domande: prima risposta senza la rete di scelta .286 → .299 (2614 domande); con la rete .317 → .317 sulla metà «t», .310 → .332 sulla metà «c». Precisione delle risposte più sicure, solo piccolo → coppia: primo 5% .847 → .908 (t) e .912 → .931 (c); primo 10% .714 → .837 (t) e .844 → .824 (c). La soglia del 92% prima non esisteva, ora copre il 4,2% delle domande di t e il 2,2% di c (46 domande, tutte giuste). **La coppia migliora la catena, quindi entra**, come deciso prima. Rileggere 6 brani dà lo stesso (.300), 4 un po' meno (.295); 40 brani letti dal piccolo .299, 24 .295, 16 .286.
- **Lettore grande, secondo giro:** il punteggio migliore era all'ultimo passo, quindi si riprende da lì per altri 4000 passi con esempi estratti con un altro seme. Le domande di validazione restano le stesse. Se non migliora si tiene il primo giro.
