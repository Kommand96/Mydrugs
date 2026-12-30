# Joi 6.9.6 — le scelte sono una gara (RL-ARD)

Modello: Miletić S., Boag R. J., Trutti A. C., Stevenson N., Forstmann B. U., Heathcote A. (2021), *A new model of decision
processing in instrumental learning tasks*, eLife 10:e63055, DOI 10.7554/eLife.63055 (CC BY, compatibile). Riscritto in C++
dalle equazioni, non dal codice degli autori. Protocollo scritto prima di misurare: `PROTOCOLLO.md`.

## Che cos'è
Ogni alternativa è un corridore che va verso una soglia. Lo spingono tre cose: l'urgenza (uguale per tutti), il vantaggio sulle altre
alternative e la somma dei valori. Vince il primo, e il tempo della gara è il tempo della decisione. Dopo ogni scelta il valore
dell'alternativa scelta si sposta verso l'esito (regola delta). Con più di due alternative c'è un corridore per ogni confronto a due, e
un'alternativa vince quando tutti i suoi sono arrivati (Win-All).

| pezzo dell'articolo | dove |
|---|---|
| regola delta (Eq. 1), RL-ARD (Eq. 4), più alternative Win-All (Eq. 7) | `cpp/rlard.hpp` |
| probabilità e tempi attesi (formula di p. 26) | `Gara::densita`, `Gara::probabilita` |
| modelli di confronto: DDM (Eq. 2), RD (Eq. 3), lARD, soft-max (Eq. 5) | `cpp/rlard.hpp`, solo per le prove |
| velocità contro accuratezza (esperimento 2) | soglia e urgenza cambiano quando chi scrive ha fretta |
| stima dei parametri, gerarchica, e BPIC | `prove/gerarchico.cpp` |

I tempi di arrivo si estraggono in modo esatto dalla distribuzione di Wald, senza simulare il percorso passo per passo.

## Dove si collega in Joi
Regola di entrata scritta prima: una parte che non passa la verifica resta fuori (`PROTOCOLLO.md`, B).

1. **L'iniziativa in chat** (rispondere e basta, fare una domanda, raccontare un pensiero). I valori li prevede l'agente della 6.9.3:
   `valore = 0,5 + (spinta di adesso − punteggio) / 0,3`. Dopo ogni messaggio si guarda com'è andata e si corregge, per questa persona.
2. **Quale risposta, fra quelle quasi pari.** Prima era una lotteria soft-max. Ora le vicine corrono, e i pollici insegnano da quali
   raccolte arrivano le frasi che piacciono. Se fra le vicine c'è una presa di distanza da una frase offensiva i gusti non contano.
3. **La pausa prima di parlare** è il tempo della gara (mai più di 2,5 s), contato da quando si preme invio: se il calcolo ha
   già preso di più, Joi non aspetta. Chi scrive tre messaggi cortissimi di fila «ha fretta»: soglia più bassa e urgenza più alta,
   nei rapporti misurati dall'articolo.
4. **Il sé, che sceglie che cosa fa il corpo** (10 comportamenti, ogni 10 minuti di vita): `valore = 0,5 + (spinta − punteggio) / 1`,
   e impara lo scarto fra sollievo atteso e sollievo vero, per comportamento e per bisogno dominante (200 numeri).

**Non passano mai dalla gara:** crisi, salute, dosi pericolose, minorenni, promemoria, risposte fisse. Non hanno pause in più.
«Dimentica quello che ti ho raccontato» azzera ciò che le gare hanno imparato della persona.

## Il modello è giusto? (parte A del protocollo)
| controllo | esito |
|---|---|
| Wald: densità contro ripartizione | scarto massimo 8·10⁻⁸ |
| estrazione esatta contro ripartizione | 0,0037 (il caso ne ammette 0,0062) |
| DDM: densità contro formula chiusa | 4·10⁻¹⁴ |
| Win-All con 2, 3 e 10 alternative: formula contro gara | probabilità entro 0,0009, tempo entro 0,08 % |
| formula contro simulazione passo per passo, scritta a parte | probabilità entro 0,01, tempo entro 1 % |

**Gli esperimenti dell'articolo rifatti con i parametri della tabella 1, senza ritocchi.** I valori umani sono letti a occhio dalle figure
(errore di lettura circa 0,01–0,02), quindi sono un confronto grossolano, non un adattamento.

| esperimento | che cosa | Joi | persone |
|---|---|---|---|
| 1 | risposte giuste, inizio → fine | 0,567 → 0,822 | ≈ 0,585 → 0,79 |
| 1 | tempo mediano (s) | 0,76 → 0,64 | ≈ 0,76 → 0,61 |
| 2 | effetto della fretta sul tempo (s) | −0,124 → −0,086 | ≈ −0,11 in media |
| 3 | dopo l'inversione, la vecchia scelta scende sotto metà | prova 11 | ≈ prova 8 |
| 4 (tre alternative) | facile, premi alti: risposte giuste | 0,361 → 0,766 | ≈ 0,47 → 0,725 |
| 4 | facile, premi alti: tempo (s) | 1,15 → 0,90 | ≈ 1,12 → 0,94 |
| 4 | difficile, premi bassi: risposte giuste | 0,357 → 0,666 | ≈ 0,365 → 0,63 |

Il ritardo dopo l'inversione è un difetto del modello, non di questa riscrittura: lo dichiara l'articolo.

**Recupero dei parametri** (persone finte con parametri noti, correlazione fra veri e stimati):

| metodo | α | a | t0 | V0 | wd | ws |
|---|---|---|---|---|---|---|
| una persona alla volta, 165 persone (`prove/recupero.cpp`) | 0,80 | 0,53 | 0,45 | 0,85 | 0,18 | 0,87 |
| gerarchico come nell'articolo, 55 persone (`prove/gerarchico.cpp`) | 0,90 | 0,80 | 0,76 | 0,95 | 0,84 | 0,93 |

Su quelle 55 persone finte, generate con RL-ARD, il BPIC sceglie RL-ARD (3064) prima di lARD (3228), RD (4464) e DDM (5916). È lo stesso ordine
dell'articolo, ma dice solo che il metodo sa riconoscere il modello che ha prodotto i dati. Le catene sono quasi ferme, non del tutto
(Gelman-Rubin del gruppo 1,09 per RL-ARD).

**Persone vere.** I dati degli autori (https://osf.io/ygrve/) non si sono potuti scaricare: il sito respinge i collegamenti automatici. **Cambio rispetto al protocollo
(A.5):** al loro posto 28 persone vere, 5.280 scelte, nello stesso tipo di compito (selezione probabilistica: coppie premiate 80/20, 70/30, 60/40), distribuite
con HDDM 1.0.1 (`hddm/examples/rlddm_data.csv`, BSD). È uno studio che l'articolo non usa. I dati non sono copiati qui (`prove/prepara_hddm.py`).

| modello | BPIC, tutte le prove (più basso è meglio) | previsione dell'ultimo 30 % delle prove, mai visto (per prova, più alto è meglio) |
|---|---|---|
| **RL-ARD** | **9103** | −1,096 |
| lARD (senza la somma dei valori) | 9391 | **−1,081** |
| DDM | 9930 | −1,135 |
| RD (senza vantaggio) | 10092 | −1,193 |

* I due modelli «a vantaggio» battono gli altri in tutti e due i confronti: l'idea centrale dell'articolo regge anche su altre persone.
* RL-ARD è primo nella spiegazione, ma nella previsione di prove mai viste lo supera di poco la versione senza la somma dei valori. Su queste persone il peso della somma viene
  in media negativo (−0,63; nell'articolo +0,36): quel termine è il meno sicuro del modello. (Previsione delle prove finali con catene convergenti, due semi; DDM e RD con uno.)
* **I parametri usati in Joi non descrivono queste persone** (`prove/cieca_hddm.cpp`, nessun adattamento): nella coppia facile, alla fine, Joi sceglie giusto 0,91–0,95 delle
  volte in 0,6 s, loro 0,83 in 0,8 s. Sono i parametri degli studenti dell'esperimento 1, non di chiunque.

## Migliora Joi? (parte B)
**Tutte le persone di queste prove sono simulate.** Tarato e verificato stanno su dati diversi.

**Iniziativa** (tarata sui semi 1–3, verificata sui semi 101–103, 750 persone per tre popolazioni): spinta media 1,034 contro 1,031 (+0,3 %, ammesso
5 %). Proposte ignorate ogni 10 turni: 1,03 → 0,94; con chi ha gusti marcati 1,12 → 0,94; con chi li cambia a metà 1,13 → 0,96. **Entra.**
Senza imparare la gara non migliora niente: il guadagno viene dalla regola delta.

**Quale risposta** (κ tarato su metà di 770 frasi vere, verificato sull'altra metà con altri 24 gusti simulati): somiglianza 0,522 → 0,527; frasi gradite
0,574 → 0,621 nelle prime 100, 0,613 → 0,659 dopo. Rifatto con il codice della pagina (compresa la regola sulle prese di distanza): 0,522 → 0,528,
0,586 → 0,630, 0,623 → 0,668; ripetizioni uguali. **Entra.** Il guadagno (circa 5 frasi gradite in più su 100) vale se i gusti dipendono dalla raccolta: con
persone vere non è mai stato misurato.

**Il sé** (24 ore di vita simulata per prova, corpo Physiomodel intero; più basso è meglio). K e riferimento tarati solo sulla partenza delle 6:00
(1,29 contro 1,86 della 6.9.5), verificati su orari mai usati:

| partenza | 6.9.5 | RL-ARD, seme 1 | RL-ARD, seme 2 | solo regola delta, senza gara |
|---|---|---|---|---|
| 18:00 | 1,255 | 1,321 | 1,270 | 1,167 |
| 0:00 | 1,288 | 1,220 | 1,216 | 1,174 |
| **media** | **1,27** | **1,26 (−1 %, ammesso +5 %)** | | 1,17 |
| 18:00, «dormire» e «riposare» si scambiano gli effetti dopo 8 ore | 1,404 | 1,423 | 1,319 | |
| 0:00, come sopra | 1,655 | 1,436 | 1,331 | |
| **media** | **1,53** | **1,38 (−10 %)** | | |
| 12:00 (prova in più, non prevista dal protocollo) | 2,021 | 1,283 | | |

**Entra.** Che cosa dicono e che cosa no:
* a corpo normale è pari a prima, non migliore; se le sue azioni smettono di funzionare come prima si adatta, e prima non poteva;
* il merito è della regola delta. La gara da sola costa: è una scelta con un po' di caso, e senza di essa si scenderebbe a 1,17. Resta perché è il modello
  richiesto e perché porta il tempo di decisione e un'esplorazione che dipende da quanto le alternative sono vicine;
* sono due orari e due semi: differenze di pochi centesimi non contano. Alle 18:00 con l'inversione un seme su due va appena peggio di prima.

## Limiti
* Il tempo della decisione è una **previsione del modello** tarata su persone, non qualcosa che Joi «sente»: Joi calcola in millisecondi e poi aspetta.
* I parametri sono medie di gruppo degli studenti dell'esperimento 1, non di chi usa Joi: altre persone vere sono più lente e meno precise (vedi sopra). Tarati da noi sono solo i fattori che portano i punteggi di
  Joi sulla scala del modello (K, κ), la soglia dell'iniziativa e il riferimento del sé.
* Le persone, i pollici e i gusti sono simulati. Nessuna prova con persone vere.
* L'articolo prova Win-All con tre alternative (esperimento 4). Con dieci, come nel sé, qui è verificata la matematica, non il confronto con persone.
* Joi non risponde meglio nel merito: cambia **quale** frase si dice fra frasi già vicine.

## Controlli sulla pagina definitiva
`Joi_6_9_6_gara_gpl-3.0.html`, 2.039.823.381 byte, SHA-256 `998b4fff5c079fe1385fb0892a6d0c7ccc4ec91d68af90b60519845e17b936c3`.
* 404 frasi: 0 delle 275 risposte protette cambiate rispetto alla 6.9.5; delle altre 129 ne cambiano 16 (stesso tipo, altra frase; stesse giuste: 53 e 53).
* Scene di prima: 160 verifiche su 163 (159 nella 6.9.5; le tre rosse c'erano già). Corpo: 36 su 36. Ricarica con la fatica: 2 su 2.
* Scene nuove (`prove/scene_h.json`, `scene_i.json`): 16 su 16. La crisi non passa dalla gara e non aspetta; i pollici insegnano; «dimentica…» azzera; ciò che
  si è imparato, in chat e nel sé, resta dopo la ricarica.
* Modulo da solo (`prove/modulo696.js`): 19 su 19; salvataggio del sé (`prove/salva696.js`): a posto. Zero errori della pagina.

## File
`cpp/` modello e API · `js/decisione696.js` chat · `js/ard696.js` il sé, nel worker del corpo · `dati/` modulo compilato · `strumenti/compila.sh` (serve emsdk),
`pagina696.py` (6.9.5 → 6.9.6) · `prove/` `verifica.cpp` (parte A), `recupero.cpp`, `gerarchico.cpp` e `finti.cpp` (stima bayesiana), `prepara_hddm.py` e `cieca_hddm.cpp` (persone vere), `iniziativa696.cpp`,
`scelte696.js` (risposte), `corpo696.js` (il sé, con il corpo intero), scene.
