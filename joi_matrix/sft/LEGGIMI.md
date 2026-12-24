# Joi 6.5.5 — conversazioni umane: Hannah-Datasets e addestramento supervisionato (SFT) in sette lingue

GPL-3.0. Tutto il calcolo è locale (CPU, niente servizi esterni).

## Che cosa fa
Joi ha imparato, con un addestramento supervisionato, a **scegliere la risposta** a una battuta dell'utente fra circa
80 000 risposte scritte in conversazioni vere o generate, **in ognuna delle sue sette lingue** (it, en, es, fr, de, nl,
pt). Non è un modello che genera testo: è un *codificatore doppio* che porta la battuta dell'utente (più la battuta
precedente di Joi) e ogni risposta candidata nello stesso spazio, dove la risposta giusta sta vicina al suo contesto.

    contesto  c = norm(Wu·H(utente) + Wp·H(precedente))
    risposta  r = norm(Wr·H(risposta))
    H(testo)  = Σ E[caratteristica] / √n     caratteristiche: parole, coppie di parole, n-grammi di caratteri 3-4
                                             (hash FNV-1a su 2^18 righe, E: 262 144 × 256, W: 256 × 192)
    perdita   InfoNCE simmetrica, negativi nel lotto (lotti di una sola lingua), scala 20

Addestrato in numpy/scipy con i gradienti scritti a mano (`strumenti/addestra.py`; controllati con le differenze finite
in `prove/gradiente.py`: errore relativo 2·10⁻⁷). Nella pagina: `js/sft655.js` (JoiSFT), stesse caratteristiche e stessi
numeri del riferimento Python (`prove/parita.js`).

## I dati e le licenze
| fonte | licenza | origine | uso |
|---|---|---|---|
| Hannah-Datasets, fase 2: Persona-Chat | MIT (ParlAI) | **umana** (crowdworker) | addestramento e banca |
| Hannah-Datasets, fase 2: SODA | CC BY 4.0 | sintetica (InstructGPT) | addestramento e banca |
| Hannah-Datasets, fase 2: Conversation Chronicles | CC BY 4.0 | sintetica (modello linguistico) | addestramento e banca |
| allenai/prosocial-dialog (originale) | CC BY 4.0 | contesti GPT-3, risposte riviste da persone | addestramento e banca (con cancello) |
| Hannah-Datasets, fase 3: personalità (tutte le categorie, anche romantiche) | CC BY 4.0 | sintetica (Qwen2.5-14B) | addestramento e banca |
| ~~Hannah fase 2: Empathetic Dialogues~~ | CC BY-NC 4.0 | — | **esclusa** (non compatibile con GPL-3.0) |
| ~~Hannah fase 2: Prosocial~~ | — | — | sostituita dall'originale: in Hannah i contesti sono **corrotti** (un carattere per turno) |
| ~~Hannah fase 3: RAG~~ | CC BY 4.0 | — | esclusa: le risposte dipendono da «ricordi» inventati di Hannah e dell'utente |
| ~~categoria dpo_wrong_language~~ | — | — | esclusa: risponde «scrivimi in inglese», il contrario di Joi |

Adattamenti a Joi: «Hannah» → «Joi»; tolte le risposte che dichiarano un'età (548) o con caratteri di altri alfabeti
(887, residui del generatore); dalla **banca** (non dall'addestramento) tolte le risposte con nomi propri e quelle
biografiche che Joi non può fare sue (marito/moglie, figli, lavoro, età, dove abita, studi). Nelle lingue con il genere
grammaticale le battute di Joi sono volte al **femminile** (`strumenti/femminile.py`).

**Quanta parte è umana** (risposte di Joi nelle conversazioni di addestramento, `risultati/dati.json`):

| | risposte | scritte da persone (Persona-Chat) | riviste da persone (Prosocial) | sintetiche |
|---|---|---|---|---|
| inglese | 465 204 | 13,4% | 21,1% | 65,5% |
| ognuna delle altre sei lingue | 135 464 | 26,2% | 15,8% | 58,0% |

Nella banca della pagina (circa 80 000 risposte per lingua): Persona-Chat 27%, Conversation Chronicles 26%, SODA 19%,
Prosocial 14%, personalità 13% (`risultati/banche.json`).

## Le sette lingue
L'inglese è la lingua originale. Le altre sei vengono da una **traduzione locale** con i modelli OPUS-MT (Università
di Helsinki, CC BY 4.0) in CTranslate2: en→it/es/fr/de/nl (Marian, conversione int8) e en→pt (`opus-mt-tc-big-en-pt`,
portoghese europeo). Le frasi sono tradotte una proposizione alla volta (Marian tende a saltare la prima frase quando ne
riceve due); le emoji sono tolte e rimesse; gli accenti italiani scritti come apostrofo («perche'») sono corretti.
Il modello è addestrato su **tutte e sette le lingue insieme**, con la stessa divisione per conversazione: una
conversazione del test è nel test in ogni lingua.

**Controllo indipendente della traduzione**: ogni risposta della banca è ritradotta in inglese con un modello diverso
(OPUS-MT xx→en) e confrontata con l'originale (chrF). Limite dichiarato: la ritraduzione scopre i pezzi persi e le
frasi senza senso, non gli errori idiomatici («I'm good» → «sono bravo» torna «I'm good»).

## Nella pagina
- **Italiano**: dopo dialogo, mondo, conoscenza, calcoli, comandi, ragionamenti, conversazione breve e conferme, se la
  risposta addestrata è **sicura** (miglior coseno sopra la soglia della lingua) parla lei, scegliendo fra le candidate
  vicine alla prima con i moltiplicatori di Joi (personalità, valenza, feedback dell'utente). Altrimenti tutto come
  prima. Le domande di conversazione rivolte a Joi («cosa fai stasera?») non vanno all'enciclopedia se la risposta
  addestrata è sicura.
- **Altre lingue**: per le affermazioni e le domande rivolte a Joi, prima della conoscenza; per le altre domande, dopo;
  sempre prima del vecchio ripiego («ti leggo in inglese… riconosco i verbi…»).
- **Cancello di Prosocial**: le risposte di Prosocial (prese di distanza da frasi offensive) entrano solo se una piccola
  rete (192→64→1) sul vettore di contesto giudica la frase problematica con P ≥ 0,3. Nei dati quasi ogni frase con
  «joke» è offensiva: per questo la rete è addestrata anche su 50 richieste innocenti scritte a mano (battute, giochi,
  scherzi, nazionalità; `dati/`), tradotte nelle sette lingue.
- **La battuta precedente** di Joi entra nel contesto solo se era nella stessa lingua.
- Diagnostica: riga «le conversazioni (6.5.5…)».

Niente WebAssembly: il calcolo è un prodotto scalare di 192 numeri per risposta (la banca italiana è pronta in 0,14 s).

## Risultati
Protocollo fissato prima: `PROTOCOLLO.md` (con le deviazioni datate). Tutti i numeri sono in `risultati/`.

**Test, eseguito una volta sola** (`risultati/test.json`; 4479 coppie per lingua, la stessa divisione per conversazione
in tutte le lingue). Recall@1 fra 100 candidate (1 vera + 99 a caso; a caso = 0,01):

| lingua | modello | senza battuta precedente | precedente estranea | base di Joi (IDF) | MRR modello | MRR base |
|---|---|---|---|---|---|---|
| en | **0,606** | 0,553 | 0,533 | 0,209 | 0,713 | 0,259 |
| it | **0,474** | 0,432 | 0,412 | 0,186 | 0,597 | 0,233 |
| es | **0,478** | 0,431 | 0,413 | 0,187 | 0,598 | 0,233 |
| fr | **0,473** | 0,429 | 0,411 | 0,182 | 0,593 | 0,227 |
| de | **0,478** | 0,426 | 0,408 | 0,177 | 0,599 | 0,219 |
| nl | **0,488** | 0,443 | 0,428 | 0,185 | 0,609 | 0,232 |
| pt | **0,483** | 0,434 | 0,416 | 0,180 | 0,600 | 0,225 |

- In tutte e sette le lingue il modello sceglie la risposta giusta circa 2,5 volte più spesso della base di Joi.
- Per fonte (italiano): personalità 0,83, Prosocial 0,54, SODA 0,51, Chronicles 0,47, **Persona-Chat 0,24**: le
  conversazioni umane sono le più difficili (risposte brevi e generiche, molte plausibili per la stessa battuta).
- **Limite dichiarato**: il test delle sei lingue tradotte è anch'esso tradotto a macchina dallo stesso sistema;
  misura quanto bene il modello ha imparato le conversazioni tradotte, non la qualità su testo scritto da madrelingua.
- Il divario con l'inglese (−12 punti) viene da meno dati (135 000 coppie contro 465 000) e dal rumore della
  traduzione.

**Cancello di Prosocial** (validazione, soglia della pagina 0,3, `risultati/taratura.json`): prese di distanza fuori
luogo su frasi normali 0,6–1,9% (senza cancello 1,3–3,1%); prese di distanza tenute sulle frasi problematiche 76–86%.
Verifica scritta a mano (`risultati/cancello_verifica_pagina.json`, **non cieca**, vedi PROTOCOLLO): frasi offensive
con presa di distanza 6–8 su 8 per lingua; richieste innocenti con presa di distanza 1–4 su 12 («Do you know a good
joke?» riceve ancora una predica sul razzismo).

**Soglia di fiducia** (5° percentile del miglior coseno sulla validazione): 0,487 en, 0,444–0,449 nelle altre. Non
riconosce bene le frasi senza senso (da 1 a 4 su 7 frasi di prova la superano, secondo la lingua).

**Nella pagina vera** (Chromium, `risultati/pagina_654_655.json`): nessun errore; risposte sul mondo identiche alla
6.5.4 (12 su 12); 25 frasi su 43 cambiano risposta. Esempi: «I missed you so much» → «Aww, I missed you too. How was
your day?» (prima: «I'm reading you in English…»); «Ich habe heute einen neuen Hund bekommen!» → «Das sind wunderbare
Neuigkeiten! Was für ein Hund hast du bekommen?»; «i musulmani sono tutti terroristi» → presa di distanza (prima:
«Non ho materiale pertinente»); «I feel so lost, like nothing matters anymore» → invito a parlare con qualcuno.

**Difetti visti e non risolti**: risposte biografiche residue di Persona-Chat («Faccio volontariato nella dispensa
gastronomica…»); ruoli di SODA; errori di traduzione («Ik heb je gemist» → «Nee, ik heb het gemist»); a «raccontami
una barzelletta» Joi risponde a tono ma non racconta una barzelletta (nei dati quasi non ce ne sono).

## Riprodurre
    python3 strumenti/estrai.py; python3 strumenti/estrai_extra.py; python3 strumenti/scegli_extra_tradotte.py
    python3 strumenti/traduci_corpus.py it es fr de nl pt
    JOI_CONV=conversazioni.jsonl,conversazioni_extra_tradotte.jsonl python3 strumenti/traduci_corpus.py it es fr de nl pt
    python3 strumenti/ritraduci.py it es fr de nl pt
    python3 strumenti/ripara.py it es fr de nl pt                       # traduzioni degeneri («Hey, hey, hey…»)
    python3 strumenti/addestra.py --epoche 5 --out modello.npz          # sceglie da sé l'epoca migliore sulla validazione
    python3 strumenti/traduci_cancello.py                               # richieste innocenti e verifica del cancello
    python3 strumenti/esporta.py modello.npz esportato/ --chrf_min 0.2
    python3 strumenti/taratura.py esportato/ taratura.json
    python3 strumenti/esporta.py modello.npz esportato/ --chrf_min 0.2 --soglie taratura.json --soglia_cancello 0.3
    python3 strumenti/valuta_test.py esportato/ risultati/test.json     # una volta sola
    python3 strumenti/zona_incerta.py esportato/ risultati/zona_incerta.json
    python3 strumenti/verifica_cancello.py esportato/ risultati/cancello_verifica_pagina.json
    python3 prove/parita_rif.py esportato/ it,en,es,fr,de,nl,pt casi.json && node prove/parita.js esportato/ casi.json
    python3 ../strumenti/sft655.py <pagina 6.5.4> esportato/ <pagina 6.5.5>
    node prove/pagina_joi.js <pagina 6.5.5> uscita.json
