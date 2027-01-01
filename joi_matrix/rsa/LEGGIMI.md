# Joi 6.5.4 — la pragmatica: il modello Rational Speech Acts

Il modello RSA intero, come nel handout di Chris Potts «Introduction to the Rational Speech Acts model»
(Ling 130a/230a, Stanford, inverno 2022), che segue Frank & Goodman 2012 (*Science* 336:998) e Goodman & Frank 2016
(*Trends in Cognitive Sciences* 20:818). Del handout ci sono solo le equazioni; il codice è nostro, GPL-3.0.
Niente WebAssembly: sono matrici di qualche riga, 40 kB di JavaScript in tutto.

## Che cosa c'è

| file | cosa fa |
|---|---|
| `js/rsa.js` | il modello generale: gioco `(R, M, ⟦·⟧, P, C)` con α; equazioni (2), (3), (4) in spazio logaritmico; la seconda via, le tabelle passo per passo del handout; la ricorsione a profondità n e il parlante con una credenza (estensioni, dichiarate) |
| `js/rsa_mondo.js` | il parlante delle risposte sì/no della 6.4 come gioco RSA vero; l'ascoltatore della credenza |
| `js/rsa65.js` | `Joi654`, la pagina: il gioco delle facce, le implicature scalari, i gusti con il loro grado, le spiegazioni |
| `../strumenti/rsa654.py` | innesta tutto nella pagina della 6.5.3 (dieci ancoraggi, verificati uno per uno) |
| `prove/` | `handout.js`, `parita_parlante.js`, `comunicazione.js`, `scale.js`, `dialogo.js`, `pagina_joi.js` |
| `risultati/` | le uscite di tutte le prove, così come sono uscite |

Pagina: `python3 strumenti/rsa654.py <pagina 6.5.3> Joi_6_5_4_pragmatica_rsa_gpl-3.0.html` → 382,2 MB (+40 kB).

## Le equazioni e le convenzioni

    (2) P_Lit(r|m) = ⟦m⟧(r)·P(r) / Σ_r' ⟦m⟧(r')·P(r')
    (3) P_S(m|r)   = exp(α·(log P_Lit(r|m) + C(m))) / Σ_m' exp(α·(log P_Lit(r|m') + C(m')))
    (4) P_L(r|m)   = P_S(m|r)·P(r) / Σ_r' P_S(m|r')·P(r')

Due cose che il handout lascia implicite, scritte nel codice:
- un messaggio falso ha log = −∞ per **qualunque** α, anche α = 0 (la massima di Qualità). Altrimenti α = 0 dà
  0·(−∞) = NaN; con questa regola la figura 4 parte da 0,667 come nel handout;
- un messaggio vero di nessuno stato ha la riga di P_Lit a 0, uno stato senza messaggi veri la riga di P_S a 0.

Il lessico può stare in [0,1] e non solo in {0,1}: serve al parlante sì/no, che ha un lessico graduato. Con 0/1 è
il caso del handout.

## Le misure

**1. Il handout, numero per numero** (`prove/handout.js`): **98 verifiche su 98**, con tolleranza di mezza unità
sull'ultima cifra stampata. Tutte le tabelle dei paragrafi 4–7, le tre figure (3: costi, 4: α, 6: prior) nei punti che
si leggono, le diapositive a tre referenti delle pagine 10–13. Le due vie di calcolo (equazioni in log e tabelle passo
per passo) coincidono a 1,1e-16. Due cose del handout che ho trovato e documentato invece di allargare le tolleranze:
- l'esempio (33) moltiplica i valori già arrotondati di (31): 0,59·0,7 = 0,413, mentre il valore esatto è
  0,5882·0,7 = 0,4118;
- a pagina 12 la tabella P_Lit è calcolata con il prior (0,1; 0,4; 0,5), la tabella P_S stampata accanto (e quella di
  pagina 13) solo con (0,1; 0,3; 0,6). Con il primo prior, P_S(glasses|r1) sarebbe 0,235 e non 0,17.

**2. Il parlante della 6.4 rifatto sopra il modello generale** (`prove/parita_parlante.js`): **0 scelte diverse su
500 005 credenze** (α = 1, 2, 3, 4, 6), differenza massima nelle distribuzioni 8,9e-16. Nella 6.4 il costo stava fuori
da α (`α·E[log L0] − costo`), nell'equazione (3) sta dentro: `C = −costo/α` è la stessa funzione. Un pareggio esatto
(p = 0,5, α = 1, «probabilmente sì» contro «probabilmente no») l'arrotondamento lo rompeva al contrario: ora un
pareggio entro 1e-12 va al primo della lista, come di fatto faceva la 6.4.

*Una cosa trovata:* l'ascoltatore dell'equazione (4) sul gioco {vero, falso} capisce «probabilmente sì» come vero al
**97,8 %**, mentre Joi lo dice per credenze fra 0,60 e 0,88. Non è un errore del codice ma del gioco: la (4) suppone un
parlante che *conosce* lo stato. Per le espressioni d'incertezza serve un ascoltatore che inferisca la *credenza* del
parlante (estensione, `ascoltatoreCredenza`): «probabilmente sì» → in media 0,68, al 90 % fra 0,31 e 0,96. È questo che
Joi usa quando spiega le proprie risposte.

**3. Successo comunicativo** (`prove/comunicazione.js`, protocollo scritto prima di far girare la prova): 20 000 giochi
di riferimento casuali per configurazione (2–4 stati, 2–5 messaggi, seme 2026), prior piatto, costi 0, successo
calcolato esatto. Una sola correzione dopo la prima partenza, prima di vedere qualunque numero: le coppie impossibili
(4 stati con 2 messaggi non hanno 4 colonne diverse) facevano girare il ripescaggio per sempre.

| | α = 1 | α = 4 |
|---|---|---|
| parlante S1 → ascoltatore L0 | 63,6 % | 70,0 % |
| parlante S1 → ascoltatore L1 | **75,6 %** (+12,0 ± 0,05; mai peggio) | **85,7 %** (+15,7; mai peggio) |
| parlante letterale → L0 | 59,9 % | 59,9 % |
| parlante letterale → L1 | 69,9 % (+10,0; peggio nello 0,03 % dei giochi) | 69,8 % (peggio nello 0,28 %) |

L'ipotesi dichiarata (H1, con il parlante S1 l'ascoltatore L1 riesce di più) è confermata. La seconda (H2, con un
parlante letterale) era lasciata aperta: L1 vince anche lì, perché a parità di verità preferisce il referente con meno
modi di essere descritto, che è anche il più probabile per un parlante letterale.
**Limite:** è coerenza interna su giochi sintetici, **non una validazione contro persone**. I dati umani di Frank &
Goodman 2012 non sono disponibili qui; senza di essi α resta 1 come nel handout (e 3 nel parlante sì/no, il valore
della 6.4), non tarato.

**4. Le scale e le frasi** (`prove/scale.js`, attese scritte prima): **51 su 51**. Per ogni scala la parola debole si
capisce come «non la più forte» (Horn 1972), le frasi arrivano alla parola giusta («se dico spesso intendo sempre?» è
una domanda su «spesso»), undici frasi che non sono di Joi654 passano al resto di Joi, i gusti hanno il grado giusto e
«non mi piace il calcio» non viene ricordato come un gusto.

**5. La pagina vera in Chromium** (`prove/pagina_joi.js`, su 6.5.3 e 6.5.4): carica in 31 s, nessun errore di pagina.
Le risposte sul mondo sono **identiche in 15 domande su 15** (testo, credenza ed enunciato) e nelle altre lingue in 4
su 4. Il gioco delle facce va dall'inizio alla fine, «mostrami i calcoli» dà le tabelle, «perché hai detto sì?» e
«quanto eri sicura?» spiegano l'ultima risposta vera, «quanto mi piace la pizza?» risponde dal grado ricordato. La
riga «la pragmatica» è nel pannello di diagnostica, `rsa654` nel salvataggio.

## Che cosa fa Joi con l'RSA

- **Risponde sì/no** con le stesse scelte della 6.4, ora dentro un gioco RSA vero, e sa dire perché («perché hai detto
  probabilmente?», «quanto eri sicura?»).
- **Capisce le implicature scalari** su cinque scale con semantica a limite inferiore (quantità, frequenza, certezza,
  giudizio, gradimento), nel caso semplificato del handout (prior piatto, costi 0, α = 1): «cosa vuol dire alcuni?» →
  alla lettera tre casi, di solito «pochi» (63 %).
- **Ricorda quanto ti piace una cosa**: «mi piace X», «mi piace molto X», «adoro X» vengono letti con L1 sul gradimento
  («mi piace» → «abbastanza» 55 %, non «moltissimo» 15 %). Il turno resta al dialogo della 6.4, che risponde come prima.
- **Il gioco delle facce** («giochiamo alle facce»): la prima scena è la figura 1 del handout, poi scene generate che
  hanno sempre un'implicatura (quella delle pagine 10–13 con prior piatto è simmetrica e non ne ha). Joi ascolta (L1) e
  parla (S1) a turno; «alfa 4», «il cappello costa 6», «prior 0,3 0,7» cambiano il gioco come nei paragrafi 5–7.

## Cose da sapere per chi tocca la pagina

- In JavaScript `\b` non conosce le lettere accentate: `s[iì]\b` non scatta mai su «sì». `rsa65.js` usa un confine
  proprio (`FINE`).
- La pagina manda i messaggi che sembrano di un'altra lingua a `sendForeignMessage`, che non passa per la catena
  italiana: «adoro la pizza» è riconosciuto come spagnolo, e durante il gioco anche «no» può esserlo. Per questo c'è un
  ancoraggio anche lì.
- Due cose che fanno la 6.5.3 e la 6.5.4 allo stesso modo, quindi non introdotte qui: «ciao, come ti chiami?» riceve
  «Non ne sono sicura. Direi di sì» dal motore del mondo, e «adoro la pizza» riceve la risposta in spagnolo.
