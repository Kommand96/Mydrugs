# Joi 6.9.8 — ogni terreno, e rialzarsi dopo una caduta

Richiesta: «adattare Joi per stare su ogni tipo di terreno e ripidità e darle anche la capacità di alzarsi dopo una caduta; la velocità non è un problema».
Gli occhi e le azioni per il nuovo ambiente restano fuori: si faranno con il gioco. Protocollo scritto prima di misurare: `PROTOCOLLO.md`. Codice scritto per Joi, GPL-3.0.

## Che cosa c'è di nuovo
| parte | dove | che cosa fa |
|---|---|---|
| **il suolo** | `../motore_c/joi_terreno.{h,c}` | una quota per ogni punto al posto del pavimento piatto: piano inclinato, o griglia di quote con un materiale per punto (roccia, erba, terra, sabbia, sabbia bagnata, fango, roccia bagnata, legno, neve: attrito e cedevolezza). Lo leggono la fisica, il controllo e la pagina |
| **la presa** | `../motore_c/joi_motore.c`, `mujoco_joi.patch` | sui terreni l'attrito è il cono vero (ellittico) e non scivola piano sotto una spinta costante |
| **i piedi** | `../motore_c/joi_pmc.cpp` | ogni piede si appoggia con l'inclinazione del suolo, cerca un posto senza spigoli entro 10 cm, e il busto si china in salita |
| **la strada** | `js/sentiero698.js` | sceglie da dove passare: gira attorno a ciò che è troppo ripido o scivoloso, o dice perché non si passa |
| **pensare i passi** | `../motore_c/joi_strada.{h,inc}` | sul terreno Joi si ferma, prova nella mente i prossimi sei passi in una copia esatta della propria fisica, e se cadrebbe cambia dove, quando e come mette i piedi. Poi fa il tratto trovato, si ferma e pensa il seguente |
| **rialzarsi** | `../motore_c/joi_alzata.{h,cpp}` | la strada a tappe: si gira, a pancia in giù, sui gomiti, a quattro zampe, mani vicino alle ginocchia, busto su, un piede avanti, affondo, in piedi |
| **pensare come rialzarsi** | `../motore_c/joi_pensa.{h,cpp}` | a terra prova nella mente una tappa alla volta, cambiando poche cose; tiene ciò che riesce, torna indietro quando non riesce. Quando è arrivata in piedi, ferma e in equilibrio per un secondo, esegue il piano |
| **gli aiutanti** | `../joi65/worker_motore.js`, `../movimento697/js/vivo697.js` | mentre è a terra altri Web Worker (fino a tre, secondo i processori) cercano con lei, con idee diverse. Vale il primo piano trovato. 90 s dopo che è in piedi si chiudono |
| **la scheda** | `js/terreni698.js`, `js/suolo698.js` | terreni di prova (prato, colline, dune, sassi, gradini, riva, pendii) al posto della stanza |

Pensare prima di muoversi viene da due idee pubblicate, riscritte da zero: il *predictive sampling* (Howell e altri 2022, arXiv 2212.00541) e *Go-Explore* (Ecoffet e altri 2021, Nature 590:580).

**Un limite di principio.** La mente di Joi usa la stessa fisica del suo corpo: ciò che ha pensato succede identico, numero per numero. Una persona non ha un modello così esatto di sé.
Per questo il pensiero qui vale come *prudenza*, non come misura di abilità.

## Come va
«Sviluppo» = semi usati per trovare i difetti. «Cieca» = una volta sola, su semi mai usati, dopo avere congelato i parametri.

@@MISURE@@

## Che cosa non sa fare
@@LIMITI@@

## Difetti trovati lungo la strada
- **Girata di 180° cadeva anche in piano.** All'avvio un piede si leggeva a +180° e l'altro a −180°; al primo passo un piede tentava un giro intero. Nella 6.9.7 non succedeva perché partiva sempre voltata allo stesso modo.
- **L'immagine restava ferma durante il rialzo.** Nei minuti di pensiero non si disegna, e la pagina scambiava quella pausa per la durata di un fotogramma.
- **Due modifiche per i terreni toccavano anche il piano.** Tolte: in piano il cammino della 6.9.8 è quello della 6.9.7 (`prove/piano698.c`; resta solo l'arrotondamento, come fra due compilazioni dello stesso programma).
- **Un braccio restava sotto il corpo** su un pendio di traverso: ora la ricerca cambia anche quanto solleva il petto per sfilarlo.
- **Le soglie per dire «sta crollando» a quattro zampe erano troppo strette** e scartavano posizioni quasi ferme.

Provati e scartati: passare la mano al controllo del cammino durante l'affondo (0 riusciti su 10), abbassare il bacino prima in salita, punte in fuori sui pendii, rialzarsi spingendo dalle mani.

## Per il gioco
Il terreno si dà una volta, poi Joi ci vive sopra:
```js
worker.postMessage({ cmd: 'terreno', tipo: 'griglia', g: { nx, ny, x0, y0, cella, quote: Float32Array, materiali: Uint8Array }, attriti: { 3: [0.6, 0.03] } });
const r = JoiSentiero.via(g, [x, y], [X, Y]);          // { via, costo } oppure { perche }
```
Quote in metri, celle da 5–10 cm vicino a lei; i materiali sono quelli di `joi_terreno.h`. In C: `jv_griglia`, `jv_avvia(x, y, giro)`, `jv_strada_punti` + `jv_strada(n, seme)`; quando `jv_passo` torna 6 si chiama `jv_strada_giro`.
Le cose del gioco (alberi, rocce grandi) vanno messe nella griglia come zone non percorribili: la fisica conosce solo il suolo.

## Rifare tutto
```sh
EMSDK=… bash motore_c/compila_wasm.sh <lavoro>                                   # MuJoCo con mujoco_joi.patch
EMSDK=… bash motore_c/compila_wasm_pagina.sh <lavoro>/mujoco_src                 # i due motori della pagina
python3 terreno698/strumenti/pagina698.py <pagina 6.9.6> <uscita.html>
node terreno698/prove/scheda698.js <pagina di prova> spinta 400 100 900          # caduta, pensiero, rialzo nella pagina
SORG=terreno698/prove/cammino698.c bash terreno698/strumenti/nat.sh <programma>  # le prove native (serve MuJoCo compilato in build_nativo)
python3 terreno698/strumenti/cieco.py A|A2|B|C2|D <cartella>                      # le righe di comando del protocollo
```
I valori tarati sono nel codice (`joi_pmc.cpp`, `joi_alzata_tarati.h`, `joi_alzata_pose.h`); con `-DJOI_PROVE` si possono cambiare da ambiente.
