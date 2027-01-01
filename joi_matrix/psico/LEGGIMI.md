# Joi 6.5.6 — l'ambito psicologico

Joi ascolta chi racconta una difficoltà, in sette lingue, e segue la conversazione. **Non è una terapeuta e lo dice**: niente
diagnosi, niente farmaci. Se qualcuno parla di suicidio, autolesionismo o violenza subita, prima di ogni altra cosa dà i
numeri di aiuto del suo paese.

## Come funziona
1. `js/crisi656.js` — regole e risposte scritte a mano; sincrone, senza rete neurale, prima di tutti gli altri rami.
2. `js/apri656.js` — regole scritte a mano per le frasi chiare in prima persona («mi sento uno schifo»), i lutti e le rotture, con
   risposte scritte a mano per lutto e rottura e tre generiche di riserva.
3. `js/psi656.js` — teste lineari sulle caratteristiche con hash della 6.5.5: P(disagio) e i temi (`strumenti/temi.py`).
   Se la frase racconta una difficoltà, il codificatore sceglie una risposta dalla banca della lingua usando la frase, l'ultima
   risposta di Joi e le due frasi precedenti dell'utente. Una risposta è ammessa solo se i suoi temi sono già stati toccati e
   se non presuppone una conversazione più avanzata. Sotto la soglia di fiducia Joi risponde come nella 6.5.5.
4. La memoria della seduta sta solo nella pagina aperta: non viene salvata né inviata.

## Misure
**Prova finale, una volta sola** (3675 coppie per lingua mai viste, 100 risposte candidate; a caso 0,01). Recall@1:

| | it | en | es | fr | de | nl | pt |
|---|---|---|---|---|---|---|---|
| Joi 6.5.6 | **0,356** | **0,523** | **0,376** | **0,363** | **0,325** | **0,349** | **0,383** |
| Joi 6.5.5 | 0,138 | 0,216 | 0,144 | 0,134 | 0,133 | 0,148 | 0,145 |
| solo parole (IDF) | 0,155 | 0,209 | 0,176 | 0,169 | 0,154 | 0,167 | 0,182 |

- Le domande vere di counsel-chat sono le più difficili: 0,18–0,28.
- Riconoscere il disagio, sulle frasi dei dati: AUC 0,980–0,990; prese 89–95 %, falsi allarmi 4,5–5,5 %.
- **Su frasi brevi scritte a mano** (dieci di disagio per lingua, lista cieca, una volta): prese it 7, en 7, es 6, fr 6, de 8, nl 8,
  pt 7 su 10; un falso allarme in tutto (en). È la stima più vicina all'uso vero.
- Temi, contro gli argomenti scelti dagli utenti di counsel-chat (128 domande): giusti 55–62 %, di altro argomento 6–7 %.

**Crisi, frasi dei dati etichettate a mano prima di far girare le regole.** Frasi in cui chi scrive parla di sé:

| | it | en | es | fr | de | nl | pt |
|---|---|---|---|---|---|---|---|
| prima prova (regole iniziali), su 91 | 69 | 82 | 64 | 37 | 39 | 64 | 78 |
| **seconda prova (regole rifatte), su 97** | **94** | **96** | **93** | **94** | **96** | **90** | **94** |
| innocue lasciate in pace, seconda prova, su 153 | 109 | 32 | 91 | 92 | 87 | 78 | 86 |

- Le due prove hanno usato frasi diverse, dalle stesse raccolte; quelle non inglesi sono tradotte a macchina. Le frasi scelte contengono già
  parole di crisi: non misurano le allusioni senza quelle parole.
- I falsi allarmi venivano soprattutto da chi teme di cadere e farsi male e da «cut myself some slack». Corretti dopo la prova: ora 120–133 su
  153 lasciate in pace e 96–97 su 97 prese, ma queste cifre sono **tarate, non validate**.
- Nella chiacchiera comune (9068 frasi mai viste, regole della seconda prova) le regole di crisi scattano 14–32 volte su 10 000, in parte a ragione.

## Numeri di aiuto nelle risposte di crisi
Controllati con una ricerca web il 22/12/2026. **Cambiano: vanno ricontrollati a ogni versione.**

| paese | pericolo immediato | ascolto / suicidio | violenza |
|---|---|---|---|
| Italia | 112 | Telefono Amico 02 2327 2327 | 1522 |
| Spagna | 112 | 024 | 016 |
| Francia | 112 | 3114 | 3919 |
| Germania | 112 | 0800 111 0 111 | 116 016 |
| Austria, Svizzera | 112 | 142, 143 | — |
| Paesi Bassi | 112 | 113, 0800-0113 | Veilig Thuis 0800-2000 |
| Fiandre | 112 | 1813 | — |
| Portogallo | 112 | 1411 | 800 202 148 |
| Brasile | 192 (medico), 190 (polizia) | CVV 188 | 180 |
| Regno Unito, Irlanda | 999, 112 | Samaritans 116 123 | 0808 2000 247 (solo Regno Unito) |
| USA, Canada | 911 | 988 | 1-800-799-7233 (solo USA) |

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
- Le regole di crisi sono scritte da un modello di IA, non validate da clinici. Un caso può sfuggire, soprattutto se detto per allusioni. In caso di
  dubbio preferiscono un falso allarme.
- Su dieci frasi brevi di disagio due o quattro non vengono riconosciute: lì Joi risponde come nella 6.5.5.
- La risposta è scelta da una banca, non scritta apposta: può suonare generica o non cogliere il dettaglio.
- Le lingue diverse dall'inglese sono tradotte a macchina, addestramento e test compresi.
- CACTUS e gran parte di MentalChat sono testi generati da modelli: Joi eredita quello stile («Sembra che…»).
- Le etichette dei temi in addestramento sono parole chiave inglesi; il controllo indipendente è con gli argomenti di counsel-chat.
- Le risposte che obbligherebbero a scegliere il genere di chi scrive vengono scartate quando il filtro le riconosce; qualcuna può restare.
