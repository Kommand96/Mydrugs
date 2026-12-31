# Joi 6.9.7 — il movimento che nasce da lei (PMC), a 100 Hz

Richiesta: un controllo motorio predittivo (PMC) con la rete neurale accanto al CMC, la vista umana collegata alla rete (`../occhi697/LEGGIMI.md`) e il motore
del movimento a 100 Hz. Protocollo scritto prima di misurare: `PROTOCOLLO.md`. Codice scritto per Joi, GPL-3.0.

## Chi fa che cosa
| strato | dove | compito |
|---|---|---|
| **bisogno** | `../omeostasi/js/` (`MOTO697`) | il sé ha un bisogno in più, muoversi: cresce stando ferma, cala con i movimenti veri, regione per regione |
| **PMC, scelta** | `../motore_c/joi_previsione.cpp` | immagina 192 movimenti (6 per ciclo, mentre il corpo continua a muoversi), una rete neurale prevede per ognuno caduta, energia per regione, errore, durata e fatica; vince chi toglie più bisogno con meno rischio e spesa |
| **PMC, piano** | `../motore_c/joi_pmc.cpp` | traduce la scelta in obiettivi: dove va il baricentro, dove si appoggia ogni piede, le forze volute sotto i piedi, la posa. Si ripianifica ogni 10 ms guardando il corpo vero |
| **CMC** | `../motore_c/joi_motore.c`, come prima | risolve quali dei 416 muscoli attivare e quanto per ottenere quegli obiettivi |
| **corpo** | MuJoCo, come prima | 5 passi di fisica da 2 ms con riflessi spinali |

Dopo ogni movimento Joi confronta ciò che aveva previsto con ciò che è successo e corregge le previsioni successive (la correzione resta salvata nel browser).

**La rete.** Due reti piccole (pose e camminate), quattro copie ciascuna, 128-128 neuroni, 13 uscite. Hanno imparato da 3381 movimenti fatti dal corpo
simulato, cadute comprese. Il disaccordo fra le copie misura quanto sono incerte, e l'incertezza pesa come rischio.

**Il cammino.** Prima non esisteva. Passi di 0,2 s con due piedi e 0,63 s con uno, lunghi fino a circa 25 cm: lento e prudente, come chi cammina in casa.
Quaranta numeri del passo sono stati **tarati** con una strategia evolutiva su percorsi di sviluppo e poi congelati (`dati/cammino_tarato.json`).

## Misure
@@MISURE@@

## Limiti
* Cadere è ancora possibile, soprattutto nelle pose estreme: il PMC le evita, non le esclude. Non si rialza da sola: riparte in piedi.
* La rete prevede male quanto sarà precisa una posa e quanto costa una singola camminata.
* Le mani arrivano a circa 10 cm da un punto voluto: raggiungere e afferrare non è collegato, e le cose della stanza non hanno peso né ostacoli veri.
* Il piede è più stretto di quello umano e non ha dita che spingono; il passo è più lento del normale.
* Collo e testa non hanno articolazioni nel corpo fisico: girano nel disegno e per gli occhi.
* Dorme in piedi, a occhi chiusi.
* Scelti a mano: quanto dura la sazietà di movimento, quanto pesano rischio ed energia nella scelta.
* Il bisogno di muoversi è tarato su un solo corpo simulato, in un solo giorno di vita simulata.

## Rifare
```
motore_c/compila_wasm.sh …; motore_c/compila_wasm_pagina.sh <mujoco> veloce|semplice                 # serve emsdk
bash movimento697/strumenti/pmc_nat.sh <programma>; bash movimento697/strumenti/genera2.sh <da> <a> <processi> <rete> <cartella>
python3 movimento697/strumenti/impara_modello.py <esperienze…> --uscita movimento697/dati/previsione697.bin
python3 movimento697/strumenti/verifica_modello.py movimento697/dati/previsione697.bin <esperienze con semi ≥ 9000>
python3 movimento697/strumenti/pagina697.py <pagina 6.9.6> <uscita>
```
