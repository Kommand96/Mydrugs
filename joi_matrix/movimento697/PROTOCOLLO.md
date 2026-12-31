# Joi 6.9.7 — PMC, occhi, 100 Hz: protocollo scritto prima di misurare (31/12/2026)

Regola generale: «tarato» è un numero scelto guardando il risultato; «validato» è un numero misurato su casi mai guardati prima.
Se una parte non passa, si dice, e si dice che cosa resta nella pagina.

## A. Il motore a 100 Hz
* Misura: nella pagina vera (Chromium), nel Web Worker, tempo di calcolo di un ciclo di comando di 10 ms (maestro + riflessi + PMC + fisica).
* Passa se la **media è ≤ 10 ms in ogni movimento** (cioè tempo reale ≥ 1,0), con gli occhi accesi. Si riportano anche mediana e 99° percentile.
* Il processore del banco di prova è un Xeon virtuale a 2,8 GHz condiviso, con tempi che oscillano del ±20 %: si riporta anche il minimo di più giri.
* Il movimento non deve peggiorare: i 18 episodi del test cieco di sempre, stesso esito (in piedi) e scarto articolare non oltre +0,3°.

## B. Il PMC
1. **Modello interno** (rete neurale): impara da movimenti fatti dal corpo simulato. Separazione per semi: addestramento semi < 9000,
   verifica semi ≥ 9000, mai guardati prima della misura finale.
   Passa se sui movimenti di verifica prevede: energia con R² ≥ 0,8; caduta con area sotto la curva ≥ 0,75; errore di posa con R² ≥ 0,5.
2. **Scelta del movimento**: stessi bisogni e stessi corpi di partenza, il PMC con la rete contro (a) una scelta a caso fra i
   candidati e (b) una scelta fissa (il primo movimento adatto dell'elenco). Passa se a parità di lavoro nelle regioni volute cade meno di (a) e
   spende meno energia per unità di bisogno tolto di (a) e (b).
3. **Camminare**: 100 camminate a caso con semi mai usati (900-904): si riporta quante restano in piedi, con intervallo di Wilson al 95 %.
   Non c'è soglia: si riporta com'è. Confronto con i dati umani mai usati per tarare: velocità, durata del doppio appoggio, energia per metro.
4. **Correzione in linea**: con una perturbazione che il modello non conosce (peso di 2 kg in una mano; pavimento inclinato non previsto), la
   previsione corretta dopo 5 movimenti deve sbagliare meno di quella non corretta.

## C. Il bisogno di muoversi
* Entra nel sé come variabile interna, come il sonno. Tarare sulla partenza delle 6:00; verificare su partenze mai usate (13:00 e 21:00).
* Passa se: le altre variabili del corpo non stanno peggio di oltre il 5 % (spinta media senza la variabile nuova) e nessuna esce dai limiti di sicurezza.

## D. Gli occhi
Ogni funzione si confronta con misure umane pubblicate. Quelle usate per costruire il modello sono «costruito così»; la validazione usa altri numeri:

| funzione | costruita con | validata con (mai usata per tarare) |
|---|---|---|
| pupilla | formula unificata di Watson e Yellott 2012 | diametri di un'altra fonte; tempo di contrazione |
| adattamento al buio | tempi di coni e bastoncelli | posizione del «gradino» coni-bastoncelli |
| contrasto e acuità | densità delle cellule gangliari con l'eccentricità | acuità a 0°, 10°, 20°; frequenza spaziale di massima sensibilità |
| saccadi | sequenza principale | durata delle saccadi in funzione dell'ampiezza |
| profondità | disparità fra i due occhi, geometria del corpo | soglia di stereoacuità; errore di distanza sugli oggetti della stanza |
| fissazione | deriva e microsaccadi | dispersione dello sguardo |
| orientamento | mappa di salienza | quota di primi sguardi sull'oggetto nuovo contro il caso |

* Collegamento con la rete neurale: spegnendo gli occhi l'attività deve cambiare; con gli occhi accesi, da ciò che vede il
  Cervello, un lettore lineare deve riconoscere oggetto e posizione meglio del caso su scene mai viste.
* Privacy: niente fotocamera; gli occhi vedono solo la stanza simulata.

## E. Che cosa non deve cambiare
Crisi, salute, dosi pericolose, minorenni, promemoria: 404 frasi e le scene di sempre, uguali alla 6.9.6.
«Dimentica quello che ti ho raccontato» continua a cancellare tutto ciò che riguarda la persona.
