# Stato del progetto Joi (MATRIX) — per riprendere nella prossima chat

Aggiornato il 16/12/2026, commit `6fb70f6` sul branch `claude/wizardly-volta-3v2388`.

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

## Ultime misure
- Prova di fumo: 19 turni, sonno e ricarica, nessun errore.
- Regressione misura64: identica, normale e cieca (unica differenza la frase casuale in «tu cosa ti piace fare?»).
- Ciclo con utente simulato, 3 ripetizioni (`prove/ciclo_js`): stile acceso − spento = brevi +7,1 punti, lunghe −3,0, accoglienza +0,02. Abilità del sé sull'esito circa +0,19; con utente casuale +0,02. Sul coinvolgimento l'abilità è negativa (−0,34 … −0,51).

## Punti aperti (proposti, non ancora richiesti)
- L'effetto sullo stile è piccolo; servirebbe un utente simulato la cui emozione dipende dalla risposta, o persone vere.
- Il coinvolgimento è previsto male (peggio della media storica).
- Ablazione del sé predittore.
- Usare l'errore previsto dal sé stesso.
