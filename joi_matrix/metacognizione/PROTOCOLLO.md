# Joi 6.6 — protocollo della metacognizione (scritto prima della prova cieca)

## Che cosa si aggiunge
`js/mac2.js` è il file MAC 2.1.0 ricevuto dall'utente, **senza una modifica** (sha256 `2999c539…ebd913`). `js/meta660.js` lo collega a Joi, `js/parla660.js` le dà le parole.
L'evento che MAC prevede è uno solo: «la risposta che Joi sta per dare è giusta». Nove componenti danno ognuno la propria stima (scelta, due lettori, brani, punto del testo, trovatore, grafo, tipo di risposta, fatti di Wikidata).
Contesti: il genere della domanda e chi ha detto l'esito (studio / utente).

## Che cosa si è scelto sui dati di sviluppo (tarato, non validato)
4016 domande di validazione con fiducia fuori campione, più P3 e P4 (già consumate dalla 6.5.9).
- Con le opzioni predefinite MAC è **peggio** della fiducia addestrata della 6.5.9 (Brier 0,173 contro 0,160). Con memoria lunga, pesi concentrati (`peerTemperature` 0,01, `peerInfluence` 1) e contesto per genere la raggiunge; a metà con la fiducia addestrata, in log-quote, è un po' meglio (0,157). Sono cambiate solo le opzioni, non l'algoritmo.
- La base (MAC con l'esperienza di partenza) resta ferma in una copia; un secondo MAC, partito uguale, impara dagli esiti detti dalla persona. Il modello personale pesa n / (n + 5), con n esiti detti in quel genere, **per** la probabilità che preveda meglio della base (si parte 4 a 1 per la base, poi conta la log-verosimiglianza delle previsioni fatte prima di ogni esito).
  Provato su domande fuori dall'esperienza (`prove/persona660.js`, 8 persone simulate, Brier sulle domande 40–80 del genere «persone», ora/base): chi risponde il vero 0,154/0,154; chi chiede cose su cui Joi sbaglia più del solito circa 0,09/0,20. Chi dice sempre «giusto» o sempre «sbagliato» rovina la stima nella propria pagina.
- Chi dice sempre «giusto» non può comunque rendere «sicura» una risposta che non lo era già per la base.
- Le soglie (sicura 0,85; forse 0,5; debole 0,2) restano quelle della 6.5.9.

## La prova cieca P5
600 domande di Mintaka (prova, mai usate; una lingua ciascuna) e 300 di Natural Questions Open (validazione, mai usate, tolte quelle che avevano tarato i fatti). `prove/scegli_p5.py`, seme 6605. Si estraggono senza guardarle e si usano **una volta sola**, con modulo ed esperienza congelati (sha256 qui sotto).
La stessa lettura riceve due decisioni, con e senza metacognizione (`prove/cieca660.js`): la seconda è la 6.5.9. Una parte si ripete nella pagina vera per controllare che le risposte siano le stesse.

1. **Misura principale**: Brier della fiducia nella prima risposta della lettura, con meno senza metacognizione, differenza appaiata, intervallo al 95% (10 000 ricampionamenti per domanda). «Migliora» solo se l'intervallo sta tutto sotto zero; «peggiora» se tutto sopra; altrimenti «non si vede differenza».
2. Lo stesso per i fatti di Wikidata.
3. Risposte giuste, sbagliate e «non lo so», e quante volte ha ragione quando si dice sicura. Mintaka e Google separate.
4. **Imparare dopo**: una persona simulata che dice sempre la verità, solo sulle risposte dette. Brier sulla seconda metà delle domande, con e senza i suoi esiti. È una simulazione su domande cieche, non una prova con persone.

Si riporta tutto, anche se va male, e non si ritocca nulla dopo.

## Congelato prima della prova
Esperienza: 4016 domande di validazione, 445 risposte del modulo dei fatti e circa 500 domande di P3 e P4 passate nella catena vera.
```
2999c539875ca5855b789e5043333ba17d03c544faabbe02500197dd46ebd913  js/mac2.js
0c70a6b876bd70798247efa22fc7b97f0e1fdd34a2675e515726371d14ff8173  js/meta660.js
350888f540f435bb67633bd5f96513d30c6562be131f24ab85d8c31e3cf3c5cc  js/parla660.js
213ef977d2bb997fe9b29eafbd4b6a617bc0e821e7a4ec833e977a4e8a28e979  strumenti/innesti660.json
18c5052af2106dcc4aa1ce06822723dc183c6d430e6d0c7f749c098824043301  esperienza.bin.gz
3cb8ce0bae9ddb7e06480f19fd1a1fd58d4e243747bb86066898c1710e9dcc19  p5.json
22e38e994f48b4caf8123a65aea3cb38e69aa39cba41c522e799d0289cbef6a6  prove/cieca660.js
da3cedd24d36f2cf4775c3bace14d7d35629e5f554b907c24cd971c5a9f35fae  prove/analisi660.js
```

## Dopo la prova (P5 è consumata)
Eseguita una volta, 900 domande su 900, con i file congelati qui sopra (sha256 verificati prima dell'analisi). Risultati in `LEGGIMI.md` e `dati/p5_esito.json`. Nulla è stato ritoccato dopo.
La misura principale dice «non si vede differenza». Il miglioramento sulle domande di Google è una delle misure secondarie: da solo non basta per dire che la fiducia sia migliorata in generale.
Scostamento: la divisione della fiducia fra Mintaka e Google non era scritta al punto 1 ma solo al punto 3; è riportata lo stesso, come secondaria.
