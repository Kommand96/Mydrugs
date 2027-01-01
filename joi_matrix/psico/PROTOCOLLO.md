# Protocollo della fase 6.5.6 — l'ambito psicologico (scritto PRIMA di addestrare)

22/12/2026. Domanda: Joi può ascoltare e rispondere a chi racconta un disagio, in tutte e sette le sue lingue, seguendo la
conversazione e senza fare danni?

## Dati
- **CACTUS** (LangAGI-Lab/cactus, licenza GPL): sedute sintetiche di terapia cognitivo-comportamentale a più turni.
  Solo la colonna `dialogue` (e il nome nella scheda, per toglierlo). Le colonne `thought` e `patterns` NON si usano: i
  pensieri sembrano venire da PatternReframe, di cui non ho potuto verificare la licenza; si scartano anche le battute del
  cliente che condividono 5 parole di fila col pensiero di partenza.
- **MentalChat16K** (ShenLab, MIT): domanda e risposta lunga. 10k sintetiche (GPT-3.5), 6k parafrasate da un modello a
  partire da trascrizioni di colloqui veri con chi assiste malati terminali.
- **counsel-chat** (Bertagnolli, MIT dichiarata): domande vere e risposte di terapeuti abilitati. Unica fonte scritta da
  persone. Nomi, link e qualifiche dei terapeuti non si usano.
- **Psy-Insight: ESCLUSO** (scelta dell'utente dopo la verifica): la parte inglese è copiata da libri sotto copyright
  (Books3), quella cinese non era richiesta.
- Inglese → it, es, fr, de, nl, pt in locale (OPUS-MT), come nella 6.5.5.

## Divisione
CACTUS per pensiero di partenza (lo stesso pensiero genera circa 8 sedute: stanno tutte dalla stessa parte), counsel-chat
per domanda, MentalChat per domanda. SHA-1 mod 100: < 8 test, < 16 validazione. Stessa divisione in tutte le lingue.

## Modello
Codificatore doppio come nella 6.5.5, con in più la **storia**: c = norm(Wu·H(utente) + Wp·H(precedente di Joi) +
Wh·H(ultime due frasi dell'utente prima di questa)). Si parte dai pesi della 6.5.5. Confronto sulla validazione:
(A) si addestrano solo le proiezioni, E della 6.5.5 ferma; (B) si addestra tutto. Si sceglie B solo se batte A di
almeno 1 punto di Recall@1 medio (costa circa 85 MB di pagina).

## Misure (test, una volta sola)
1. Recall@1/@5/MRR fra 100 candidate (1 vera + 99 a caso), per lingua e per fonte; confronti: modello 6.5.5, base IDF.
2. Cancello «disagio» (la frase racconta una difficoltà?): AUC sul test; falsi allarmi sulle chiacchiere della 6.5.5.
3. Temi (lavoro, coppia, famiglia, lutto…): etichette deboli dall'inglese; controllo INDIPENDENTE con gli argomenti
   assegnati dal sito counselchat.com, mai usati in addestramento.
4. Crisi (pensieri di suicidio, autolesionismo): sensibilità e falsi allarmi su un insieme scritto a mano PRIMA di
   scrivere le regole, in 7 lingue; e sulle frasi dei dataset tradotte. Qui un caso perso è molto più grave di un falso allarme.
5. Pagina vera in Chromium: conversazioni di più turni, e le frasi della 6.5.5 fuori ambito devono restare uguali.

## Limiti dichiarati in partenza
Joi non è una terapeuta e non lo dice mai; niente diagnosi, niente farmaci. Le regole di crisi sono mie, non validate da
clinici. Il test delle lingue tradotte è tradotto a macchina.

## Aggiunte e deviazioni (scritte dopo; il testo sopra non è cambiato)
- **Psy-Insight** sostituito da CACTUS per scelta dell'utente: la parte inglese viene da libri sotto copyright.
- **Regole d'apertura** (`js/apri656.js`) aggiunte dopo aver visto che le teste lineari non aprivano su frasi brevi e chiare. Tarate su
  `prove/disagio_verifica.json`; misurate una volta su `disagio_verifica2.json`.
- **Frasi neutre** quotidiane aggiunte all'addestramento delle teste dopo un falso allarme («il mio gatto dorme sul divano»).
- **Crisi:** la prima prova indipendente è andata male (fr 37/91, de 39/91). Regole rifatte, congelate al commit 92d8b22, poi una seconda prova su
  frasi etichettate prima dell'esecuzione. Dopo la seconda prova sono state corrette ancora le cadute accidentali e le frasi mancate: quella
  parte è tarata, non validata.
- **Dopo la prova finale** la banca è stata riesportata con lo stesso modello per correggere errori di traduzione (maiuscole portoghesi perse, «che tu
  abbia contattato»). La prova finale non è stata ripetuta.
