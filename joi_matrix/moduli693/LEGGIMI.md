# Joi 6.9.3 — sei moduli in C++ (WebAssembly)

Base: Joi 6.9.2, che resta intatta. Richiesta del 29/12/2026: CTCS-HRRL, aggiunta al sonno, curiosità, corpo fungiforme, memoria prospettica, uso di vg. Nel messaggio c'era scritto «cinque», l'elenco ne contava sei: sono state fatte tutte. Il codice nuovo è C++ compilato in WebAssembly (un solo modulo da 558 kB); in JavaScript c'è solo il collegamento con la pagina.

## 1. Che cosa cambia per chi parla con Joi

| Modulo | Che cosa si vede |
|---|---|
| **Memoria prospettica** (`cpp/prospettiva.hpp`, `quando.hpp`) | «Ricordami di comprare il latte domani alle 18», «la prossima volta che ci parliamo ricordami…», «quando parliamo di cucina ricordami…». Si sposta, si annulla, si elenca. Se racconti un appuntamento, dopo Joi chiede com'è andata. Funziona solo a pagina aperta: se era chiusa, lo dice appena torni |
| **Curiosità** (`cpp/curiosita.hpp`) | Joi fa qualche domanda su di te, scegliendo quella che le toglie più incertezza. «Basta domande» la ferma |
| **Sonno** (`cpp/sonno.hpp`) | Mentre dorme ripercorre i tuoi ricordi; se trova un legame fra due cose lontane te lo racconta il giorno dopo |
| **Corpo fungiforme** (`cpp/fungiforme.hpp`) | Riconosce le frasi già dette o simili e le usa meno; un 👎 abbassa anche le frasi che si somigliano |
| **CTCS-HRRL** (`cpp/ctcs.hpp`, `iniziativa.hpp`) | Due agenti: uno decide quando rispondere e basta, fare una domanda o raccontare un pensiero; l'altro guida il corpo fisiologico al posto di quello in JavaScript, che resta di riserva |
| **vg** (`cpp/varianti.hpp`, `sonno.hpp`, `terzi/`) | Le frasi dei moduli nuovi sono grafi di variazione: 754 forme in sette lingue, mai due volte di fila la stessa. Nel sonno misura quanto regge il percorso fra due ricordi |

**Regole di tatto.** Niente domande, pensieri o promemoria nei turni di crisi e di salute; nei turni tristi niente domande, e nemmeno nei tre successivi. Dopo un rifiuto niente domande per cinque turni, dopo una domanda lasciata cadere per due. Ai minorenni non si chiede dove vivono né che lavoro fanno. «Dimentica quello che ti ho raccontato» cancella anche tutto questo. Le regole di crisi, dosi e minorenni non sono state toccate.

## 2. Che cosa viene da dove
- **CTCS-HRRL:** equazioni dell'articolo (`a = argmin d(ζ+fΔt) + ∂J/∂ζ·f`, le due perdite L_f e L_J). Aggiunte mie, che nell'articolo non ci sono: quando esplora, l'agente sceglie fra le azioni provate meno; mentre dorme ripassa le esperienze. Il gradiente intero di L_J è giusto (scarto 0,0009 dalle differenze finite) ma impara peggio: si usa il semi-gradiente.
- **Sonno:** l'articolo descrive i vincoli deliberati e automatici sul pensiero; i numeri dei tre stati li ho scelti io.
- **Curiosità:** guadagno d'informazione atteso su 16 caratteristiche, con probabilità ricavate da persone di Multi-Session Chat; `p(x) ∝ exp(−E(x))`.
- **Corpo fungiforme:** proiezione sparsa e casuale, poi solo le cellule più attive (il filtro di Bloom della mosca); le sinapsi deboli segnano il già visto, la dopamina il giudizio.
- **vg:** commit `2cea75b9f1e1` di vgteam/vg. Presi `k_widest_paths`, `simplify_siblings`, `merge`; da libbdsg (`2d379fcb6e85`) `HashGraph`; da libhandlegraph (`90b794dff40e`) l'interfaccia e `count_walks`; più structures (`d283203c3b70`) e sparsepp (`0d0b7a40e128`). Due correzioni per i 32 bit di WebAssembly (`hash_map.hpp`, `spp_utils.h`, segnate «Joi 6.9.3») e tre file ponte. **Non è vg intero**, e non tocca le risposte normali di Joi.

## 3. Le misure
Previsioni scritte prima in `PROTOCOLLO.md`.

@@TABELLA@@

## 4. Che cosa resta aperto
- **Persone simulate.** L'agente dell'iniziativa ha imparato da persone finte; di vere ha solo le frequenze misurate su 1.867 messaggi. Se a una persona vera piaccia di più, non si sa.
- **Il corpo dipende dal seme.** Vedi la tabella: addestrare da zero a volte va molto male. Nella pagina si parte da pesi già scelti e si impara piano.
- **vg nel sonno serve solo con più ricordi** (sotto i dieci non cambia nulla).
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
Prove: `prove/pagina693.js` con `scene_a…d.json` (pagina vera, orologio spostabile), `prove/parita.*` (WebAssembly uguale al nativo), `prove/scene_punti.py` (memoria prospettica), `prove/iniziativa_prova.cpp`, `prove/corpo693.js`, `prove/forme.cpp`, `prove/vg_sonno.cpp`.
