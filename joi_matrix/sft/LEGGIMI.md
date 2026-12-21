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

**Quanta parte è umana**: Persona-Chat è l'unica fonte scritta interamente da persone; Prosocial ha risposte riviste da
persone; il resto è sintetico. Le quote esatte, per lingua, sono in `risultati/`.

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
- **Cancello di Prosocial**: le risposte di Prosocial (prese di distanza da frasi offensive) entrano solo se una
  regressione logistica sul vettore di contesto giudica la frase problematica.
- **La battuta precedente** di Joi entra nel contesto solo se era nella stessa lingua.
- Diagnostica: riga «le conversazioni (6.5.5…)».

Niente WebAssembly: il calcolo è un prodotto scalare di 192 numeri per risposta (la banca italiana è pronta in 0,14 s).

## Risultati
Vedi `risultati/` e la sezione 15 di `README_6_5.md`. Protocollo fissato prima: `PROTOCOLLO.md`.

## Riprodurre
    python3 strumenti/estrai.py; python3 strumenti/estrai_extra.py; python3 strumenti/scegli_extra_tradotte.py
    python3 strumenti/traduci_corpus.py it es fr de nl pt
    JOI_CONV=conversazioni.jsonl,conversazioni_extra_tradotte.jsonl python3 strumenti/traduci_corpus.py it es fr de nl pt
    python3 strumenti/ritraduci.py it es fr de nl pt
    python3 strumenti/addestra.py --epoche N --out modello.npz
    python3 strumenti/esporta.py modello.npz esportato/
    python3 strumenti/taratura.py esportato/ taratura.json
    python3 strumenti/esporta.py modello.npz esportato/ --soglie taratura.json
    python3 strumenti/valuta_test.py esportato/ risultati/test.json
    python3 prove/parita_rif.py esportato/ it,en,es,fr,de,nl,pt casi.json && node prove/parita.js esportato/ casi.json
    python3 ../strumenti/sft655.py <pagina 6.5.4> esportato/ <pagina 6.5.5>
    node prove/pagina_joi.js <pagina 6.5.5> uscita.json
