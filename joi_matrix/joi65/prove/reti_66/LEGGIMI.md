# Calcoli per allargare di nuovo le reti (25/12/2026)

Solo misure: la pagina non è cambiata. Dati: frasi di Common Voice 21.0 it (CC0), nessuna persona vera.
AUC = riconoscere dallo stato quali parole c'erano nel messaggio di k turni fa (0,5 = a caso). Letture addestrate su 1200 turni, provate su 800 con frasi diverse.

## Brain (classe vera della 6.6, fuori dal browser)
Prima `python3 estrai.py <pagina 6.6>` scrive `brano.js` accanto agli script; poi `node brain_vero.js uscita_d4096 4096 nuova .9 .2 .25 0 1` (variabili: `SEP=1` = modello di sé fuori dalla ricorrenza, `Q=.75` = quota di neuroni con memoria); poi `python3 an.py uscita_d4096`. `pagina` al posto di `nuova` = il Brain com'è oggi; `vera` = la classe senza ritocchi di velocità (scarto massimo fra le due 0,008 in 60 turni).

| Brain | adesso | 1 turno fa | 2 | 3 | 4 |
|---|---|---|---|---|---|
| oggi, 512 | .908 | .528 | .512 | .498 | .497 |
| 512, solo ricorrenza ricalcolata | .723 | .524 | .504 | .502 | .508 |
| 2048, solo ricorrenza ricalcolata | .839 | .593 | .527 | .508 | .502 |
| 512, anche sé fuori dalla ricorrenza (ρ .85) | .795 | .687 | .580 | .530 | .518 |
| 2048, idem (ρ .9) | .884 | .806 | .683 | .601 | .564 |
| 4096, idem (ρ .9) | .893 | .837 | .731 | .632 | .551 |
| 4096, idem, un quarto dei neuroni solo per la frase di adesso | .927 | .796 | .690 | .614 | .564 |
| **conversazione indipendente:** oggi, 512 | .888 | .543 | .522 | .502 | .506 |
| **indipendente:** 2048 con compiti divisi | .933 | .812 | .695 | .597 | .550 |
| **indipendente:** 4096 con compiti divisi | .946 | .833 | .723 | .626 | .528 |

- La conversazione indipendente ha le stesse regole e un altro seme: 38 frasi di prova su 800 in comune con la prima. ρ, ampiezza e quota sono stati scelti sulla prima. Un solo individuo (genoma) per conversazione.
- **Perché oggi non ricorda:** l'omeostasi porta il guadagno ricorrente al minimo (0,1) e la correzione del modello di sé, rientrando a ogni passo, schiaccia lo stato (15 dimensioni usate su 2048).
- **Da ritarare se si procede:** con la nuova ricorrenza il modello di sé quasi non converge più (0,1–0,6% dei passi con i compiti divisi, oggi 71–90%) e l'errore omeostatico medio sale (circa 9 a 4096). Quei due segnali scelgono il registro delle frasi.
- **Tempi** (`nucleo.c` + `tempi.js`, WebAssembly SIMD, senza il filtro Phi, macchina occupata): 512 0,9 ms; 1024 1,2; 2048 2,5; 4096 7,8; 8192 16,0. Salvataggio in float16: 1,7 / 3,4 / 6,9 / 13,8 / 27,6 MB, contro 34 MB di oggi in JSON. Non ancora scritto nella pagina.
- `sim.py`, `sim2.py`: copia veloce delle sole equazioni, usata per scegliere la forma della ricorrenza (ciclo, catena di popolazioni, più scale di tempo).

## Rete a impulsi LCN
Prevedere il livello successivo su 4705 passaggi di sviluppo e 4622 di prova, gli stessi della 6.5.2 (`unione_lcn.py`; la prova era già stata usata il 18/12, quindi è un controllo, non una prova cieca nuova).

| | sviluppo | prova | giuste (prova) |
|---|---|---|---|
| rete di oggi (100 neuroni) | −1.3064 | −1.2933 | 49,8% |
| catena con 2 / 3 / 4 livelli di contesto | −1.283 / −1.226 / −1.212 | −1.273 / −1.214 / −1.192 | 50,1 / 54,4 / 55,5% |
| piccola rete di contesto, GRU 128 (70.251 pesi, 17 s di addestramento), due avvii | −1.149 / −1.153 | −1.130 / −1.135 | 57,1 / 57,0% |
| GRU 128 più la rete a impulsi di oggi | −1.155 / −1.158 | −1.136 / −1.140 | 56,7 / 56,4% |

- La stima del 18/12 («tetto della catena del secondo ordine circa −1,27») resta vera, ma il tetto vero con più contesto è molto più alto.
- Una volta che c'è il contesto, la rete a impulsi non aggiunge niente a questa previsione.
- Neuroni che servirebbero con un neurone per contesto: 262 per due livelli, 951 per tre (contesti visti almeno 20 volte).
- `tetto_lcn.py` conta anche il primo passaggio di ogni frase, che la rete a impulsi non prevede: i suoi numeri non si confrontano con quelli della tabella.

## Reti addestrate dentro la pagina: conti, non misure
- Pagina 2.143.959.758 byte su 2.147.483.647: liberi 3,5 MB. Pesi e dati in base64: 1.890.636.452 byte.
- Lettore «large» (24 strati × 1024, stesso vocabolario): circa 363 MB a 8 bit, 428 MB nella pagina contro i 158 di oggi; 3,6 volte i conti di oggi per ogni lettura; due giri di addestramento circa 20 ore (oggi 5,8).
- Il passaggio da 384 a 768 numeri per parola aveva dato .279 → .287 sulle stesse 240 domande, e il secondo giro imparava a memoria: mancano esempi, non pesi.
- Un codice da 6,8 bit per carattere al posto del base64 libererebbe circa 220 MB. Non provato.
