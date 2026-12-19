# Stato del progetto Joi (MATRIX) — per riprendere nella prossima chat

Aggiornato il 19/12/2026 (Joi 6.5.3) sul branch `claude/wizardly-volta-3v2388`; la 6.5 era al commit `6fb70f6`.

## Regole di lavoro
- Rispondere in italiano.
- Solo fonti compatibili con GPL-3.0. La dimensione dei file non conta.
- Misure oneste, con validazione cieca o indipendente; distinguere «tarato» da «validato».
- Niente dati personali verso servizi esterni; lavoro solo in locale (niente HF Jobs né calcolo esterno).
- Commit e push dopo ogni modifica, sul branch indicato sopra; nessuna PR se non richiesta.
- Pubblicare su Hugging Face (Markiriaky/JoiAI) solo con consenso esplicito: l'utente ora pubblica da sé.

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
- **Pagina:** `Joi_6_5_3_omeostasi_...html`, dalla 6.5.2 con `python3 strumenti/omeostasi653.py <pagina 6.5.2> <cartella del corpo> <uscita>`. Non è nel repository.
- **Dove sta il lavoro:** cartella `omeostasi/` (modelica, wasm, js, prove, strumenti, rattoppi) con `omeostasi/LEGGIMI.md`, e la sezione 13 di `joi65/README_6_5.md`.
- **Il corpo:** Physiomodel 1.0.0 intero in WebAssembly, in un Web Worker, a tempo reale (1 s di pagina = 1 s di fisiologia). Validato a sette cifre contro la simulazione di riferimento di OpenModelica dopo un'ora. Costa lo 0,22 % di un core; l'anello intero il 2,5 %.
- **Il sé:** dieci variabili interocettive, previsione NLMS con la stessa vista compressa a 8 dimensioni del sé predittore (parità 0 su 8×512), allostasi sul cambiamento previsto, e dieci guadagni veri di Physiomodel che può muovere.
- **CTCS-HRRL:** Net_f, Net_J, residuo HJB, dieci comportamenti che tirano le leve vere del modello, a rampa.
- **Misura negativa, importante:** con protocollo congelato, sei ore di addestramento e sei di prova, la pulsione media è 1,136 per «sempre riposo», 1,343 per il caso, 2,184 per CTCS-HRRL addestrato. L'agente fa peggio del caso perché il problema è degenere: il corpo a riposo è già al suo equilibrio e i set point si prendono lì. Rimedio messo in piedi: la classe `Ambiente` (giro del giorno sulla temperatura, dieta di fondo al 20 %); il confronto nel mondo in movimento era in corso a fine sessione.
- **Costruire il corpo:** `omeostasi/strumenti/prepara_librerie.sh` poi `costruisci_corpo.sh` (serve `EMSDK`). La cartella di lavoro usata in questa sessione era `/home/user/physio/corpo5`, fuori dal repository.
- **Punti aperti:** il confronto nel mondo in movimento; il corpo fisiologico non parla ancora col corpo MuJoCo (camminare e correre non muovono i 416 muscoli); quindici segnali di setup di Physiomodel non hanno lettori; `strumenti/omeostasi653.py` non è mai stato eseguito sulla pagina vera (solo su una finta con i nove ancoraggi).

## Ultime misure
- Prova di fumo: 19 turni, sonno e ricarica, nessun errore.
- Regressione misura64: identica, normale e cieca (unica differenza la frase casuale in «tu cosa ti piace fare?»).
- Ciclo con utente simulato, 3 ripetizioni (`prove/ciclo_js`): stile acceso − spento = brevi +7,1 punti, lunghe −3,0, accoglienza +0,02. Abilità del sé sull'esito circa +0,19; con utente casuale +0,02. Sul coinvolgimento l'abilità è negativa (−0,34 … −0,51).

## Punti aperti (proposti, non ancora richiesti)
- L'effetto sullo stile è piccolo; servirebbe un utente simulato la cui emozione dipende dalla risposta, o persone vere.
- Il coinvolgimento è previsto male (peggio della media storica).
- Ablazione del sé predittore.
- Usare l'errore previsto dal sé stesso.
