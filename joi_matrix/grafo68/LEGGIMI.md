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

@@TABELLA@@

## 4. Il Brain rilegge le conversazioni (`js/ripasso680.js`)

Un salvataggio della 6.6 o più vecchio ha un Brain più piccolo, che non si può copiare in quello nuovo. Le conversazioni però ci sono: all'avvio il Brain nuovo rilegge gli ultimi 240 messaggi, nell'ordine. Non è lo stesso Brain di prima: ha la memoria di ciò che si era detto, non i pesi imparati. Un salvataggio della 6.7 si riapre com'era.

@@PAGINA@@

## 6. Che cosa resta

@@RESTA@@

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

ConvMix (Christmann, Saha Roy, Weikum 2022, CC BY 4.0), tradotto in locale con OPUS-MT (CC BY 4.0); Mintaka (Amazon, CC BY 4.0); MKQA (Apple, CC BY-SA 3.0); CANARD (Elgohary, Peskov, Boyd-Graber 2019, CC BY-SA 4.0); Wikidata (CC0). Nella pagina ci sono solo i pesi delle reti.
