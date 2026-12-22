# Joi 6.5.6 — l'ambito psicologico

Joi ascolta chi racconta una difficoltà, in sette lingue, e segue la conversazione. **Non è una terapeuta e lo dice**: niente
diagnosi, niente farmaci. Se qualcuno parla di suicidio, autolesionismo o violenza subita, prima di ogni altra cosa dà i
numeri di aiuto del suo paese.

## Come funziona
1. `js/crisi656.js` — regole e risposte scritte a mano; sincrone, senza rete neurale, prima di tutti gli altri rami.
2. `js/psi656.js` — teste lineari sulle caratteristiche con hash della 6.5.5: P(disagio) e i temi (`strumenti/temi.py`).
   Se la frase racconta una difficoltà, il codificatore sceglie una risposta dalla banca della lingua usando la frase, l'ultima
   risposta di Joi e le due frasi precedenti dell'utente. Una risposta è ammessa solo se i suoi temi sono già stati toccati e
   se non presuppone una conversazione più avanzata. Sotto la soglia di fiducia Joi risponde come nella 6.5.5.
3. La memoria della seduta sta solo nella pagina aperta: non viene salvata né inviata.

## Dati e licenze
| fonte | licenza | uso |
|---|---|---|
| CACTUS (LangAGI-Lab/cactus) | GPL | dialoghi sintetici a più turni (solo `dialogue`) |
| MentalChat16K (ShenLab) | MIT | domande e risposte |
| counsel-chat (N. Bertagnolli) | MIT dichiarata da chi l'ha raccolto; il permesso del sito d'origine non è verificabile | domande vere, risposte di terapeuti; nomi, link e qualifiche tolti |
| OPUS-MT (Università di Helsinki) | CC BY 4.0 | traduzioni in locale |

**Psy-Insight è escluso**: la parte inglese è copiata da libri sotto copyright (Books3); quella cinese non era richiesta.

## Rifare tutto
`estrai.py` → `../sft/strumenti/traduci_corpus.py` e `ripara.py` per lingua → `ritraduci_psi.py` (tu al posto di voi/lei/usted/
vous/Sie/u, ritraduzione di controllo) → `addestra_psi.py` → `esporta_psi.py` → `valuta_test_psi.py` (una volta) → `psi656.py`.

## Limiti
- Le regole di crisi sono mie, non validate da clinici. Un caso può sfuggire.
- Le lingue diverse dall'inglese sono tradotte a macchina, addestramento e test compresi.
- CACTUS e gran parte di MentalChat sono testi generati da modelli: Joi eredita quello stile («Sembra che…»).
- Le etichette dei temi in addestramento sono parole chiave inglesi; il controllo indipendente è con gli argomenti di counsel-chat.
- Le risposte che obbligherebbero a scegliere il genere di chi scrive vengono scartate quando il filtro le riconosce; qualcuna può restare.
