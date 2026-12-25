# Joi 6.6 — protocollo della metacognizione (scritto prima della prova cieca)

## Che cosa si aggiunge
`js/mac2.js` è il file MAC 2.1.0 ricevuto dall'utente, **senza una modifica** (sha256 `2999c539…ebd913`). `js/meta660.js` lo collega a Joi, `js/parla660.js` le dà le parole.
L'evento che MAC prevede è uno solo: «la risposta che Joi sta per dare è giusta». Nove componenti danno ognuno la propria stima (scelta, due lettori, brani, punto del testo, trovatore, grafo, tipo di risposta, fatti di Wikidata).
Contesti: il genere della domanda e chi ha detto l'esito (studio / utente).

## Che cosa si è scelto sui dati di sviluppo (tarato, non validato)
4016 domande di validazione con fiducia fuori campione, più P3 e P4 (già consumate dalla 6.5.9).
- Con le opzioni predefinite MAC è **peggio** della fiducia addestrata della 6.5.9 (Brier 0,173 contro 0,160). Con memoria lunga, pesi concentrati (`peerTemperature` 0,01, `peerInfluence` 1) e contesto per genere la raggiunge; a metà con la fiducia addestrata, in log-quote, è un po' meglio (0,157). Sono cambiate solo le opzioni, non l'algoritmo.
- Peso di ciò che dice la persona: n / (n + 20), con n esiti detti da lei in quel genere. Chi dice sempre «giusto» non può rendere «sicura» una risposta che non lo era già.
- Le soglie (sicura 0,85; forse 0,5; debole 0,2) restano quelle della 6.5.9.

## La prova cieca P5
600 domande di Mintaka (prova, mai usate; una lingua ciascuna) e 300 di Natural Questions Open (validazione, mai usate, tolte quelle che avevano tarato i fatti). `prove/scegli_p5.py`, seme 6605. Si estraggono senza guardarle e si usano **una volta sola**, con modulo ed esperienza congelati (sha256 qui sotto).
La stessa lettura riceve due decisioni, con e senza metacognizione (`prove/cieca660.js`): la seconda è la 6.5.9. Una parte si ripete nella pagina vera per controllare che le risposte siano le stesse.

1. **Misura principale**: Brier della fiducia nella prima risposta della lettura, con meno senza metacognizione, differenza appaiata, intervallo al 95% (10 000 ricampionamenti per domanda). «Migliora» solo se l'intervallo sta tutto sotto zero; «peggiora» se tutto sopra; altrimenti «non si vede differenza».
2. Lo stesso per i fatti di Wikidata.
3. Risposte giuste, sbagliate e «non lo so», e quante volte ha ragione quando si dice sicura. Mintaka e Google separate.
4. **Imparare dopo**: una persona simulata che dice sempre la verità, solo sulle risposte dette. Brier sulla seconda metà delle domande, con e senza i suoi esiti. È una simulazione su domande cieche, non una prova con persone.

Si riporta tutto, anche se va male, e non si ritocca nulla dopo.
