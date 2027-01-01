# Joi 6.9.7 — il movimento che nasce da lei (PMC), a 100 Hz

Richiesta: un controllo motorio predittivo (PMC) con la rete neurale accanto al CMC, la vista umana collegata alla rete (`../occhi697/LEGGIMI.md`) e il motore
del movimento a 100 Hz. Protocollo scritto prima di misurare: `PROTOCOLLO.md`. Codice scritto per Joi, GPL-3.0.

## Chi fa che cosa
| strato | dove | compito |
|---|---|---|
| **bisogno** | `../omeostasi/js/` (`MOTO697`) | il sé ha un bisogno in più, muoversi: cresce stando ferma, cala con i movimenti veri, regione per regione |
| **PMC, scelta** | `../motore_c/joi_previsione.cpp` | immagina 192 movimenti (4 per ciclo, mentre il corpo continua a muoversi), una rete neurale prevede per ognuno caduta, energia per regione, errore, durata e fatica; vince chi toglie più bisogno con meno rischio e spesa. Guarda due mosse avanti: di ogni posa prevede anche il ritorno in piedi |
| **PMC, piano** | `../motore_c/joi_pmc.cpp` | traduce la scelta in obiettivi: dove va il baricentro, dove si appoggia ogni piede, le forze volute sotto i piedi, la posa. Si ripianifica ogni 10 ms guardando il corpo vero |
| **CMC** | `../motore_c/joi_motore.c`, come prima | risolve quali dei 416 muscoli attivare e quanto per ottenere quegli obiettivi |
| **corpo** | MuJoCo, come prima | 5 passi di fisica da 2 ms con riflessi spinali |

Dopo ogni movimento Joi confronta ciò che aveva previsto con ciò che è successo e corregge le previsioni successive (la correzione resta salvata nel browser).

**La rete.** Due reti piccole (pose e camminate), quattro copie ciascuna, 128-128 neuroni, 13 uscite. Hanno imparato da 2772 movimenti fatti dal corpo
simulato (2212 pose, 560 camminate), cadute comprese. Il disaccordo fra le copie misura quanto sono incerte, e l'incertezza pesa come rischio.

**Il cammino.** Prima non esisteva. Passi di 0,2 s con due piedi e 0,63 s con uno, lunghi fino a circa 25 cm: lento e prudente, come chi cammina in casa.
Quaranta numeri del passo sono stati **tarati** con una strategia evolutiva su percorsi di sviluppo (`dati/cammino_tarato.json`). Poi, provandola nella pagina, si è visto che spendeva troppo e si
stancava in un minuto: due di quei numeri sono cambiati a mano su percorsi di sviluppo (il bacino scende di 1,9 cm invece di 3,1, quindi ginocchia più dritte; il piede si alza di 2,8 cm invece di 3,6).
La potenza è scesa da 473 a 283 W.

**Perché cadeva camminando.** Quando le si chiedevano più camminate di seguito, la prima versione cadeva in circa una su dieci. Seguendo passo per passo gli ultimi secondi prima delle cadute sono venute fuori tre cose:
* *il piede d'appoggio ruotava in fuori.* Appena caricato girava sotto il peso, i talloni si avvicinavano, le gambe si incrociavano e due o tre passi dopo cadeva. Per il controllo tenere ferma l'anca d'appoggio contava troppo poco: ora conta quattro volte
  tanto, e i passi incrociati sono 0 su 854 contro 15 su 849 (semi di sviluppo 7750-7771). È la causa principale;
* *il piano saltava all'arrivo.* A più di 10 cm dalla meta aggiungeva passi mentre si stava già fermando, e il punto d'equilibrio voluto si spostava di 8 cm in un centesimo di secondo. Ora si ferma, e se manca strada riparte da ferma. Visto in una caduta sola;
* *il passo troppo lungo.* Nei dati raccolti prima di queste correzioni: nessuna caduta su 89 camminate con passi fra 14 e 20 cm, il 29 % sopra i 24 cm.

Provati e scartati: piedi più larghi (nessun vantaggio, più energia), piede in volo che scansa quello a terra (peggio), anca ancora più rigida (peggio).

**La fatica della vita continua.** Il modello di fatica della 6.9.5 (3CC-r) è fatto per sforzi veri. In piedi senza fare nulla l'avrebbe detta esausta dopo cinque minuti, e coi glutei stanchi cade. Solo nel
corpo libero, quindi, conta solo la parte di sforzo che farebbe una persona (10 watt su 62 da ferma, 125 su 283 camminando: il controllo tiene il corpo troppo rigido), e ai carichi bassi il recupero resta svelto. L'unico numero nuovo è **tarato** su un dato umano
(un'ora al 5 % della forza massima ne toglie il 12 %: Sjøgaard e altri 1986) e ne ritrova un altro non usato (un'ora di sforzi intermittenti si regge fino al 14 %: Björkstén e Jonsson 1977). I movimenti registrati usano il modello di prima.

**La rete sceglie anche il passo.** Prima di partire prova dodici modi di fare la strada (passi da 14 a 23 cm, giri da 0,10 a 0,16 radianti a passo), prevede per ognuno il rischio di cadere e tiene il migliore.

**Se è stanca lo dice.** Il rischio tiene conto della stanchezza di quel momento. Se passa il 15 %, Joi risponde che ha le gambe stanche, riposa in piedi e parte quando il
rischio è sceso sotto l'8 % (al massimo quattro minuti).

**Chi viene prima se il computer è lento.** Prima il motore, poi gli occhi, poi lo schermo: se la scheda video manca o è lenta, la scena perde definizione e fotogrammi, e gli occhi guardano meno spesso, così il corpo resta il più vicino possibile ai 100 cicli al secondo.

## Misure
«Tarato» = scelto guardando il risultato. «Validato» = misurato una volta su semi mai usati (≥ 9000). Fra parentesi quadre gli intervalli al 95 %.

| che cosa | risultato | obiettivo scritto prima | esito |
|---|---|---|---|
| **A.** motore nella pagina vera, occhi accesi, senza scheda video: 16 pose e spinte, tre giri | media 8,6-9,7 ms per ciclo; sotto 10 ms in 39 prove su 48; 99-112 cicli al secondo | media ≤ 10 ms per ciclo in ogni movimento | **passa in parte**: 16 su 16 nel primo giro, 10 su 16 nel terzo |
| la stessa, mentre cammina (quattro giri) | 7,5-7,8 ms, 99-100 cicli al secondo, quando il processore era libero; 10,2-11,6 ms, 76-86 cicli al secondo, quando non lo era | come sopra | **non passa** sulla macchina di prova quando è occupata |
| il solo motore che cammina, stessa camminata rifatta 8 volte, per ogni ciclo il tempo migliore | 7,8 ms in media: 128 cicli al secondo; il 9 % dei cicli supera i 10 ms e si recupera nei successivi | — | è la velocità vera del motore su un processore a 2,8 GHz (8,5 ms, 118 al secondo, sui browser senza le istruzioni più recenti) |
| 18 movimenti del test cieco di sempre | 18 in piedi su 18 (prima 16), scarto articolare uguale o minore | stesso esito, non oltre +0,3° | passa |
| **B1.** la rete prevede le cadute (182 pose e 189 camminate nuove) | area 0,83 [0,75; 0,90] nelle pose, 0,92 [0,84; 0,97] nel cammino | ≥ 0,75 | passa |
| la rete prevede l'energia | R² 0,83 [0,77; 0,88] nelle pose, 0,81 [0,72; 0,87] nel cammino | ≥ 0,8 | passa (nella prima versione il cammino si fermava a 0,48) |
| la rete prevede la precisione della posa | R² 0,28 [0,00; 0,43] e 0,31 [0,09; 0,51] | ≥ 0,5 | **non passa** |
| **B2.** cadute per movimento scelto (411 movimenti, semi 9440-9459, versione finale) | rete 0,7 % [0; 2,0], a caso 10,7 % [6,2; 17,8], sempre lo stesso 1,4 % [0; 3,8] | meno di «a caso» | passa |
| joule per unità di bisogno tolto | rete 262 [223; 314], a caso 413 [333; 534], sempre lo stesso 439 [293; 573] | meno di tutti e due | passa |
| **B3.** 100 percorsi a caso, uno per volta (semi 9700-9799) | 97 in piedi [91,5; 99,0], 274 W | nessuno, si riporta com'è | — |
| 120 percorsi, sei di seguito senza riposo (semi 9800-9819) | 117 in piedi [92,9; 99,1], 278 W; le tre cadute sono tutte nella sesta camminata | come sopra | — |
| **B4.** correzione in linea con 2 kg in mano | dopo 5 movimenti sbaglia il 24 % in meno [10; 32] | meno errore dopo 5 movimenti | passa |
| la stessa, pavimento inclinato di 1° | primi 5 movimenti 11 % in meno [2; 17]; dopo, 7 % in più [1; 15] | come sopra | **non passa** (con 3° cade subito) |
| **C.** bisogno di muoversi: partenza 13:00, corpo mai usato | bisogno medio 0,92 → 0,76; spinta complessiva 1,28 → 1,01 | le altre variabili non peggio del 5 % | passa |
| partenza 21:00 | bisogno medio 0,90 → 0,56; spinta complessiva 1,19 → 1,23 (+4 %) | come sopra | passa di poco |

**Un primo giro è andato male, e si vede qui.** La prima versione della scelta cadeva in un movimento su cinque (26 su 125, semi 9100-9129): quasi sempre mentre tornava in piedi
da una posa. Tre correzioni, provate su semi di sviluppo: fra due pose si torna dritti; il ritorno si prevede prima di piegarsi; fra i candidati ci sono anche pose piccole. La
tabella riporta la misura rifatta su semi nuovi con la versione finale; una misura precedente e più grande (547 movimenti, semi 9400-9429) dava 2,4 % di cadute contro 18,9 % a caso e 1,9 % sempre lo stesso.

**Il cammino confrontato con le persone** (numeri non usati per tararlo):
* i due piedi sono a terra insieme per il 24 % del ciclo: come negli adulti (20-25 %);
* va a circa 0,26 m/s, contro 1,2-1,4 m/s di un adulto: il passo corto di chi si muove in una stanza piccola;
* spende circa 275 W: **più del doppio di una persona** dello stesso peso a quella velocità (circa 125 W con la formula di Ralston 1958). I muscoli
  lavorano troppo uno contro l'altro, perché il controllo tiene il corpo rigido per non cadere.


**I 100 Hz, detto chiaro.** La macchina di prova è un processore condiviso (Xeon a 2,8 GHz, 4 processori virtuali, nessuna scheda video) la cui velocità nella giornata è cambiata di tre volte. A processore libero il motore
sta sopra i 100 cicli al secondo anche camminando; quando altri lo occupano, no. Su un computer con scheda video e processore recente ci si aspetta margine, ma **qui non si è potuto misurare**: la scheda «Corpo in movimento»
scrive quanti passi al secondo sta facendo davvero. Se il computer non ce la fa il comando resta uno ogni 10 ms del tempo di Joi: si muove un po' più lentamente del vero, non peggio. Si misura con `prove/cento.js` e `prove/cammino_netto.js`.

## Limiti
* Cadere è ancora possibile, soprattutto nelle pose estreme: il PMC le evita, non le esclude. Non si rialza da sola: riparte in piedi.
* La rete prevede male quanto sarà precisa una posa. Riconosce le camminate più pericolose delle altre, ma **sottovaluta il pericolo**: prevedeva lo 0,3-0,4 % di cadute, sono state il 2,7 % (6 su 220).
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
