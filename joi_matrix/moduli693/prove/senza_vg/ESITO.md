# Joi «senza nulla»: i moduli della 6.9.3 senza vg (29/12/2026)

Richiesta: «Prova a testare Joi senza nulla». Interpretata così: niente vg né altri software per le varianti. Al loro posto una lista delle forme già scritte (`varianti.hpp`) e un cammino più largo in una funzione di poche righe (`sonno.hpp`). Pagina di prova, non consegnata.

| | 6.9.3 con vg | senza vg |
|---|---|---|
| Modulo WebAssembly | 558 kB | 277 kB |
| Frasi possibili | 754 | le stesse 754 |
| Uguale a una delle ultime tre (frasi con almeno 4 forme, 5 semi) | 75,7 % (a caso 51,4 %) | 0 % |
| Legami del sonno, 400 notti con ricordi casuali | – | identici |
| Uscite dei moduli a parità di ingressi (4.508 righe) | – | cambia solo quale forma viene scelta |
| Controlli nella pagina vera | 19 su 19 | 17 su 19 (vedi sotto) |

- **I due controlli mancati** sono lo stesso promemoria, arrivato prima dei 20 minuti. Non dipende da vg: l'ora è arrotondata al minuto per difetto, e «tra 20 minuti» detto al secondo 57 arriva dopo 19:03 in entrambi i moduli (chiamati direttamente).
- **Il 75,7 % è un errore di `cpp/varianti.hpp`**, non di vg: sceglie i pezzi meno usati, non le frasi meno usate. Corretto su una copia, anche con vg scende a 0 %.
- **Frasi fisse della 6.9.2** (5 frasi, 8 volte): usano già un mazzo mescolato, senza grafo. Si ripetono al cambio di mazzo (3 volte su 35 uguale alla precedente) e perché le varianti sono solo tre o quattro.
- **Chiacchierata libera** (10 frasi): circa 4 risposte fuori tema in tutte e tre le versioni. vg non c'entra.

Rifare: copiare `cpp/` in una cartella nuova, sovrascriverci i due `.hpp` di qui, compilare `api.cpp` con le opzioni di `strumenti/compila.sh` senza le librerie di `terzi/`, poi `strumenti/pagina693.py`. Scene: `prove/scene_senza.json`. Confronto: `confronta.py`.
