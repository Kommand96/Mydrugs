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
