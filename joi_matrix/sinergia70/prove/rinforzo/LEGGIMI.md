# ML e RL per scegliere sinergie e parole: misure di fattibilità (28/12/2026)

Proposta dell'utente: usare ML o RL per la scelta di parole e sinergie del grafo. **Nessuna modifica alla pagina.**

**1. Sinergie con la ricompensa** (`rl.py`, 1.126 messaggi etichettati, convalida a 5 parti su 1.044 righe in lingua originale, senza traduzioni nuove).
Il grafo decide una volta per messaggio e Z è esatto: la perdita di oggi, `−log Σ p(coppie buone)`, è già `−log` della ricompensa attesa, con ricompensa 1 alle coppie buone. Il RL a un passo cambia solo il peso degli esempi.

| Addestramento | Apertura e chiusura giuste | Differenza [95%] |
|---|---|---|
| Contrasto (oggi) | 37,7% | |
| Ricompensa attesa, da zero | 35,7% | −2,0 [−4,5; +0,5] |
| Ricompensa attesa, partendo dal contrasto | 37,1% | −0,7 [−1,8; +0,5] |
| Ricompensa graduata (errori puniti) | 36,8% | −1,0 [−2,1; +0,2] |

**2. Un giudice addestrato sui voti** (`parole.py`, 640 voti alle frasi della banca, convalida per messaggio): AUC da 0,557 a 0,572, voto medio della prima da 0,34 a 0,38, contro 1,02 del grafo che scrive. La curva sale piano (0,54 → 0,57 da 18 a 72 messaggi). Un RL sulle parole imparerebbe da un giudice quasi a caso.

**3. Più etichette** (`curva.py`): 135, 270, 450, 675, 900 messaggi → 24,3, 29,1, 32,6, 35,8, 37,7% di coppie giuste. Nessun pianerottolo: circa 5 punti per ogni raddoppio.

Per il 21% dei messaggi etichettati le aperture ammesse sono solo generiche (cenni, rifiuti, «non ho capito»): lì mancano le frasi, non la scelta.

`rl.py` e `curva.py` si lanciano dalla stessa cartella e cercano in `/dev/shm/v700/` i messaggi `pool*.json`; `parole.py` usa i file di `../reranker/`.
