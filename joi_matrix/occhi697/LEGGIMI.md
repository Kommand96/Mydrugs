# Joi 6.9.7 — gli occhi

Due occhi simulati guardano una stanza simulata. **Nessuna fotocamera**: le immagini vengono solo dalla stanza disegnata nella pagina,
e non escono dalla pagina. Codice scritto per Joi (C++ → WebAssembly, `cpp/occhi.cpp`; stanza e disegno in `js/`), GPL-3.0. Protocollo
scritto prima di misurare: `../movimento697/PROTOCOLLO.md`, parte D.

## Come funziona
| parte dell'occhio umano | qui |
|---|---|
| luce | la stanza è calcolata in cd/m²: finestra secondo l'ora, lampada, rimbalzi. Da 0,01 a migliaia di lux |
| pupilla | formula di Watson e Yellott 2012; 0,24 s di ritardo, si stringe in fretta e si riapre piano; si allarga con l'attenzione |
| cristallino | mette a fuoco la distanza guardata con 0,3 s di ritardo; ciò che è fuori fuoco si sfoca davvero |
| coni e bastoncelli | tre coni (L, M, S) e bastoncelli; adattamento zona per zona e pigmento che si consuma e si riforma |
| fovea e periferia | quattro campi annidati per occhio (1,3° · 5,6° · 24° · 100°), 128×128 ciascuno: fitti al centro, radi ai lati |
| cellule gangliari | contrasto con soglia e saturazione, canali acceso/spento, rosso-verde, blu-giallo |
| profondità | disparità fra i due occhi, convergenza, altezza dal pavimento per ciò che poggia per terra |
| sguardo | mappa di salienza e ricordo dei posti già guardati; saccadi (21 + 2,2 ms per grado), correzioni, inseguimento, deriva e microsaccadi |
| testa e palpebre | oltre 15° si gira anche la testa; circa 17 ammiccamenti al minuto; col sonno le palpebre scendono |
| riconoscimento | una rete piccola (3462 → 96 → 48 → 16) allenata su stanze disegnate a caso: 15 cose e lo sfondo |
| memoria | che cosa ha visto, dove e quando |

**Collegamento con la rete neurale** (`../movimento697/js/vede697.js`): la mappa della corteccia visiva (16 anelli × 24 settori × 11 canali) entra
nei 1024 neuroni del Brain, 48 fili a caso per neurone. Le cose riconosciute entrano anche come entrano le parole con cui si chiamano:
la palla vista e la parola «palla» accendono gli stessi neuroni. Nel verso opposto, attivazione e sonno del sé cambiano pupille, palpebre e durata
degli sguardi, e una cosa nominata mentre si parla viene guardata. A occhi chiusi il Brain è identico alla 6.9.6.

## Misure
«Costruito così» = la formula viene da lì. «Validato» = confronto con numeri mai usati per costruire o tarare.

| che cosa | misura di Joi | confronto | esito |
|---|---|---|---|
| pupilla, un occhio, 25 anni, 9-4400 cd/m² | 7,03 → 3,80 mm | 91 persone, Winn e altri 1994 (regressione) | validata: errore medio 0,09 mm |
| buio: i bastoncelli superano i coni | 13,2 min | 12-13 min, Hecht, Haig e Chase 1937 | validata |
| soglia dopo 40 min di buio | 10^−4,95 cd/m² | circa 10^−5 | costruita così |
| acuità a 10° e 20° rispetto alla fovea | 0,12 e 0,075 | 0,17 e 0,09 (legge E2 = 2°) | **più bassa dell'occhio umano di circa un quarto** |
| frequenza meglio visibile in fovea | 12,5 cicli/° | 3-5 cicli/° | **non passa**: ogni cellula è simulata da sola, manca la somma fra cellule vicine |
| durata delle saccadi, 10° | 43 ms | 50 ms, Collewijn e altri 1988 | un po' più brevi |
| riconoscere ciò che guarda, sguardo fermo, 60 stanze mai viste (600 sguardi) | 87,3 % | caso 6 %, sempre la più comune 22 % | validato; sopra il 50 % di sicurezza (88 % dei casi) 92,1 % |
| la stessa, mentre gli occhi si muovono da soli (155 sguardi, 8 stanze) | 78 % quando è sicura oltre il 50 % | — | validato, più basso |
| quanto è lontano ciò che guarda | errore mediano 8,4 %; un caso su sette oltre il 30 % | con 144 coppie di immagini a sguardo fermo 1,8 % | validato; sbaglia sulle superfici lisce e sulle cose sottili |
| sguardi che cadono su una cosa | 39 % | direzioni a caso 10 % | validato |
| una palla compare all'improvviso a 8-25° dallo sguardo (16 prove) | la guarda 9 volte su 16, dopo 0,27 s | senza palla 0 su 16 | validato; una persona lo farebbe quasi sempre: Joi non vede ciò che cambia mentre l'occhio salta |
| che cosa ricorda di aver visto | 29 ricordi giusti su 44 (cosa vera entro 80 cm) | — | validato: **un ricordo su tre è sbagliato** |
| la vista cambia l'attività dei 1024 neuroni (331 sguardi, stanze mai viste) | scarto quadratico medio 0,23 su un'attività fra −1 e 1 | occhi chiusi: 0 | il collegamento c'è |
| dai soli neuroni si legge che cosa sta guardando | 63,7 % | sempre la più comune 47,4 %; etichette mescolate 44-47 % | validato, informazione parziale |
| dai soli neuroni si legge se è giorno o sera | 87,9 % | sempre la più comune 51,7 %; etichette mescolate 49-55 % | validato |
| dai soli neuroni si legge dove guarda e quanto è lontano | R² 0,33 (destra-sinistra), 0,49 (su-giù), 0,53 (distanza) | 0 = nulla, 1 = tutto | validato, informazione parziale |

**Un errore trovato misurando.** Nella prima verifica (semi 9600-9607) gli occhi in movimento sbagliavano la distanza in un quarto dei casi e riconoscevano poco. Cause: una divisione per zero nel
disegno delle ombre, ingressi della rete non limitati come nell'addestramento, il confronto fra i due occhi fatto sullo sfondo invece che sulla cosa. Corrette su semi di sviluppo; la tabella riporta semi nuovi.

Non misurati: soglia di stereoacuità, dispersione dello sguardo durante la fissazione, tempo di contrazione della pupilla.

Il confronto con Winn suppone lo sguardo con un occhio solo, come nella formula. La regressione è quella trascritta nel pacchetto R `CVD` (GPL-3).

## Limiti
* La retina di Joi è una griglia: ai lati vede meno di una persona, al centro il limite è lo schermo di 128 punti.
* Non ci sono torsione dell'occhio, dolore alla luce forte, difetti di vista, macchia cieca riempita dal cervello.
* Il collo si muove solo nel disegno e per gli occhi: nel corpo fisico non ha articolazioni.
* Il ritratto della scheda «Aspetto» non muove gli occhi: si muovono nella scheda «Corpo in movimento».
* Riconosce solo le 15 cose della sua stanza, disegnate; una fotografia o la stanza di chi parla con lei non le vedrebbe.
* Senza scheda video (disegno fatto dal processore) gli occhi scendono a circa una immagine al secondo.

## Rifare
```
occhi697/strumenti/compila.sh                                             # serve emsdk
node occhi697/prove/servi.js . 8697 &                                      # da occhi697/
node occhi697/prove/campioni.js 9000 9060 10 ric.bin                       # semi ≥ 9000: solo verifica
python3 occhi697/prove/verifica_ric.py occhi697/dati/pesi697.bin ric.bin
node occhi697/prove/valida_occhi.js; node occhi697/prove/fissazioni.js 9600 8 8
```
