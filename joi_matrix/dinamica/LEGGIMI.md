# Dinamica fra moduli (27/12/2026): l'ipotesi della sincronizzazione, messa alla prova

Esperimento **separato dalla pagina**. Nasce da un'ipotesi di chi usa Joi: agganci temporali, metastabilità e riduzione di dimensionalità come elementi necessari per l'emergenza di una coscienza. Qui si misura quando queste dinamiche nascono fra moduli semi-markoviani e se servono a Joi. Previsioni scritte e registrate prima (`PROTOCOLLO.md`).

**In breve.** Le tre dinamiche esistono, ma solo se i moduli **si influenzano**: i soli tempi di soggiorno non bastano. Con i tempi veri di Joi non nasce un ritmo comune vivace: quando i moduli si agganciano girano già a un terzo della velocità, e con poca influenza in più si fermano. E l'influenza non migliora l'unico compito provato: un filtro semi-markoviano ordinario fa meglio. **Non va nella pagina.** Niente di tutto questo dice se un sistema prova qualcosa.

## Esiti: 12 previsioni giuste, 2 sbagliate

| | Previsione | Esito | Misura |
|---|---|---|---|
| P1a | Senza influenza nessun aggancio | giusta | r 0,11 e aggancio ≤ 0,06, in 6 distribuzioni su 6 |
| P1b | I tempi quasi fissi si agganciano con 1,5 volte meno influenza | **sbagliata** | soglia 2 e 2; nella griglia fine 1,8 contro 2,1 |
| P1c | Il ritmo collettivo non è la media dei ritmi individuali | giusta | 0,84 del ritmo medio (K = 3) |
| P1d | Con influenza forte i quasi fissi battono, gli altri si bloccano | giusta | corsa 0,74 contro 0,00 e 0,00 (K = 4) |
| P2a | Lo stato collettivo dura di più se le unità aumentano | giusta | esponenziali: 5,9 tempi con 16 unità, 510 ± 196 con 128; senza influenza sempre 0,47 |
| P2b | La matrice di transizione non basta a prevedere la durata | giusta | stessa matrice e media, 64 unità: 0,3 (quasi fissi), 47 (esponenziali), oltre 20.000 (due gobbe, code pesanti) |
| P3a | Le direzioni effettive crollano con l'influenza | giusta | da 210 a 2,8 su 256 (quasi fissi, K = 3) |
| P3b | Senza influenza il calo è solo apparente | giusta | 58, 138, 210 guardando per 150, 600, 2400 tempi; con influenza 2,8 sempre |
| P4a | I soli tempi di soggiorno non creano nulla | giusta | correlazione fra moduli 0,00–0,01, come spostando i segnali nel tempo |
| P4b | Un ingresso in comune imita la sincronizzazione | giusta | correlazione da 0,38 a 0,98 fra moduli che non si parlano |
| P5 | Con i tempi veri di Joi serve più influenza | giusta | soglia 3 contro 2; nella griglia fine 2,4 contro 1,1 |
| P6a | Riconoscere il tipo di conversazione: meglio dell'ultima lettura da sola | giusta | +0,83 punti [+0,63; +1,04] |
| P6b | L'influenza fra moduli migliora il riconoscimento | **sbagliata** | +0,02 punti [−0,04; +0,09]: nessun effetto |
| P6c | Non batte un filtro semi-markoviano ordinario | giusta | −0,38 punti [−0,51; −0,25]: è peggio |

P1a, P4a, P4b e una parte di P3b si vedevano già nella prova degli strumenti (dichiarato nel protocollo). Le griglie fini sono esplorative, fatte dopo.

## Che cosa dice dell'ipotesi

1. **Aggancio: vero a metà.** Con ritmi uguali i tempi concentrati aiutano molto (soglia 1,1). Con ritmi diversi **ostacolano**: le medie di Joi rese quasi fisse si agganciano solo a K = 6, con le durate irregolari vere già a 2,4. Un po' di irregolarità aiuta moduli diversi a trovarsi: la soglia più bassa fra i casi che poi battono è dei tempi «stretti» (CV 0,3).
2. **Metastabilità: vera.** La durata collettiva non si legge dalla matrice di transizione. Non servono però code pesanti: bastano tempi esponenziali e influenza. Le code pesanti non danno stati metastabili ma stati **fermi**.
3. **Meno dimensioni: vero solo con l'influenza.** Senza, è un effetto del guardare per poco tempo. Resta un avvertimento: il minimo di dimensioni è anche il sistema più bloccato o più monotono, non il più ricco.

**Ciò che manca all'ipotesi è l'influenza reciproca.** I tempi di soggiorno decidono *quale* dinamica collettiva nasce, non *se* nasce.

## Che cosa dice di Joi

- Oggi i segnali vivi dei suoi moduli non si influenzano da un messaggio al successivo: 0 confronti su 18 sotto la soglia corretta (300 messaggi; un legame debole non si vedrebbe). Si somigliano al più perché leggono lo stesso messaggio, che è il caso P4b.
- Con le sue durate (sorpresa 1,5 messaggi, emozione 1,7, dialogo 2,7, tensione 4,0) quando i moduli si agganciano (K = 2,4) l'insieme gira a 0,31 della velocità dei singoli, a K = 3 è 0,16, a K = 4 è fermo. Non c'è un valore provato in cui battano insieme a una velocità vicina alla propria (questa lettura è fatta dopo, non era una previsione).
- **Difetto trovato per strada, non corretto:** la salienza (attenzione) vale 1,0 a ogni messaggio, sia nella 6.8 sia nella 6.6. La formula `tanh(norma del contesto + …)` era fatta per un Brain piccolo. Di conseguenza l'energia scende a 0 dopo 8–10 messaggi e non risale, il registro preferito resta sempre «conversazionale» e la curiosità non pesa più. Le versioni prima della 6.6 non sono state controllate.

## Limiti

- P6 è un compito facile: l'ultima lettura da sola è già al 98,3%, quindi c'è poco spazio per chiunque. Le conversazioni sono dialoghi interi messi in fila, non persone che cambiano discorso; l'ascolto (CACTUS) è sintetico; l'italiano è tradotto in automatico.
- Moduli tutti uguali per numero di unità (64), influenza uguale fra tutti, tre stati ciclici: il modello è semplice. Altre reti di influenza possono dare altro.
- Corpo e memoria di Joi non sono entrati: in 9 minuti il corpo va in una direzione sola, la familiarità della memoria è quasi sempre 0.
- Con K = 3 le code pesanti danno dimensione 8, 18, 30 al crescere del tempo: non è un crollo stabile. Nessuna previsione era stata fatta.

## Correzioni dopo l'apertura

Nella misura della durata (P2) gli stati che non cambiano **mai** risultavano durare 0,2, perché si vedeva solo il tremolio attorno allo stato fermo. `prove/conta690.py` ora li conta come «oltre la finestra». Nessun esito cambia: P2b era confermata anche con il conto di prima.

## File

- `js/motore690.c` → `js/motore690.b64` (WebAssembly, 2,8 KB; `strumenti/compila690.sh`), `js/dinamica690.js`: motore e interfaccia. Parità con Python: `prove/parita690.js` e `.py`, 12 su 12.
- `prove/misura_pagina.js`, `strumenti/misura_analisi.py`: che cosa fanno oggi i moduli nella pagina → `dati/misura_oggi.json`.
- `prove/esperimento690.js`, `prove/conta690.py`: P1–P5 → `dati/esiti_dinamica.json`, `dati/soglie_fini.json`. Circa 2 minuti e mezzo con quattro processi.
- `strumenti/conversazioni.py`, `strumenti/letture690.js` e `.py`, `prove/utile690.js`, `prove/conta_utile690.py`: P6 → `dati/scelte_p6.json`, `dati/esiti_p6.json`. La prova `cieca` è stata aperta una volta e non è più cieca.
- `dati/congelato.sha256`: impronte dei file al momento delle previsioni.

Fonti delle conversazioni: Persona-Chat (MIT), CACTUS (GPL), ConvMix (CC BY 4.0). Codice GPL-3.0.
