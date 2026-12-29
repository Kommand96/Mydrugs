# Joi 6.9.3 — sei moduli in C++ (WebAssembly)

Base: Joi 6.9.2, che resta intatta. Richiesta del 29/12/2026: CTCS-HRRL, aggiunta al sonno, curiosità, corpo fungiforme, memoria prospettica, uso di vg. Nel messaggio c'era scritto «cinque», l'elenco ne contava sei: sono state fatte tutte. Il codice nuovo è C++ compilato in WebAssembly (un solo modulo da 558 kB); in JavaScript c'è solo il collegamento con la pagina.

## 1. Che cosa cambia per chi parla con Joi

| Modulo | Che cosa si vede |
|---|---|
| **Memoria prospettica** (`cpp/prospettiva.hpp`, `quando.hpp`) | «Ricordami di comprare il latte domani alle 18», «la prossima volta che ci parliamo ricordami…», «quando parliamo di cucina ricordami…». Si sposta, si annulla, si elenca. Se racconti un appuntamento, dopo Joi chiede com'è andata. Funziona solo a pagina aperta: se era chiusa, lo dice appena torni |
| **Curiosità** (`cpp/curiosita.hpp`) | Joi fa qualche domanda su di te, scegliendo quella che le toglie più incertezza: quando c'entra con ciò che hai detto, oppure dopo un messaggio breve. «Basta domande» la ferma |
| **Sonno** (`cpp/sonno.hpp`) | Mentre dorme ripercorre i tuoi ricordi; se trova un legame fra due cose lontane te lo racconta il giorno dopo |
| **Corpo fungiforme** (`cpp/fungiforme.hpp`) | Riconosce le frasi già dette o simili e le usa meno; un 👎 abbassa anche le frasi che si somigliano |
| **CTCS-HRRL** (`cpp/ctcs.hpp`, `iniziativa.hpp`) | Due agenti: uno decide quando rispondere e basta, fare una domanda o raccontare un pensiero; l'altro guida il corpo fisiologico al posto di quello in JavaScript, che resta di riserva |
| **vg** (`cpp/varianti.hpp`, `sonno.hpp`, `terzi/`) | Le frasi dei moduli nuovi sono grafi di variazione: 754 forme in sette lingue, mai due volte di fila la stessa. Nel sonno misura quanto regge il percorso fra due ricordi |

**Regole di tatto.** Niente domande, pensieri o promemoria nei turni di crisi e di salute; niente domande dopo una risposta di conoscenza o su temi pesanti; nei turni tristi niente domande, e nemmeno nei tre successivi. Dopo un rifiuto niente domande per cinque turni, dopo una domanda lasciata cadere per due. Ai minorenni non si chiede dove vivono né che lavoro fanno. «Dimentica quello che ti ho raccontato» cancella anche tutto questo. Le regole di crisi, dosi e minorenni non sono state toccate.

## 2. Che cosa viene da dove
- **CTCS-HRRL:** equazioni dell'articolo (`a = argmin d(ζ+fΔt) + ∂J/∂ζ·f`, le due perdite L_f e L_J). Aggiunte mie, che nell'articolo non ci sono: quando esplora, l'agente sceglie fra le azioni provate meno; mentre dorme ripassa le esperienze. Il gradiente intero di L_J è giusto (scarto 0,0009 dalle differenze finite) ma impara peggio: si usa il semi-gradiente.
- **Sonno:** l'articolo descrive i vincoli deliberati e automatici sul pensiero; i numeri dei tre stati li ho scelti io.
- **Curiosità:** guadagno d'informazione atteso su 16 caratteristiche, con probabilità ricavate da persone di Multi-Session Chat; `p(x) ∝ exp(−E(x))`.
- **Corpo fungiforme:** proiezione sparsa e casuale, poi solo le cellule più attive (il filtro di Bloom della mosca); le sinapsi deboli segnano il già visto, la dopamina il giudizio.
- **vg:** commit `2cea75b9f1e1` di vgteam/vg. Presi `k_widest_paths`, `simplify_siblings`, `merge`; da libbdsg (`2d379fcb6e85`) `HashGraph`; da libhandlegraph (`90b794dff40e`) l'interfaccia e `count_walks`; più structures (`d283203c3b70`) e sparsepp (`0d0b7a40e128`). Due correzioni per i 32 bit di WebAssembly (`hash_map.hpp`, `spp_utils.h`, segnate «Joi 6.9.3») e tre file ponte. **Non è vg intero**, e non tocca le risposte normali di Joi.

## 3. Le misure
Previsioni scritte prima in `PROTOCOLLO.md`.

| Misura | Previsto | Misurato | |
|---|---|---|---|
| **Memoria prospettica**, 49 impegni in scene mai viste, sette lingue (Set-F1) | ≥ 0,80 in ogni lingua | **0,928** alla prima e unica prova cieca: it 1,00 · en 1,00 · pt 1,00 · de 0,93 · es 0,92 · fr 0,83 · nl 0,80. Dopo le correzioni 1,000, ma quelle scene ormai le conosce | regge |
| Falsi allarmi su messaggi veri senza impegni | ≤ 2% | 0,07–0,13% | regge |
| **Curiosità**, incertezza che resta dopo le domande (100 persone tenute da parte) | meno che a caso e che in ordine fisso | da 1,244 a **0,192** bit; a caso 0,479, ordine fisso 0,409 | regge |
| Curiosità, prevede le domande delle persone vere | meglio con il guadagno d'informazione | +0,068 ± 0,015 bit a domanda, ma la domanda vera è fra le prime 5 meno spesso (49% contro 91%) | **solo in parte** |
| **Corpo fungiforme**, correlazione con la novità vera | meglio del filtro concorrente (LSBF) di 0,05, Bloom classico vicino a 0 | 0,204 contro 0,154 con 67 frasi, 0,254 contro 0,113 con 200; Bloom 0,01–0,04. Resta una correlazione bassa | regge |
| Corpo fungiforme, un 👎 si estende alle frasi simili | simili ≥ 50%, lontane < 10% | 65% e 5% | regge |
| **Sonno**, varietà dei pensieri | rimuginio < veglia < sogno | 0,65 < 0,83 < 0,99; i numeri dei tre stati li ho regolati io, quindi è **tarato, non validato** | regge |
| Sonno, legami sensati | più del caso | 53 su 59 contro 14 su 59; un solo giudice, che ha scritto il modulo | regge |
| **CTCS-HRRL, iniziativa**, persone simulate mai viste (spinta media, più bassa è meglio) | meglio del caso e di un ritmo fisso | **0,982** e 0,965 (due semi); miglior ritmo fisso 1,042, caso 1,142, mai 1,182 | regge |
| CTCS-HRRL, iniziativa, meno domande a chi non risponde | meno | 1,01 contro 1,13 ogni dieci turni: quasi uguale | **appena** |
| **CTCS-HRRL, corpo**, 24 ore simulate (spinta media, più bassa è meglio) | meglio dell'agente in JavaScript e del caso | pesi scelti su una prova e poi fermi: **1,90 e 1,87** su due ore di partenza mai usate; riposo 3,24 e 3,23, caso 9,10, agente JavaScript 4,10 | regge |
| CTCS-HRRL, corpo, addestrato da zero | (visto durante le prove) | un seme su due va malissimo: 2,21 contro 21,66. I pesi della pagina sono il seme riuscito | **instabile** |
| CTCS-HRRL, corpo, se continua a imparare mentre vive | (visto durante le prove) | peggiora molto: 20,95. Con i pesi fermi e il sé che regola: 1,88. Nella pagina i pesi restano fermi | **non regge** |
| **vg**, frasi | nessuna sgrammaticata, mai due uguali di fila | 754 forme, 0 guasti ai controlli automatici | regge |
| vg nel sonno | (aggiunta dopo) | il legame scelto cambia in 0 persone su 59 con 6 ricordi, 2 con 10, 19 con tutti; se sia migliore non è misurato | **non dimostrato** |
| WebAssembly uguale al nativo | (aggiunta) | 4.897 righe su 4.897 | regge |
| **404 frasi in sette lingue**, 6.9.2 contro 6.9.3 | nessuna risposta di crisi o di salute cambiata | 0 risposte protette cambiate, 5 frasi neutre diverse, risposte giuste identiche (150 su 404 nei due casi) | regge |
| Messaggi in più nelle stesse 404 frasi | (visto durante le prove) | 33 domande di Joi, molte fuori luogo («cos'è l'eutanasia?» → «hai fratelli?»). Corretto: niente domande dopo le conoscenze e sui temi pesanti. Riprovate tutte forzando la domanda: ne restano 3, solo dopo modi di dire («me muero de risa») | **corretto** |
| **Conversazioni alla cieca**, 28 chat vere di altri (181 turni, sette lingue), risposta di base | non peggio della 6.9.2 | prima prova +0,46 su 2 [0,14; 0,78], ripetuta con chat e seme nuovi **+0,10 [−0,15; 0,35]**. Per la regola scritta prima vale la seconda: **non peggio**, miglioramento non dimostrato. In 104 turni su 181 la risposta è identica | regge |
| Domande di Joi nelle stesse chat | naturali | prima prova 16 su 90 turni, quasi tutte fuori argomento; limitate, nella seconda sono 5 su 91 | **corretto** |

## 4. Che cosa resta aperto
- **Persone simulate.** L'agente dell'iniziativa ha imparato da persone finte; di vere ha solo le frequenze misurate su 1.867 messaggi. Se a una persona vera piaccia di più, non si sa. In più, dopo la prova alla cieca la pagina gli lascia meno occasioni di fare domande di quante ne avesse nell'addestramento: i numeri della tabella valgono per l'addestramento, non per la pagina.
- **Il corpo dipende dal seme.** Vedi la tabella: addestrare da zero a volte va molto male. Nella pagina ci sono i pesi del seme riuscito, fermi: l'agente non impara più mentre vive. Il sé omeostatico continua a regolarsi.
- **vg nel sonno serve solo con più ricordi** (sotto i dieci non cambia nulla).
- **Il pensiero del sonno chiede almeno sei ricordi.** Nell'ultima prova nella pagina, in inglese e in olandese Joi ha salvato meno di sei dei sette fatti raccontati, e il pensiero non è arrivato; nelle altre cinque lingue sì. Tutti gli altri controlli sono passati (54 su 56, 0 errori).
- **Le classi latenti della curiosità non aggiungono niente** (1,105 contro 1,106 bit): non ci sono.
- **Dimenticare con il ripasso è peggio** che perdere il ricordo più vecchio (0,48 contro 0,63): resta la regola di prima.
- **I promemoria non suonano a pagina chiusa** e non mandano notifiche.
- **«Ricordami di mandarti la ricetta»** resta «mandarti»: Joi non gira ancora la frase dal suo punto di vista.
- Le frasi non sono state riviste da madrelingua. Il giudice delle prove alla cieca è uno solo, ed è chi ha scritto il codice.
- Le risposte normali hanno gli stessi limiti della 6.9.2: una su tre, nei messaggi veri, è fuori tema.

## 5. Dati e licenze
Multi-Session Chat (ParlAI, MIT) per frequenze, probabilità e prove. vg, libhandlegraph, libbdsg: MIT; structures: Apache 2.0; sparsepp: BSD. Testi in `LICENZE.txt`, anche dentro la pagina. Tutto compatibile con la GPL-3.0. Nessun modello che genera testo.

## 6. Rifare tutto
```
bash strumenti/compila.sh wasm joimoduli693.js                                  # serve emsdk
python3 strumenti/pesi693.py pesi693.bin.gz dati/corpo.bin                      # norme, agente dell'iniziativa, agente del corpo
python3 strumenti/pagina693.py Joi_6_9_2_relazione_gpl-3.0.html Joi_6_9_3_moduli_gpl-3.0.html joimoduli693.js pesi693.bin.gz
```
Prove: `prove/pagina693.js` con `scene_a…e.json` (pagina vera, orologio spostabile), `prove/parita.*` (WebAssembly uguale al nativo), `prove/scene_punti.py` (memoria prospettica), `prove/iniziativa_prova.cpp`, `prove/corpo693.js`, `prove/forme.cpp`, `prove/vg_sonno.cpp`, `prove/confronta693.py` (404 frasi), `prove/cieca693.py` con i fogli e i voti in `prove/cieca/`.
