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

## Migliora Joi? (parte B)
**Tutte le persone di queste prove sono simulate.** Tarato e verificato stanno su dati diversi.

**Iniziativa** (tarata sui semi 1–3, verificata sui semi 101–103, 750 persone per tre popolazioni): spinta media 1,034 contro 1,031 (+0,3 %, ammesso
5 %). Proposte ignorate ogni 10 turni: 1,03 → 0,94; con chi ha gusti marcati 1,12 → 0,94; con chi li cambia a metà 1,13 → 0,96. **Entra.**
Senza imparare la gara non migliora niente: il guadagno viene dalla regola delta.

**Quale risposta** (κ tarato su metà di 770 frasi vere, verificato sull'altra metà con altri 24 gusti simulati): somiglianza 0,522 → 0,527; frasi gradite
0,574 → 0,621 nelle prime 100, 0,613 → 0,659 dopo. Rifatto con il codice della pagina (compresa la regola sulle prese di distanza): 0,522 → 0,528,
0,586 → 0,630, 0,623 → 0,668; ripetizioni uguali. **Entra.** Il guadagno (circa 5 frasi gradite in più su 100) vale se i gusti dipendono dalla raccolta: con
persone vere non è mai stato misurato.
