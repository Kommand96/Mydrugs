# Stato del progetto Joi (MATRIX) — per riprendere nella prossima chat

Aggiornato il 31/12/2026 (Joi 6.9.7) sul branch `claude/wizardly-volta-3v2388`; la 6.5 era al commit `6fb70f6`.

## Regole di lavoro
- Rispondere in italiano.
- Solo fonti compatibili con GPL-3.0. La dimensione dei file non conta.
- Misure oneste, con validazione cieca o indipendente; distinguere «tarato» da «validato».
- Niente dati personali verso servizi esterni; lavoro solo in locale (niente HF Jobs né calcolo esterno).
- Commit e push dopo ogni modifica, sul branch indicato sopra; nessuna PR se non richiesta.
- Pubblicare su Hugging Face (Markiriaky/JoiAI) solo con consenso esplicito: l'utente ora pubblica da sé.
- **Niente Qwen** (né nella pagina né per le prove): il grafo di sinergia si collega direttamente a Joi. Detto dall'utente il 28/12/2026.

## Dove sono le cose
- Base 6.4: `Joi_6_4_mondo_dialogo_sonno_gpl-3.0.html` (252 MB) e i suoi strumenti `joi_tools_6_4` (core63.js, kg64/dialogo64.js, tests/misura64.js, kg64/prova/domande*.json). Non sono nel repository: in una nuova sessione vanno ritrovati o forniti.
- Corpo della 6.5 (MuJoCo, CMC, aspetto): cartella `joi65/corpo` fuori dal repository (in parte in `joi_corpo_mujoco.tar.gz`).
- Assemblaggio: `python3 strumenti/assemble65.py <pagina 6.4> . <cartella corpo> <uscita.html>` → pagina unica da 375,8 MB (non nel repository).
- Documentazione: `joi65/README_6_5.md` (sezioni 1–10) e `README.md`.

## Joi 6.5: cosa c'è
1. Corpo, aspetto e biologia: MuJoCo 3.17 + CMC in WebAssembly in un Web Worker; occhi e pelle funzionali.
2. Memoria associativa HRR: tracce da 1024 neuroni, filtro di Kalman completo in C/WASM (`hrr/`), inferenza bayesiana, consolidamento nel sonno; sostituisce Wassoc.
3. Ablazione degli anelli auto-riferiti (sezione 9).
4. Il sé come modello di predizione, al posto di WpredSelf (sezione 10):
   - `joi65/previsione65.js`: lettura lineare V·x dello stato del Brain, appresa con NLMS. Prevede 5 serie: esito, eco, coinvolgimento, sorpresa, emozione.
   - `joi65/gnomon65.js`: gnomon-forecast 1.4.0 (Apache-2.0) riscritto in JavaScript. La prova di parità contro il gnomon vero (`prove/parita_gnomon65.js` + `.py`, wheel in `vendor/`) dà 0 differenze su circa 128 000 numeri. Pyodide è stato tolto (era fino al commit 70b8412).
   - Risultati nella memoria HRR: relazione `risultato_previsione`, peso 4, classe «risultato della previsione».
   - Stile: moltiplicatore 1 + 0,3·accoglienza sui tratti registro, lunghezza e forma.
   - Accoglienza (regola a mano): se c'è una reazione esplicita, esito + 0,3·emozione; altrimenti 0,6·emozione + 0,4 se c'è eco (−0,2 se no). Usa `Dialogo64.LINGUE` ed `emozione`.

## Joi 6.5.1 (17/12/2026): il Brain a 512 neuroni
- **Pagina:** `Joi_6_5_1_brain512_corpo_gpl-3.0.html`, prodotta dalla 6.5 (sul repository Hugging Face Markiriaky/JoiAI) con
  `python3 strumenti/brain651.py <pagina 6.5> <uscita>`. Non è nel repository.
- **Cosa cambia:**
  - 512 neuroni, ingresso 1024;
  - pesi d'ingresso a varianza 1;
  - predittore dell'ingresso NLMS;
  - omeostasi e tolleranza del sé × √(d/28);
  - opzione B: lo stato tenuto è sNew + 0,25 · (uscita del modello di sé − sNew).
- **Misure:** prova di scala e conferma cieca in `joi65/prove/scala_brain/` e nella sezione 11 del README:
  - AUC sulla frase 0,892 contro 0,560;
  - riconoscimento 71% contro 1%.
- **Prove:** regressione misura64 identica, fumo senza errori, migrazione dei salvataggi della 6.5 riuscita.
- **Punti aperti:**
  - il sé predittore peggiora (esito +0,16 contro +0,25, sorpresa −0,19 contro −0,01): rimedio proposto, una vista
    compressa dello stato per il sé;
  - nessuna memoria dei turni passati (l'omeostasi tiene il guadagno ricorrente basso);
  - la rete LCN e la HRR non sono state ingrandite (HRR già al tetto; LCN da riaddestrare con lcn61.py, assente).

## Joi 6.5.2 (18/12/2026): il sé con la vista compressa; LCN riaddestrata a popolazioni
- **Pagina:** `Joi_6_5_2_vista_brain512_corpo_gpl-3.0.html`, prodotta dalla 6.5.1 con `strumenti/se652.py`. Non è nel
  repository; vedi README 6.5, sezione 12.
- **Sé predittore.** Legge lo stato del Brain attraverso una proiezione casuale fissa a k = 8 dimensioni
  (`J65P.CFG.vista`).
  - Conferma cieca (ripetizioni 3–5): esito +0,36 contro +0,26 della 6.5 e +0,18 della 6.5.1; migliore della 6.5.1 su
    tutte le serie.
  - Il coinvolgimento resta peggiore che nella 6.5 (−0,79 contro −0,63).
  - k = 1 (quasi senza stato) è ancora un po' meglio: lo stato del Brain non aiuta il sé, la vista toglie solo rumore.
- **LCN.** Popolazioni di m = 1, 2, 4 neuroni per level crossing, riaddestrate da zero una frase alla volta su 20.480 frasi
  (`lcn652/`).
  - m = 1 e 2: nessuna differenza significativa dalla rete della pagina (validazione incrociata sullo sviluppo, entro un
    errore standard).
  - m = 4: significativamente peggio (−0,022 ± 0,004); i dendriti saturano con parametri tarati per 100 neuroni.
  - La LCN della pagina non cambia; il limite è il singolo livello di contesto.
- **Prove:** misura64 identica alla 6.5.1, normale e cieca; fumo del sé con ricarica senza errori.
- **Punti aperti:**
  - la LCN con 2 livelli di contesto (catena di 2° ordine, tetto circa −1,27);
  - il coinvolgimento è previsto peggio della media storica;
  - nessuna memoria dei turni passati nel Brain;
  - la pubblicazione su HF la fa l'utente.

## Joi 6.5.3 (19/12/2026): l'omeostasi — Physiomodel, il sé omeostatico, CTCS-HRRL
- **Pagina:** `Joi_6_5_3_omeostasi_physiomodel_gpl-3.0.html`, 382,1 MB, dalla 6.5.2 con `python3 strumenti/omeostasi653.py <pagina 6.5.2> <cartella del corpo> <uscita>`. Non è nel repository; non è stata pubblicata su Hugging Face (lo fa l'utente). Provata in Chromium: corpo acceso 29 s dopo il caricamento, tempo reale 0,999, risposte dalla fisiologia vera, nessun errore.
- **Dove sta il lavoro:** cartella `omeostasi/` (modelica, wasm, js, prove, strumenti, rattoppi) con `omeostasi/LEGGIMI.md`, e la sezione 13 di `joi65/README_6_5.md`.
- **Il corpo:** Physiomodel 1.0.0 intero in WebAssembly, in un Web Worker, a tempo reale (1 s di pagina = 1 s di fisiologia). Validato a sette cifre contro la simulazione di riferimento di OpenModelica dopo un'ora. Costa lo 0,22 % di un core; l'anello intero il 2,5 %.
- **Il sé:** dieci variabili interocettive, previsione NLMS con la stessa vista compressa a 8 dimensioni del sé predittore (parità 0 su 8×512), allostasi sul cambiamento previsto, e dieci guadagni veri di Physiomodel che può muovere.
- **CTCS-HRRL:** Net_f, Net_J, residuo HJB, dieci comportamenti che tirano le leve vere del modello, a rampa.
- **La misura che conta.** Protocollo congelato (`prove/prova_confronto.js`), tre prove:
  - mondo fermo, decisione ogni 10 s, 6 h + 6 h: riposo 1,136 · caso 1,343 · addestrato 2,184. Problema degenere (il corpo a riposo è già al suo equilibrio): da qui la classe `Ambiente`.
  - mondo in movimento, 10 s, 12 h + 12 h: caso 2,129 · addestrato 2,710 · riposo 2,747. Non più degenere, ma vince ancora il caso.
  - mondo in movimento, **600 s**, 72 h + 72 h: riposo 4,629 · **addestrato 5,247 (picco 7,3)** · non addestrato 6,439 (picco 55) · caso 10,287 (picco 123). **Qui CTCS-HRRL batte il caso di due volte**, ma perde ancora del 13 % contro lo stare fermi.
- **Perché:** `prove/diagnosi_netf.js` (un corpo nuovo per comportamento, niente ripristino dello stato). A 10 s la pulsione vera dopo l'azione sta dentro il 7 per mille su otto comportamenti su dieci; a 600 s il ventaglio è dieci a uno. Il valore predefinito della decisione è ora 600 s. Il collo di bottiglia misurato è Net_f: sbaglia la scala della dinamica di due ordini di grandezza.
- **Costruire il corpo:** `omeostasi/strumenti/prepara_librerie.sh` poi `costruisci_corpo.sh` (serve `EMSDK`). La cartella di lavoro usata in questa sessione era `/home/user/physio/corpo5`, fuori dal repository.
- **Punti aperti:** Net_f (la scala della dinamica); lo scenario a 72 ore satura (tutti i bracci finiscono disidratati e senza sonno); `fmi2SetFMUstate` non è affidabile su questo modello (dopo un passo il ripristino può dare fmi2Error); il corpo fisiologico non parla ancora col corpo MuJoCo (**fatto nella 6.9.5**) (camminare e correre non muovono i 416 muscoli); quindici segnali di setup di Physiomodel non hanno lettori; la pagina 6.5.3 esiste solo dentro il container di quella sessione: se serve, va rifatta con `omeostasi653.py` dalla 6.5.2.

## Ultime misure
- Prova di fumo: 19 turni, sonno e ricarica, nessun errore.
- Regressione misura64: identica, normale e cieca (unica differenza la frase casuale in «tu cosa ti piace fare?»).
- Ciclo con utente simulato, 3 ripetizioni (`prove/ciclo_js`): stile acceso − spento = brevi +7,1 punti, lunghe −3,0, accoglienza +0,02. Abilità del sé sull'esito circa +0,19; con utente casuale +0,02. Sul coinvolgimento l'abilità è negativa (−0,34 … −0,51).

## Punti aperti (proposti, non ancora richiesti)
- L'effetto sullo stile è piccolo; servirebbe un utente simulato la cui emozione dipende dalla risposta, o persone vere.
- Il coinvolgimento è previsto male (peggio della media storica).
- Ablazione del sé predittore.
- Usare l'errore previsto dal sé stesso.

## Joi 6.5.4 (20/12/2026): la pragmatica — il modello Rational Speech Acts
- **Pagina:** `Joi_6_5_4_pragmatica_rsa_gpl-3.0.html`, 382,2 MB, dalla 6.5.3 con
  `python3 strumenti/rsa654.py <pagina 6.5.3> <uscita>`. Non è nel repository né su Hugging Face (la pubblica l'utente).
- **Dove sta il lavoro:** cartella `rsa/` con `rsa/LEGGIMI.md`; sezione 14 di `joi65/README_6_5.md`.
- **Fonte:** il handout di Chris Potts «Introduction to the Rational Speech Acts model» (Ling 130a/230a, 2022), dato
  dall'utente; solo le equazioni, il codice è nostro.
- **Prima esisteva solo metà RSA:** il parlante S1 delle risposte sì/no in `mondo64.js`, con cinque L0 scritti a mano.
- **Misure:** handout 98/98; parità del parlante 0 su 500 005; successo comunicativo L1 75,6 % contro L0 63,6 %;
  scale 51/51; pagina vera senza errori, risposte sul mondo identiche alla 6.5.3.
- **Punti aperti:**
  - nessuna validazione contro persone: α (1 nelle scale, 3 nel parlante sì/no) non è tarato;
  - l'ascoltatore della (4) sbaglia le espressioni d'incertezza (vedi `rsa/LEGGIMI.md`): Joi usa quello della credenza;
  - già nella 6.5.3: «ciao, come ti chiami?» → «Non ne sono sicura»; «adoro la pizza» → risposta in spagnolo.

## Joi 6.5.5 (22/12/2026): le conversazioni umane — Hannah-Datasets e SFT in sette lingue
- **Pagina:** `Joi_6_5_5_conversazioni_sft_gpl-3.0.html`, 624,9 MB, dalla 6.5.4 con
  `python3 strumenti/sft655.py <pagina 6.5.4> <cartella esportata> <uscita>`. Non è nel repository né su Hugging Face
  (la pubblica l'utente). Nella sessione la pagina stava in `/home/user/joi65/`; dati, traduzioni e modello in
  `/home/user/hannah/` (fuori dal repository: si rifanno con `sft/LEGGIMI.md`, «Riprodurre»; la traduzione richiede ore).
- **Dove sta il lavoro:** cartella `sft/` (strumenti, js/sft655.js, prove, dati, risultati) con `sft/LEGGIMI.md` e
  `sft/PROTOCOLLO.md`; sezione 15 di `joi65/README_6_5.md`.
- **Scelte dell'utente:** recupero addestrato (non generazione); tutti i dati compatibili; persona intera, anche romantica
  (Hannah → Joi).
- **Modello:** codificatore doppio, caratteristiche hash (2^18 × 256, int8 nella pagina), proiezioni 256→192, InfoNCE;
  7 lingue insieme; epoca 2 su 5 scelta sulla validazione.
- **Misure:** test (una volta) Recall@1 en 0,606, altre lingue 0,473–0,488, base di Joi 0,18–0,21; parità Python/JS
  2163 casi su 2163 (cancello compreso); pagina vera senza errori, mondo identico alla 6.5.4.
- **Deviazioni dichiarate:** soglia di fiducia (5° percentile del miglior coseno); cancello di Prosocial a rete con 50
  richieste innocenti scritte a mano; nella pagina soglia del cancello 0,3 invece di 0,7 (scelta dopo la verifica,
  quindi non cieca); filtri biografici della banca allargati dopo il test.
- **Punti aperti:**
  - nessuna misura su testo di madrelingua (test tradotto a macchina);
  - le frasi senza senso superano spesso la soglia di fiducia;
  - «Do you know a good joke?» riceve ancora una predica; Joi non racconta vere barzellette (dati assenti);
  - residui biografici di Persona-Chat e ruoli di SODA nella banca;
  - la risposta addestrata non passa per il modello RSA né per la memoria HRR;
  - niente WebAssembly (non serve: un prodotto scalare di 192 numeri per risposta).

## Joi 6.5.6 (22/12/2026): l'ambito psicologico — ascolto e crisi in sette lingue
- **Pagina:** `Joi_6_5_6_psicologia_gpl-3.0.html`, circa 725 MB, dalla 6.5.5 con
  `python3 psico/strumenti/psi656.py <pagina 6.5.5> <cartella esportata> <uscita>`. Non è nel repository né su Hugging Face (la pubblica
  l'utente). Nella sessione la pagina stava in `/home/user/joi65/`, dati, traduzioni e modello in `/home/user/psico/`.
- **Dove sta il lavoro:** cartella `psico/` con `LEGGIMI.md` e `PROTOCOLLO.md`; sezione 16 di `joi65/README_6_5.md`.
- **Scelte dell'utente:** MentalChat16K, counsel-chat e, al posto di Psy-Insight (inglese copiato da libri sotto copyright), CACTUS.
- **Modello:** modo B (incorporamento proprio), scelto sulla validazione: 0,373 contro 0,273 del modo A.
- **Misure:** test (una volta) Recall@1 en 0,523, altre lingue 0,325–0,383 (6.5.5: 0,133–0,216); disagio in frasi brevi 6–8 su 10; crisi, seconda prova
  cieca 90–96 su 97 (la prima era insufficiente: fr 37, de 39 su 91). Pagina vera senza errori, mondo identico alla 6.5.5.
- **Deviazioni dichiarate:** in fondo a `psico/PROTOCOLLO.md`.
- **Punti aperti:**
  - le regole di crisi non sono state viste da un clinico né provate su madrelingua;
  - le allusioni senza parole esplicite non sono misurate;
  - 2–4 frasi brevi di disagio su 10 non vengono riconosciute;
  - i numeri di aiuto vanno ricontrollati a ogni versione;
  - le due liste etichettate di crisi e quella del disagio sono consumate: per una nuova misura servono frasi nuove.

## Joi 6.5.7 (23/12/2026): le conoscenze avanzate — MixtureVitae, ConceptNet e SFT in sette lingue
- **Pagina:** `Joi_6_5_7_conoscenze_mixturevitae_conceptnet_gpl-3.0.html`, 983.525.049 byte, dalla 6.5.6 con
  `python3 sapere/strumenti/sapere657.py <pagina 6.5.6> <cartella esportata> <uscita>`. SHA-256 `505c47e03584d41aa12a37d2869f0f14f220082f16f68f5a21e8a086e4f0ceff`.
  Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, dati e modelli in `/home/user/vitae/`.
- **Dove sta il lavoro:** cartella `sapere/` con `LEGGIMI.md` e `PROTOCOLLO.md`; sezione 17 di `joi65/README_6_5.md`.
- **Misure:** prova finale (una volta) col titolo 0,933, con un sinonimo 0,420 (senza ConceptNet 0,113); domande umane 0,434 contro 0,520 di BM25; domande cieche nella
  pagina 145 su 210 contro 68; mondo identico, nessun errore.
- **Scoperte:** MixtureVitae contiene solo una parte di Wikipedia, e in `wikimedia/wikipedia` 20231101.en mancano voci di base («Water», «Heart»): prese dalla copia 20220301.
- **Corretto:** le domande su dosi mortali non erano coperte dalle regole di crisi della 6.5.6 (`sapere/js/crisi657.js`). La 6.5.6 da sola ha ancora questo difetto.
- **Punti aperti:**
  - domande con parole comuni 54 su 105; le cause spesso non escono («perché il ferro arrugginisce?»);
  - se l'articolo manca, Joi risponde comunque una volta su quattro (in spagnolo una su due);
  - la somma codificatore + BM25 non è misurata sulle domande umane;
  - regole di crisi mai viste da un clinico;
  - le 210 domande cieche sono consumate.

## Joi 6.5.8 (23/12/2026): fatti precisi, domande di persone vere, emozioni sfumate
- **Pagina:** `Joi_6_5_8_domande_vere_fatti_emozioni_gpl-3.0.html`, 1.101.889.665 byte, dalla 6.5.7 con
  `python3 vere/strumenti/vere658.py <pagina 6.5.7> <esportato> <uscita> <sapere658>`. SHA-256 `0fd77dfbca7e30353c33cf6683ae8aed80490da3e780068d89b4cb3c5a3517f4`.
  Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, dati e modelli in `/home/user/vere/`.
- **Dove sta il lavoro:** cartella `vere/` con `LEGGIMI.md` e `PROTOCOLLO.md`; sezione 18 di `joi65/README_6_5.md`.
- **Misure:** cieche nella pagina, fatti 99 su 105 (6.5.7: 42), tutti i giorni 40 su 105 (39); domande umane 89 su 816 (50); precisione dei fatti 70,9% (validazione 82,1%, tarata);
  codificatore + BM25 0,565 contro 0,520 di BM25 su StackExchange; emozioni F1 0,38–0,44.
- **Regressione:** mondo 12/12 identico, crisi invariate, nessun errore; vecchie 210 domande 154 (145).
- **Attenzione:** due pagine aperte insieme in Chromium superano i 16 GB della macchina: farne girare una alla volta.
- **Punti aperti:**
  - domande in due passi («quanti anni ha il regista di…») e omonimi: gli errori veri dei fatti;
  - «a che temperatura fonde il ferro?» in it, de, pt: frase senza senso dal modulo del mondo della 6.4, difetto vecchio;
  - le domande di tutti i giorni e i «perché» restano deboli;
  - quante risposte dei volontari siano ancora sbagliate dopo il secondo vaglio non è misurato;
  - regole di crisi mai viste da un clinico; nessuna prova con madrelingua;
  - le cieche di `vere/prove/cieche.json` sono consumate.

## Joi 6.5.9 (25/12/2026): cerca, legge e dice quanto è sicura
- **Richiesta:** «procedi nel miglioramento dove ci sono i limiti che hai elencato e raggiungi come minimo il 90% nelle domande umane vere più difficili».
- **Pagina:** `Joi_6_5_9_lettura_onesta_gpl-3.0.html`, 2.143.655.901 byte, dalla 6.5.8 con `python3 lettore/strumenti/pagina659.py <pagina 6.5.8> <uscita> <v659/pagina> <v659>`. SHA-256 `ab401b0e626ff4f68d1efba25158e52ac953c58458fdc307358fad7c0ecc73c0`. P4 è misurata sulla pagina `d738aa5e…`, uguale tranne la rete sulla salute.
  Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, dati e modelli in `/home/user/v659/`. Consegnata in parti sotto 400 MB (`lettore/strumenti/consegna.py`).
- **Dove sta il lavoro:** cartella `lettore/` con `LEGGIMI.md` e `PROTOCOLLO.md`; sezione 19 di `joi65/README_6_5.md`.
- **Misure:** P2 (mai viste) 214 su 786 contro 21 della 6.5.8; P1 283 su 816 contro 89; P3 (mai viste, tutte diverse) 379 su 1214 contro 105; **P4 (mai viste, stesso lettore della versione consegnata) 352 su 1150 contro 88**; mie 210 cieche lette a mano 111 contro 99. P1, P2, P3 e le cieche sono sulla prima versione congelata.
  **Il 90% su tutte non è raggiunto.** Quando si dice sicura: P3 (prima versione) 97 su 114, l'85%; P4 30 su 35 lette a mano, l'86% [71–94], 28 su 35 per il conto automatico. **Il 90% non è raggiunto.**
- **Rete sulla salute** (`lettore/js/salute659.js`, dopo le regole di crisi): veleni, sintomi, gas, farmaci e dosi, neonati e gravidanza, animali. Al primo tentativo 34 frasi vere su 40; mai vista da un clinico. Non deve toccare ciò che dicono le regole di crisi: a ogni modifica rifare `node lettore/prove/salute.js` e `node lettore/prove/salute_crisi.js`, e provarla **nella pagina**.
- **Regressione:** mondo 12/12 identico (pagina di P4), crisi e dosi mortali invariate, nessun errore.
- **Attenzione:**
  - la pagina è vicina al limite di 2.147.483.647 byte: per aggiungere qualcosa va tolto altro;
  - con sette lingue in uso occupa 5–7 GB di memoria: una pagina alla volta;
  - soglia e regola di «sicura» stanno in `js/scelta659.js` (`sicura`) e in `scelta.json.gz` (campi `sicura` per la lettura e `sicuraFatti` per Wikidata, tutti e due 0,85); se cambiano, vanno rimisurate su domande nuove;
  - «che cos'è X?» (`cosE` in `js/cerca659.js`) è fatta di regole ed elenchi scritti a mano: a ogni modifica rifare le prove con le parole vuote delle altre lingue («what is war?», «cos'è un cavallo?»).
- **Domande di prova consumate:** P1, P2, P3, P4 e `lettore/prove/cieche.json`. P1, P2, P3 e P4 non valgono più come prova. Poi anche P5 (6.6): vedi sotto.
- **Punti aperti:**
  - «quanti…»: 104 risposte su 338 (validazione) non sono un numero ma un titolo, una data o un pezzo di frase. Da provare: la prima risposta che sia davvero una quantità, altrimenti «non lo so»; va misurato su domande nuove;
  - superlativi, domande in due passi, omonimi: gli errori più frequenti; quando si dice sicura, l'errore tipico è trascurare una parola della domanda («original», «ambientato»);
  - domande fatte a Google, in inglese: 43 giuste su 300;
  - frasi di chiacchiera prese da persone vere («suono in una band», «vivo in Michigan»): si potrebbero sostituire con risposte vere su Joi;
  - «perché» e «come»: 31 giuste su 84;
  - risposte che non sono nomi, numeri o date possono restare in inglese;
  - un modello linguistico aperto nella pagina farebbe di più (Qwen3 4 miliardi, a memoria: 43% in inglese e 31% in italiano su 58 domande per lingua) ma pesa 3,8 GB e genera invece di estrarre: nella 6.5.5 l'utente aveva scelto di non generare, quindi si chiede prima;
  - nessuna prova con madrelingua.

## Joi 6.6 (25/12/2026): la metacognizione (MAC)
- **Richiesta:** integrare `mac2.js` (MAC 2.1.0, dell'utente) come livello di controllo metacognitivo: più componenti confrontano le proprie previsioni, riconoscono le proprie debolezze e aggiornano la fiducia reciproca. Il messaggio finiva con i due punti: forse mancava qualcosa.
- **Pagina:** `Joi_6_6_metacognizione_gpl-3.0.html`, 2.143.959.758 byte, dalla 6.5.9 con `python3 metacognizione/strumenti/pagina660.py <pagina 6.5.9> <uscita> metacognizione/dati/esperienza.bin.gz`. SHA-256 `a48c85e10d8f8adb1f2e8d26f852a74d0e4c41016e5497cdb493cdbedbfc4631`. Restano 3,5 MB sotto il limite. Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, i dati in `/home/user/v660/`.
- **Dove sta il lavoro:** cartella `metacognizione/` con `LEGGIMI.md` e `PROTOCOLLO.md`; sezione 20 di `joi65/README_6_5.md`. `js/mac2.js` non va modificato; le opzioni stanno in `js/meta660.js`.
- **Misura cieca P5 (900 domande):** fiducia 0,1740 contro 0,1757 di Brier, **nessuna differenza dimostrata**; sulle 300 di Google migliora (0,139 contro 0,148). Sbagliate 375 contro 407, giuste 237 contro 245, «non lo so» 288 contro 248; sicure 20 su 22 contro 18 su 21. Imparare dopo: 0,2179 contro 0,2203 (persona simulata).
- **Regressione:** aiuto in crisi 149/149 e salute 80/80 identici nella pagina, nessun errore.
- **Domande di prova consumate:** anche P5. Restano 945 domande di prova di Mintaka e 2886 di Natural Questions Open (validazione). Queste ultime sono dichiarate di sviluppo dalla 6.5.9: prima di usarle controllare che non siano state guardate.
- **Punti aperti:** nessuna prova con persone vere che correggono Joi; MAC si applica solo alle risposte cercate, non a senso comune, articoli e conversazione; Joi non impara la risposta giusta, solo quanto fidarsi; frasi non riviste da madrelingua; licenza di `mac2.js` non dichiarata nel file.

## Joi 6.7 (25/12/2026): le reti allargate e il filo del discorso
- **Richiesta:** dopo i calcoli (`joi65/prove/reti_66/LEGGIMI.md`) l'utente ha approvato «tutti e quattro i punti»: Brain a 4096 neuroni; la sua memoria nel dialogo solo se una prova mostra che aiuta; piccola rete di contesto; crisi e salute identiche. In una pagina nuova, lasciando intatta la 6.6.
- **Pagina:** `Joi_6_7_brain4096_filo_del_discorso_gpl-3.0.html`, 2.144.618.935 byte, SHA-256 `24d627034988811bd21c0990c68867d9ead086b7ab8cc22e7ef7a1eaa82a3d56`, dalla 6.6 con `python3 reti67/strumenti/pagina670.py <pagina 6.6> <uscita> reti67/dati/filo670.bin.gz`. Restano 2,9 MB sotto il limite di Chromium. Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, i dati in `/home/user/v670/`.
- **Consegna:** in quattro parti sotto 400 MB più la pagina che le riunisce (`lettore/strumenti/consegna.py`, nome breve `Joi_6_7`).
- **Dove sta il lavoro:** cartella `reti67/` con `LEGGIMI.md`; sezione 21 di `joi65/README_6_5.md`.
- **Esito dei quattro punti:** (1) fatto: 1024 neuroni di adesso più 3072 di memoria, in WebAssembly; un turno fa AUC 0,92 contro 0,54. (2) La memoria del Brain **non aiuta** a capire di chi si parla (−0,56 ± 0,27 punti sullo sviluppo): **non collegata**. Al suo posto il «filo del discorso», una piccola rete sulle cose nominate. (3) Fatto: 57,2% contro 49,8% (controllo, il test era già usato). (4) Fatto: nella pagina definitiva 152 risposte di crisi su 152 e 84 di salute su 84 identiche alla 6.6.
- **Filo, test di ConvMix (28.280 domande, solo fatti):** giuste 9,4% contro 0,1% della 6.6 e 9,3% con la domanda completata da una persona; risposte non riconosciute giuste 4,9% contro 1,6%. Il test è stato letto più volte mentre si correggevano difetti visti nella pagina: non è più cieco.
- **Filo, catena intera** (24 domande di ConvMix per 7 lingue): giuste 28,0% contro 4,2% della 6.6 e 37,5% con la domanda completata da una persona; campione piccolo.
- **Attenzione:** per provare il filo non bastano le domande di seguito. Servono anche domande intere in fila (`prove/filo_intere.js`) e argomenti fuori da ConvMix (`prove/filo_generi.js`): la prima versione passava il test e sbagliava lì. In JavaScript non usare `s * 1103515245 % 2**31` come generatore: perde cifre e ripete pochi valori.
- **Punti aperti:** nazioni e città lasciate com'è in un caso su tre o quattro; frasi delle sei lingue straniere tradotte in automatico; nessuna prova con persone vere; il predittore dell'ingresso del Brain non prevede (errore 0,99); un giorno la memoria del Brain potrebbe servire dove manca un elenco esatto (tono, argomento), non provato.

## Joi 6.8 (26/12/2026): la rete del grafo e le domande di seguito
- **Richiesta:** «Procedi nel miglioramento dove ci sono i limiti elencati» (quelli della 6.7: domande di seguito, nazioni e città, prova davvero cieca, traduzioni automatiche, Brain che riparte da zero). Pagina nuova, la 6.7 resta intatta.
- **Pagina:** `Joi_6_8_grafo_dei_fatti_gpl-3.0.html`, 2.145.394.602 byte, SHA-256 `4f4e349234c91b182c04ba9df82f50cff858730bfef919771d89dc04ba0a270a`, dalla 6.7 con `python3 grafo68/strumenti/pagina680.py <pagina 6.7> <uscita>`. Restano 2,1 MB sotto il limite di Chromium. Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, i dati in `/home/user/v680/`.
- **Dove sta il lavoro:** cartella `grafo68/` con `LEGGIMI.md` e `PROTOCOLLO.md` (scritto prima di aprire le prove cieche); sezione 22 di `joi65/README_6_5.md`.
- **Che cosa c'è di nuovo:** (1) una rete che sceglie la riga delle schede di Wikidata che risponde, con fiducia tarata; (2) il filo del discorso riaddestrato su domande umane, su CANARD e su dialoghi in cui «lì» è la risposta appena data, e che decide insieme al grafo; (3) «there/lì» riscritto bene («in Paris»); (4) il Brain nuovo rilegge le conversazioni di un salvataggio vecchio.
- **Prove cieche, aperte una volta sola:** domande di seguito giuste 25,3% → 33,8% (+8,4 [+3,7; +13,5], 154 domande, 6 lingue); in CANARD la cosa giusta 19,5% → 50,0% (1792 domande vere, inglese); in ConvQuestions, conversazioni vere in inglese, risposte giuste 40,4% → 45,0% (+4,6 [+0,4; +9,0], 240, catena intera); **domande intere nessun cambiamento** (34,2% → 34,2%, 360).
- **Controlli:** 152 risposte di crisi su 152 e 84 di salute su 84 identiche alla 6.7; migrazione dalla 6.6 e dalla 6.7 a posto; nessun errore di pagina.
- **Consegna:** in quattro parti più la pagina che le riunisce (`Joi_6_8`), mandate il 26/12/2026. L'ambiente ora può raggiungere `qa.mpi-inf.mpg.de` (solo https); il test di ConvQuestions è stato letto e non è più cieco.
- **Attenzione:** le domande umane mai usate stanno finendo. Della parte di prova di Mintaka ne restano 1031 con risposta utilizzabile (vanno bene solo come domande intere: quelle da accorciare sono finite); per il nederlandese non ce ne sono. Due addestramenti insieme si bloccano: uno alla volta, con `PROC=2` per il filo.
- **Punti aperti:** le domande di seguito hanno la risposta giusta fra una volta su tre e quasi una su due (33,8% in B, 45,0% in D): il limite ora è trovare la risposta, non capire di che cosa si parla; 1,1% di domande intere completate a torto (0,4% nella 6.7); frasi delle sei lingue straniere non riviste da madrelingua; nessuna prova con persone vere che parlano con Joi.

## Esperimento «dinamica fra moduli» (27/12/2026): non è una versione di Joi
- **Richiesta:** «Sì, prepara l'esperimento», sull'ipotesi dell'utente: aggancio temporale, metastabilità e meno dimensioni come elementi necessari per l'emergenza della coscienza di Joi. Pagina non toccata: l'ultima versione resta la 6.8.
- **Dove sta:** cartella `dinamica/` con `LEGGIMI.md` e `PROTOCOLLO.md` (14 previsioni registrate prima). Motore in WebAssembly, dati in `/home/user/v690/`.
- **Esito:** le tre dinamiche nascono solo se i moduli **si influenzano**; i soli tempi di soggiorno non bastano. 12 previsioni giuste, 2 sbagliate: i tempi quasi fissi ostacolano l'aggancio quando i ritmi sono diversi; l'influenza non migliora il riconoscimento del tipo di conversazione (+0,02 [−0,04; +0,09]), dove un filtro semi-markoviano ordinario fa meglio (99,5% contro 99,1%, ultima lettura 98,3%). **Non va nella pagina.** Non dice nulla sull'esperienza cosciente: non chiamarla «coscienza».
- **Difetto trovato nella 6.8 (c'è già nella 6.6), corretto poi nella 6.9:** la salienza è sempre 1,0 e l'energia scende a 0 dopo 8–10 messaggi, perché `tanh(norma del contesto + …)` in `Brain.step` era tarata per pochi neuroni. Registro preferito sempre «conversazionale», curiosità senza peso. Correggerlo cambia il comportamento: chiedere prima all'utente e rifare i controlli (crisi e salute comprese).
- **Prova consumata:** `cieca_it` e `cieca_en` del riconoscimento del tipo di conversazione.

## Joi 6.9 (27/12/2026): attenzione, energia e dinamica dell'insieme
- **Richiesta:** «Sì, correggi attenzione ed energia ma implementa anche modifiche affinché le tre parti dell'ipotesi siano completamente applicate nella prossima versione (assicurati non ci siano peggioramenti)». La 6.8 resta intatta.
- **Pagina:** `Joi_6_9_dinamica_dei_moduli_gpl-3.0.html`, 2.145.446.453 byte, SHA-256 `fbe13562362a7e9fb30fe31f913bf380848aff05d426914030934c987c858a4b`, dalla 6.8 con `python3 insieme69/strumenti/pagina690.py <pagina 6.8> <uscita>`. Restano 2,0 MB sotto il limite di Chromium. Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, i dati in `/home/user/v690/`.
- **Dove sta il lavoro:** cartella `insieme69/` con `LEGGIMI.md` e `PROTOCOLLO.md`; sezione 23 di `joi65/README_6_5.md`.
- **Che cosa c'è di nuovo:** (1) attenzione ed energia vive; (2) cinque moduli che si influenzano, con aggancio, stato comune metastabile e poche dimensioni effettive; (3) lo stato comune tiene aperto l'ascolto; (4) «che bella notizia» non va più a chi sta male.
- **Prove cieche:** 18 previsioni, 3 sbagliate (C5, C8, C11). Pagina definitiva su 257 frasi italiane nuove: sfoghi accolti 71,9% → 95,7%; altre sei lingue 88,1% → 96,6%. Crisi 152 su 152, salute 84 su 84, P5 45 su 45 identiche alla 6.8.
- **Divisioni consumate:** `vario_test`, `vario_test2`, le `test` dei dialoghi in sette lingue (lette tutte da C1–C3; nella pagina usati solo i primi 15 circa in italiano).
- **Attenzione:** chiamarla «dinamica fra moduli», mai «coscienza». La taratura della regola d'ascolto è chiusa: l'utente ha già segnalato un ciclo di rifiniture senza fine.
- **Punti aperti:** sfoghi isolati trattenuti un po' meno (94,8% contro 97,2%); «I want to end this job» riceve un testo di diritto; l'aggancio dei ritmi non dà un guadagno misurabile; frasi delle sette lingue non riviste da madrelingua; nessuna prova con persone vere.
- **Consegna:** in quattro parti più la pagina che le riunisce (`Joi_6_9`), mandate il 27/12/2026.

## Joi 6.9.1 (27/12/2026): cenni e ascolto
- **Richiesta:** «Procedi con le migliorie nei limiti elencati» (i quattro della 6.9). La 6.9 resta intatta.
- **Pagina:** `Joi_6_9_1_cenni_e_ascolto_gpl-3.0.html`, 2.145.453.445 byte, SHA-256 `0f2ba22822355c8b5856b30b473ef670884b63f3956d6c30250bff9493e49306`, dalla 6.9 con `python3 insieme691/strumenti/pagina691.py <pagina 6.9> <uscita>`. Restano 2,0 MB sotto il limite di Chromium. Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, i dati in `/home/user/v691/`.
- **Dove sta il lavoro:** cartella `insieme691/` con `LEGGIMI.md` e `PROTOCOLLO.md`; sezione 24 di `joi65/README_6_5.md`.
- **Che cosa c'è di nuovo:** due piccole letture addestrate: una riconosce i cenni («sì, posso provarci»), che non fanno più cadere l'ascolto; l'altra decide se una frase resta nell'ascolto, al posto delle soglie a mano.
- **Prova cieca:** 8 previsioni su 10 reggono. Dopo uno, due, tre cenni Joi ascolta ancora 85, 71, 60% (6.9: 31, 11, 4); sfoghi isolati 92,5% → 93,9% (6.8: 96,9%). Non reggono il terzo cenno (previsto 65) e i cenni accolti nella pagina (63%, previsto 70). Costo: ascolto a torto 2,8% → 3,1% nei dialoghi interi, 9,4% → 12,9% subito dopo uno sfogo. Crisi 152 su 152, salute 84 su 84, P5 45 su 45 identiche alla 6.9.
- **Ritmo comune:** cercato un guadagno e non trovato; il disaccordo fra moduli non prevede gli errori (AUC 0,519). Non riprovarci senza un'idea nuova.
- **Prova con persone:** pronta in `insieme691/persone/pronte/` (la pagina da mandare e quella dei risultati, con la chiave). Se l'utente porta i file dei risultati, si leggono con la seconda pagina.
- **Dati di prova consumati:** `cieca_*`, `vario_cieca_*`, `persone_cieca_*`, `cenni_cieca_*`. Restano circa 1.450 sedute CACTUS mai estratte con pensieri mai visti (divisione «test»).
- **Punti aperti:** «Voglio chiudere con questo lavoro» dopo uno sfogo non viene ascoltato in italiano e spagnolo (in inglese sì); il cenno dopo uno sfogo lieve si perde; la frase d'ascolto scelta a volte non c'entra; frasi non riviste da madrelingua; nessuna prova con persone ancora fatta.
- **Consegna:** in quattro parti più la pagina che le riunisce (`Joi_6_9_1`), mandate il 27/12/2026.

## Joi 6.9.2 (27/12/2026): la relazione con chi parla
- **Richiesta:** «Sì, procedi con i quattro dataset e con il miglioramento generale di questo ambito» (Joi come compagna virtuale; dataset R-U-A-Robot, Multi-Session Chat, CompanionSafe, INTIMA). La 6.9.1 resta intatta.
- **Pagina:** `Joi_6_9_2_relazione_gpl-3.0.html`, 2.146.734.791 byte, SHA-256 `a2917f8d85be9dc6df3f82358aa8a924d313e6a7876a615e4cd427e8e35c758e`, dalla 6.9.1 con `python3 relazione692/strumenti/pagina692.py <pagina 6.9.1> <uscita>`. **Restano solo 0,75 MB sotto il limite di Chromium:** la prossima versione deve fare spazio. Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, i dati in `/home/user/v692/`.
- **Dove sta il lavoro:** cartella `relazione692/` con `LEGGIMI.md` e `PROTOCOLLO.md`; sezione 25 di `joi65/README_6_5.md`.
- **Che cosa c'è di nuovo:** regola fissa per chi si dice minorenne; Joi sempre onesta sul fatto di essere un programma, senza età; dipendenza non festeggiata; 34 situazioni affettive con risposte a mano; ricordi salvati e ritrovati in sette lingue; «com'è andata?» il giorno dopo; 4% della banca nascosto.
- **Prove cieche:** P1 91–97%, P4 89–96%, P2b 48,3% → 65,0% (secondo tentativo: il primo, 47,5%, non reggeva). Non reggono anche P5 (1,17% contro 1%), P6 al primo colpo e P7 (AUC 0,736 contro 0,75). Controlli: risposte di crisi, dosi letali, salute e P5 della 6.5.9 identiche alla 6.9.1 (su 404 frasi ne cambiano 8, neutre); salvataggio dalla 6.9.1, ricaricamento e «dimentica» senza errori.
- **Lezione:** le prove cieche misuravano il ritrovamento dei ricordi, non il salvataggio, che non funzionava. Provare sempre il giro completo nella pagina.
- **Dati di prova consumati:** test di R-U-A-Robot e di Multi-Session Chat (tradotto), tutto INTIMA e quasi tutto il girlfriend-chat, test di CompanionSafe.
- **Punti aperti:** una risposta su tre fuori tema nei messaggi veri; la risposta a chi racconta un fatto viene dalla banca ed è spesso strana (Joi si attribuisce lavori e animali): è il prossimo punto naturale. Un solo giudice; frasi non riviste da madrelingua; nessuna prova con persone.
- **Consegna:** in quattro parti più la pagina che le riunisce (`Joi_6_9_2`), mandate il 27/12/2026.
- **File temporanei cancellati (si rigenerano):** `/home/user/vitae/pronti_*.pkl`, servono solo a rifare l'addestramento della 6.5.7 e 6.5.8 (`sapere/strumenti/addestra_sapere.py`).
- **Da non rifare:** l'utente ha già segnalato un ciclo di rifiniture senza fine. Il riconoscitore è chiuso.

## Joi 7.0 (28/12/2026): il grafo di sinergia scrive la risposta
- **Richiesta:** usare il «grafo di sinergia» dell'utente (prototipo v2) come modello collegato che scrive le frasi; poi «Non usare Qwen, collegalo direttamente a Joi se vuoi testarlo». La 6.9.2 resta intatta.
- **Pagina:** `Joi_7_0_sinergia_gpl-3.0.html`, 2.146.915.179 byte, SHA-256 `14784cdb9d42f9aacd2cad192255cc4cf265951b3e45dc60cb03e6fde7c1cd59`, dalla 6.9.2 con `python3 sinergia70/strumenti/pagina700.py <pagina 6.9.2> <uscita>`. **Restano 0,57 MB sotto il limite di Chromium.** Non è nel repository né su Hugging Face (la pubblica l'utente). Nella sessione stava in `/home/user/joi65/`, i dati in `/home/user/v700/`.
- **Dove sta il lavoro:** cartella `sinergia70/` con `LEGGIMI.md` e `PROTOCOLLO.md`; sezione 26 di `joi65/README_6_5.md`.
- **Che cosa c'è di nuovo:** 60 aperture × 44 chiusure scritte a mano in sette lingue, scelte dal grafo per energia minima; parla solo dove Joi era debole (banca, enciclopedia fuori tema, «ti leggo in…», «mi dispiace» senza disagio); pollici con la regola `contrasto_sfera`.
- **Prove cieche:** primo giro 0,33 → 0,84 (soglia 1,00 non raggiunta), secondo giro su messaggi nuovi 0,23 → 0,97 (+0,74 [0,60; 0,89]; soglia mancata di poco), fuori luogo 80% → 37%. Dopo la prova ci sono state quattro correzioni tarate e non validate (salute due volte, filo fra i turni, banca al posto delle conoscenze): 13 risposte su 160 cambiano davvero, non rivotate.
- **Controlli sulla pagina definitiva:** 404 frasi, nessuna risposta su crisi, dosi, salute e P5 cambia (al primo colpo il grafo copriva l'avviso su una domanda olandese: corretto); 38 frasi innocue cambiano. Pollici salvati, ripresi e cancellati nella pagina vera. Regola fissa per i minorenni invariata.
- **Lezione per le prove:** mai `document.body.textContent` o `innerText` sulla pagina (2 GB: la scheda cade). La pagina `riunisci` in Chromium vuole un volume di almeno 22 GB: con meno dice «Failed to fetch» (limite dei blob: un decimo del volume).
- **Dati di prova consumati:** 240 messaggi del frammento 07 di WildChat e 80 turni di prova di Multi-Session Chat; gli altri 6.200 circa del frammento 07 non sono mai stati letti (`/home/user/v700/w07.json`, si riscaricano).
- **Punti aperti:** più di una risposta su tre fuori luogo; enciclopedia fuori tema e ascolto a vuoto dove il grafo tace; Joi non scrive testi su richiesta; poche frasi, quindi ripetizioni; pollici mai provati con persone; un solo giudice; frasi non riviste da madrelingua.
- **Da non rifare:** un terzo giro di rifiniture sulle etichette. Il prossimo guadagno viene da frasi nuove o da un modo di comporle, non da altre soglie.
- **Consegna:** in quattro parti più la pagina che le riunisce (`Joi_7_0`).

## Ripartenza dalla 6.9.2 (28/12/2026)
- **Richiesta:** «Ripartiamo dalla 6.9.2: prova a pensare a nuova implementazioni avanzate per questa versione guardando a bioinformatica e neuroscienze». La base torna la 6.9.2 (rimandata all'utente, stessa impronta); la 7.0 resta da parte.
- **Grafo come reranker della banca** (proposta dell'utente): misurato in `sinergia70/prove/reranker/`; da solo non basta (tetto della banca 0,76 contro 1,02 del grafo), insieme c'è spazio (1,29).
- **Idee provate in piccolo:** `idee_bio/LEGGIMI.md`. Proposte all'utente, in attesa di risposta.
- **Seconda parte della ricerca** («Interessante, continua con la ricerca»): `idee_bio/ricerca2/`. Arbitro da solo quasi inutile (perfetto 0,38 contro 0,26); riconoscere le richieste che non sa soddisfare e ammetterlo vale di più (0,69 stimato, da validare alla cieca); filtro «non-sé» conferma 0,89 in sette lingue; splicing e «quadro di te» scartati. Nessuna pagina modificata, in attesa della scelta dell'utente.
- **Nuove implementazioni:** l'utente ha precisato «Intendevo con la ricerca di nuove implementazioni». Elenco in `idee_bio/NUOVE_IDEE.md`, in attesa della sua scelta; niente è stato costruito.

## Joi 6.9.3 (29/12/2026): sei moduli in C++ (WebAssembly)
- **Richiesta:** «attua queste cinque modifiche: Implementa il CTCS-HRRL, l'aggiunta al modello del sonno, della curiosità, replicazione del corpo fungiforme, memoria prospettiva e l'uso del repository di vg su github. Usa C++ con Webassembly.» (sei voci, fatte tutte). Base: la 6.9.2, che resta intatta.
- **Pagina:** `Joi_6_9_3_moduli_gpl-3.0.html`, 2.147.186.648 byte, SHA-256 `9372b733a9466e87bf2af3bcf837276de4b997ecd2cc2782cfd5ebd575278872`, dalla 6.9.2 con `python3 moduli693/strumenti/pagina693.py <pagina 6.9.2> <uscita> moduli693/dati/joimoduli693.js moduli693/dati/pesi693.bin.gz` (il modulo compilato e i pesi sono nel repository). Consegnata il 29/12/2026 in quattro parti più la pagina che le riunisce. Non pubblicata su Hugging Face: lo fa l'utente.
- **Dove:** `moduli693/` (LEGGIMI, PROTOCOLLO con le previsioni scritte prima, PROVE_SONNO). C++ in `cpp/`, collegamento in `js/`, sorgenti di vg e librerie in `terzi/` con due correzioni per i 32 bit, licenze in `LICENZE.txt`.
- **Costruire:** `strumenti/compila.sh wasm`, `strumenti/pesi693.py`, `strumenti/pagina693.py` (parte 6 del LEGGIMI). Serve emsdk (`/home/user/emsdk` in questa sessione).
- **Da non rifare:** classi latenti per la curiosità (non aggiungono niente), dimenticare con il ripasso (peggio che perdere il più vecchio), gradiente intero di L_J (impara peggio), agente del corpo che continua a imparare mentre vive (peggiora: spinta 20,95 contro 1,88 da fermo).
- **Punti aperti:** vg nel sonno conta solo con più di dieci ricordi circa, e che i legami siano migliori non è dimostrato; l'agente dell'iniziativa ha imparato da persone simulate; «ricordami di mandarti…» non viene girato dal punto di vista di Joi; nessuna notifica a pagina chiusa.
- **Dati di prova consumati:** scene B della memoria prospettica; 28 chat di prova di Multi-Session Chat (semi 6930 e 6931 di `prove/estrai_conv.py`).
- **Memoria del computer:** pagina aperta più tre simulazioni del corpo hanno esaurito i 16 GB durante una ricarica; le prove del corpo vanno fatte senza browser, o due alla volta al massimo.
- **Difetti trovati dopo la consegna, ancora da correggere:** `cpp/varianti.hpp` alterna spesso due sole forme (sceglie i pezzi meno usati, non le frasi); «tra 20 minuti» può arrivare fino a 59 secondi prima; il mazzo delle frasi fisse può ripetere l'ultima al cambio di mazzo.
- **Prova senza vg:** `moduli693/prove/senza_vg/ESITO.md`. Una lista fa lo stesso lavoro di vg con metà del modulo. Togliere vg dalla pagina lo decide l'utente, che l'aveva chiesto: deciso il 29/12/2026, fatto nella 6.9.4 insieme ai promemoria che arrivavano fino a 59 secondi prima.

## Joi 6.9.4 (29/12/2026): risposte a tema, promemoria puntuali, niente vg
- **Richiesta:** «Sì, prepara la 6.9.4 procedendo con i tre punti elencati»: togliere vg dalla pagina, correggere l'anticipo dei promemoria e aggiungere frasi fisse, lavorare sulle risposte fuori tema. Base: la 6.9.2 con i moduli della 6.9.3.
- **Pagina:** `Joi_6_9_4_risposte_gpl-3.0.html`, 2.039.666.156 byte, SHA-256 `6521febcd283fa859258797cd81ae957ac2b8e9f1c7628f0d82ada8838d74e09`. Restano circa 108 MB sotto il limite di Chromium. Si ricostruisce come in `risposte694/LEGGIMI.md`, «Ricostruire» (modulo compilato e rete in `risposte694/dati/compilati/`). Non pubblicata su Hugging Face: lo fa l'utente.
- **Dove:** `risposte694/` (LEGGIMI, PROTOCOLLO scritto prima della prova cieca), sezione 27 di `joi65/README_6_5.md`.
- **Che cosa c'è di nuovo:** una rete riconosce fra 106 argomenti; le risposte si compongono con frasi scritte a mano in sette lingue; della vecchia banca restano visibili circa 24 mila frasi su 80 mila per lingua, le altre sono tolte davvero dal file.
- **Prova cieca (seme 6940, 89 messaggi):** voto medio 0,52 → 1,12 (+0,61 [0,37; 0,82]); fuori posto 54 → 18; «parla come una persona» 28 → 1; fatti dati per scontati 4 → 5, non migliorati. Quattro correzioni dopo la prova, non rivotate (LEGGIMI, «Misure»): la più grossa è la seconda lettura delle frasi problematiche, perché il cancello della 6.5.5 prendeva per problema quasi una frase su due che nomina un parente.
- **Controlli sulla pagina definitiva:** 404 frasi: 0 delle 275 risposte protette cambiate rispetto alla 6.9.3, 13 delle altre 129; scene 160 verifiche su 163 (le tre rosse: «J'ai une sœur qui habite à Lyon» presa per problematica; il pensiero notturno in inglese e olandese con cinque ricordi, come nella 6.9.3 senza vg); 0 errori; parti da scaricare riunite nel browser.
- **Da non rifare:** nuove soglie sul riconoscitore; il coseno o la sola lettura lineare per distinguere le frasi problematiche: funziona solo aggiungendo frasi innocue sui parenti (`strumenti/problema694.py`).
- **Punti aperti:** una risposta su cinque fuori posto; frasi generiche che non riprendono le parole dell'utente; ascolto a vuoto e «Che bella notizia» a sproposito; frasi problematiche ancora con errori nei due sensi (falsi allarmi 10 su 640 messaggi normali in inglese, prima 52; su 21 frasi brutte nuove 9 ricevono un dissenso, 12 una risposta neutra o sull'argomento); un solo giudice; frasi non riviste da madrelingua.
- **Proposta, non richiesta:** una prova piccola con Grammatical Framework per costruire frasi che riprendano le parole dell'utente.
- **Dati di prova consumati:** 14 chat di prova di Multi-Session Chat, seme 6940.
- **Memoria del computer:** due pagine in `/dev/shm` più il browser (fino a 8,2 GB dopo sette lingue) superano i 16 GB; tenerne una sola. La ricarica della stessa scheda arriva a 10,7 GB: con pagina e parti in `/dev/shm` il sistema chiude il browser («Page crashed»), non è un errore della pagina.

## Joi 6.9.5 (30/12/2026): i due corpi collegati
- **Richiesta:** «Ok, ora bisogna collegare l'omeostasi al corpo fisico di Joi». Base: la 6.9.4.
- **Pagina:** `Joi_6_9_5_due_corpi_gpl-3.0.html`, 2.039.774.061 byte, SHA-256 `edafe09e6f4f6f5b6eef39a597958aa1ecd8726fb5e074d8c8c30e8aa0b4b935`. Si ricostruisce con `python3 corpo695/strumenti/pagina695.py <pagina 6.9.4> <uscita> <cartella del corpo>`. Non pubblicata su Hugging Face: lo fa l'utente.
- **Dove:** `corpo695/` (LEGGIMI con misure, limiti e fonti), `motore_c/joi_energia.cpp`, `omeostasi/js/`, `joi65/corpo.html`, `joi65/worker_motore.js`; sezione 28 di `joi65/README_6_5.md`.
- **Che cosa c'è di nuovo:** i muscoli (MuJoCo) mandano i joule spesi alla fisiologia (Physiomodel), che li paga con cuore, respiro, zuccheri e calore; ossigeno e lattato decidono quanto in fretta i muscoli si stancano e recuperano; il torace respira, la pelle cambia colore. Joi fa serie di movimenti a parole in sette lingue, si ferma da sola prima di cadere e dice come si sente. Chat dentro la scheda del corpo.
- **Errori della 6.5.3 corretti:** pompa muscolare al contrario, limite di 40 W (era un difetto), respiro che non seguiva lo sforzo, sforzo che non scaldava, lattato quasi mai consumato. A riposo il corpo è uguale a prima.
- **Il sé:** riaddestrato sul corpo corretto; su due orari mai usati 1,26 e 1,29 contro 2,11 e 2,27 dei pesi della 6.9.3 (più basso è meglio). Non sceglie quasi mai di camminare o correre: fra i suoi bisogni non c'è quello di muoversi.
- **Controlli sulla pagina definitiva:** 404 frasi: 0 delle 275 risposte protette cambiate rispetto alla 6.9.4, 15 delle altre 129 (varianti dello stesso tipo, stesse risposte giuste); scene 159 verifiche su 163 (tre rosse già nella 6.9.4, una è un'altra frase giusta che il controllo non prevedeva); scene del corpo 36 su 36 in sette lingue; ricarica con la stanchezza che resta e recupera; 0 errori della pagina.
- **Punti aperti:** il battito sale circa la metà del vero sotto sforzo; a 300 W respira troppo e l'ossigeno scende al 92%; lattato smaltito troppo in fretta con recupero attivo; squat poco profondo, che stanca la schiena più delle cosce; nessun movimento di cammino o corsa.
- **Proposte, non richieste:** un bisogno di muoversi fra quelli del sé; un controllore per camminare.
- **Da sapere per le prove:** la scheda del corpo copre `#btnSend`: nelle prove si preme con `element.click()`, chi usa la pagina ha la casella dentro la scheda.

## Joi 6.9.6 (30/12/2026): le scelte sono una gara (RL-ARD)
- **Richiesta:** «Perfetto, ora implementa il modello RL-ARD allegato, poi ritorniamo sul movimento» (Miletić e altri 2021, eLife 10:e63055, CC BY). Base: la 6.9.5.
- **Pagina:** `Joi_6_9_6_gara_gpl-3.0.html`, 2.039.823.381 byte, SHA-256 `998b4fff5c079fe1385fb0892a6d0c7ccc4ec91d68af90b60519845e17b936c3`. Si ricostruisce con `python3 decisione696/strumenti/pagina696.py <pagina 6.9.5> <uscita>`. Non pubblicata su Hugging Face: lo fa l'utente.
- **Dove:** `decisione696/` (LEGGIMI con misure e limiti, PROTOCOLLO scritto prima di misurare), sezione 29 di `joi65/README_6_5.md`. Modulo C++ compilato in `decisione696/dati/`.
- **Che cosa c'è di nuovo:** decidono con la gara l'iniziativa in chat, la scelta fra risposte quasi pari, la pausa prima di parlare e i comportamenti del corpo; dopo ogni esito i valori si correggono (regola delta) e restano salvati. I pollici insegnano da quali raccolte piacciono le frasi. Crisi, salute, dosi, minorenni, promemoria e risposte fisse restano fuori.
- **Misure (verificate su casi non usati per tarare, persone tutte simulate):** proposte ignorate −9 %, −16 % con gusti marcati; frasi gradite 0,62 → 0,67; il sé pari a prima a corpo normale (1,26 contro 1,27), meglio se due azioni si scambiano gli effetti (1,38 contro 1,53).
- **Da sapere:** il merito è della regola delta; la gara da sola non migliora il sé (senza gara 1,17). Resta perché è il modello richiesto e dà i tempi.
- **Controlli sulla pagina definitiva:** 404 frasi: 0 delle 275 risposte protette cambiate rispetto alla 6.9.5, 16 delle altre 129; scene 160 verifiche su 163 (le tre rosse già nella 6.9.4 e 6.9.5), corpo 36 su 36, ricarica 2 su 2, scene nuove 16 su 16; 0 errori.
- **Ricostruzione della 6.9.5 dopo un riavvio:** stessa lunghezza ma impronta diversa (`ddce1af1…` invece di `edafe09e…`), perché OpenModelica scrive nel corpo compilato un identificatore a caso e la cartella di lavoro; il resto è identico. La 6.9.6 è costruita su questa copia. Se `/dev/shm` si svuota: 6.9.2 → `moduli693` → `risposte694` → `corpo695` → `decisione696`.
- **Da non rifare:** l'errore abituale diverso per ogni comportamento (peggio di uno solo comune); K = 2 o più per il sé.
- **Persone vere (28, dati HDDM, non quelle dell'articolo):** RL-ARD spiega meglio di DDM, RD e lARD (BPIC 9103 contro 9930, 10092, 9391); nel prevedere prove mai viste lo supera di poco lARD. I dati degli autori (osf.io) non si scaricano: il sito respinge i collegamenti automatici, da non ritentare.
- **Punti aperti:** Joi con RL-ARD non è mai stata provata da persone vere; i suoi parametri sono quelli degli studenti dell'esperimento 1, più veloci e precisi delle 28 persone provate; tempi di decisione previsti dal modello, non misurati su Joi.
- **Per ricostruire tutto dopo un riavvio** (circa 3 minuti, in `/dev/shm`): `/home/user/v696/daccapo.sh`; la cartella da dare a `pagina695.py` è `<corpo>/costruzione`, con dentro un collegamento a `corpo_variabili.json`.
- **Prossimo passo, già chiesto dall'utente:** tornare sul movimento (bisogno di muoversi fra quelli del sé, controllore per camminare).

## Joi 6.9.7 (31/12/2026): si muove da sola, vede, motore a 100 Hz
- **Richiesta:** «Ora implementeremo il predictive motor control (PMC) tramite la rete neurale, che affianchi MCM nel movimento […] Aggiungi agli occhi la vista umana […] collegali anche con la rete neurale […] Infine il motore attuale per il movimento di Joi deve raggiungere i 100 Hz.» («MCM» = il CMC, lo strato dei muscoli). Base: la 6.9.6.
- **Pagina:** `Joi_6_9_7_sguardo_gpl-3.0.html`, 2.045.201.603 byte, SHA-256 `c4613d3743facd180594f010af9ce07785e88a90082804bde2e681c59f37605b`. Si ricostruisce con `python3 movimento697/strumenti/pagina697.py <pagina 6.9.6> <uscita>`. Non pubblicata su Hugging Face: lo fa l'utente.
- **Dove:** `movimento697/` e `occhi697/` (LEGGIMI con misure e limiti; `movimento697/PROTOCOLLO.md` scritto prima di misurare), sezione 30 di `joi65/README_6_5.md`. In C/C++: `motore_c/joi_pmc.cpp` (piano), `joi_previsione.cpp` (rete), `joi_energia.cpp` (fatica della vita continua), `joi_pagina.c`; `occhi697/cpp/occhi.cpp`.
- **Che cosa c'è di nuovo:** il sé ha il bisogno di muoversi; il PMC immagina 192 movimenti, due reti (pose, camminate; 4 copie, 128-128) prevedono caduta, energia, fatica; il piano si rifà ogni 10 ms e va al CMC. Joi cammina fino alle cose che la incuriosiscono e quando glielo si chiede («vai alla finestra»), sceglie il passo, dice se è stanca. Sui computer lenti ogni immagine degli occhi va al Cervello. Due occhi simulati (pupilla, messa a fuoco, coni e bastoncelli, profondità, saccadi, palpebre, riconoscimento di 15 cose) guardano la stanza disegnata, mai una fotocamera; la mappa della corteccia entra nei 1024 neuroni del Brain.
- **Misure cieche:** la rete prevede le cadute (area 0,83 nelle pose, 0,92 nel cammino) e l'energia (R² 0,83 e 0,81), non la precisione (0,28 e 0,31). Scelte dalla rete: 0,7 % di cadute contro 10,7 % a caso, 262 J per unità di bisogno contro 413. Cammino: 97 percorsi su 100 e 117 su 120 di seguito senza cadere, circa 275 W (il doppio di una persona). 18 episodi ciechi: 18 in piedi. Occhi: riconosce 87 % a sguardo fermo e 78 % in movimento, distanza ±8 %; dai 1024 neuroni si legge che cosa guarda (64 % contro 47 %) e se è giorno (88 % contro 52 %).
- **Controlli sulla pagina definitiva:** 404 frasi della regressione pari alla 6.9.6 (150 giuste come prima; le 275 protette identiche parola per parola); 13 scene: 23 verifiche nuove su 23, le altre come nella 6.9.6 (gli stessi 3 guasti già noti, più uno che è un difetto della prova: «Hai mai visto il mare?» → «Posso solo fantasticare: non ho una vita fuori da qui»). Vita autonoma nella pagina: 11 movimenti scelti da sola in 7 minuti e mezzo (8 pose, 3 camminate), 0 cadute. **100 Hz:** motore che cammina 7,8 ms a ciclo (128/s) al netto dei programmi vicini; nella pagina 99-112/s nelle pose e, camminando, 99-100/s a processore libero, 76-86/s quando la macchina condivisa era occupata.
- **Da non rifare:** piedi più larghi, piede in volo che scansa quello a terra, anca d'appoggio con peso 8 (peggio di 4), giri da 0,25 rad a passo, passi oltre 24 cm. Il piano non deve aggiungere passi dopo l'ultimo. Le scene «d» ed «e» ricaricano la pagina e servono circa 8 GB liberi. Pagina intera (circa 6 GB) mai insieme ad altri lavori pesanti: il sistema la chiude per mancanza di memoria.
- **Semi già usati per le misure cieche:** 9000-9089, 9100-9129, 9250-9264, 9400-9459, 9500-9599, 9700-9819, 900-904; occhi 9100+, 9320-9335, 9600-9607, 9700-9707.
- **Dati di addestramento** (fuori da git, in `/home/user/v697/`): `pose1.txt`, `pose3.txt`, `esp6/m*.txt`. Si rifanno con `movimento697/strumenti/genera2.sh`.
- **Punti aperti:** precisione della posa prevista male (R² 0,28); mani a circa 10 cm dal punto voluto, quindi niente afferrare; collo senza articolazioni nel corpo fisico; dorme in piedi; non si rialza; contrasto degli occhi con massimo a 12,5 cicli/° invece di 3-5; velocità provata solo senza scheda video.
