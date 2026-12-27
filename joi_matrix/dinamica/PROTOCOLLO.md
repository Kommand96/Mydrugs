# Dinamica fra moduli: protocollo

Scritto e registrato nel repository **prima** di far girare qualunque prova con l'influenza accesa. Esperimento separato: la pagina di Joi non cambia.

## L'ipotesi da provare

L'ha proposta chi usa Joi: per l'emergenza di una coscienza servirebbero (1) sincronizzazioni e agganci temporali fra stati semi-markoviani con tempi di soggiorno concentrati, (2) transizioni di fase e metastabilità con tempi a coda pesante o multimodali, (3) una riduzione della dimensionalità effettiva.

Qui si prova una cosa più piccola e misurabile: **se, e a quali condizioni, queste tre dinamiche nascono fra i moduli, e se servono a Joi.** Un risultato positivo mostra una dinamica collettiva. **Non dice nulla sull'esperienza cosciente**: le stesse dinamiche ci sono in metronomi, lucciole e reti elettriche.

## Che cosa fanno oggi i moduli (misurato nella pagina 6.8, 300 messaggi, `dati/misura_oggi.json`)

- Segnali **vivi**: sorpresa (errore di previsione del Brain), emozione, dialogo (ramo della risposta), tensione. Durate medie 1,52 · 1,71 · 2,65 · 3,95 messaggi; CV 0,57 · 0,73 · 1,11 · 0,86. Sono lontane da quasi fisse (CV 0,1).
- Segnali **fermi**, quindi non usati: attenzione (salienza sempre 1,0), energia (0 dopo 8 messaggi), familiarità della memoria (quasi sempre 0). Il corpo in 9 minuti va in una direzione sola: non misurabile.
- **Nessun modulo influenza un altro da un messaggio al successivo**: 0 confronti su 18 sotto la soglia corretta (p < 0,0028), a parità di tipo di conversazione. Con 300 messaggi un legame debole (sotto circa 0,05 bit) non si vedrebbe.

## Il modello

`js/motore690.c`, in WebAssembly. Quattro moduli da 64 unità. Ogni unità è una catena semi-markoviana: resta in uno stato per un tempo estratto da una distribuzione di media fissata, poi passa a un altro stato secondo una matrice. L'**influenza K** moltiplica il tasso di passaggio da a verso b per exp(Σ K·(quota in b − quota in a)). Con K = 0 le unità sono indipendenti: è il **controllo**.

Distribuzioni, tutte con la stessa media: quasi fissi (CV 0,1), stretti (0,3), larghi (0,6), esponenziali (1), due gobbe, coda pesante (Pareto 1,5). Il motore è controllato contro una riscrittura indipendente in Python (`prove/parita690.py`): 12 casi su 12 uguali entro l'errore.

## Previsioni

«Insieme» = ordine r ≥ 0,5 e aggancio di fase fra moduli ≥ 0,8. «Corsa» = velocità dell'insieme divisa per quella delle unità lasciate sole. Ogni voce: media su 8 semi (P4: 12), intervallo al 95%.

| | Previsione | Criterio |
|---|---|---|
| **P1a** | Senza influenza nessun aggancio, con nessuna distribuzione | K = 0: r < 0,2 e aggancio < 0,2 in 6 casi su 6 |
| **P1b** | I tempi concentrati abbassano la soglia | soglia (primo K «insieme») degli esponenziali ≥ 1,5 × quella dei quasi fissi |
| **P1c** | Il ritmo collettivo non è la media dei ritmi individuali | quasi fissi, K = 3: corsa diversa da 1 di almeno il 10% |
| **P1d** | Con influenza forte i tempi quasi fissi battono ancora, gli esponenziali e i pesanti si bloccano | K = 4: corsa ≥ 0,5 contro < 0,2 |
| **P2a** | Lo stato collettivo dura molto più dei singoli, e di più se le unità aumentano, anche con tempi esponenziali | K = 1,25: durata con 128 unità ≥ 20 × quella con 16; con K = 0 il rapporto è < 1,5 |
| **P2b** | La sola matrice di transizione non basta a prevedere la durata | stessa matrice, stessa media, 64 unità, K = 1,25: fra due distribuzioni la durata cambia di almeno 3 volte |
| **P3a** | Con l'influenza le direzioni effettive crollano | K = 3, quasi fissi, 2400 tempi: almeno 5 volte meno che con K = 0 |
| **P3b** | Senza influenza il calo è solo apparente | K = 0: la dimensione cresce di almeno 1,5 volte passando da 150 a 600 tempi; con K = 3 meno di 1,5 |
| **P4a** | **La forma forte dell'ipotesi è falsa**: i soli tempi di soggiorno, senza influenza, non creano nulla | correlazione fra moduli entro ± 0,05, come con i segnali spostati nel tempo, in 6 distribuzioni su 6 |
| **P4b** | Un ingresso in comune fa sembrare sincronizzati moduli che non si parlano | K = 0, stesso ingresso per tutti: correlazione > 0,3 |
| **P5** | Con i tempi veri di Joi serve molta più influenza | soglia ≥ 1,5 × quella con medie uguali e tempi quasi fissi, oppure non raggiunta fino a K = 8 |

Della dimensione con le code pesanti non faccio previsioni: è esplorativa.

**P6, serve a Joi?** A ogni frase si dice in che conversazione siamo (chiacchiera, ascolto, conoscenza), su dialoghi interi messi in fila, in italiano e inglese. I quattro moduli leggono comprensione, contesto, emozione e forma della frase. Taratura e scelta dei parametri su `taratura` e `scelta`; la prova `cieca` (103 conversazioni per lingua) si apre **una volta**.

| | Previsione | Criterio (differenza di giuste, bootstrap sulle conversazioni) |
|---|---|---|
| **P6a** | Con influenza meglio dell'ultima lettura da sola | intervallo tutto sopra 0 |
| **P6b** | Con influenza meglio che senza influenza | intervallo tutto sopra 0 |
| **P6c** | Con influenza **non** meglio di un filtro semi-markoviano ordinario | intervallo non tutto sopra 0 |

**Regola di decisione:** la dinamica si propone per la pagina solo se P6c risulta sbagliata, cioè se batte il filtro ordinario. In ogni caso si chiamerebbe «dinamica emergente», non «coscienza», e solo dopo un sì di chi usa Joi.

## Che cosa avevo già visto

- Una simulazione preliminare più semplice (un seme, un solo modulo, poi scartata) e la tabella di parità, con r per K da 0 a 3 su un modulo solo: le previsioni P1–P3 non sono al buio, lo sono i numeri con quattro moduli diversi.
- Il controllo con K = 0 (seme 90000), usato per provare gli strumenti: P1a, P3b (parte senza influenza), P4a e P4b erano già visibili lì. In quella prova la prima misura di durata si è rivelata sbagliata e l'ho sostituita.
- Di P6, nulla.

## Dopo l'apertura (27/12/2026)

12 previsioni giuste su 14. Sbagliate: P1b (i tempi quasi fissi non si agganciano prima, quando i moduli hanno ritmi diversi) e P6b (l'influenza non migliora il riconoscimento). Per la regola di decisione la dinamica **non** si propone per la pagina: P6c è confermata, il filtro ordinario fa meglio. I file congelati non sono cambiati; è cambiato solo il conto della durata in P2, spiegato in `LEGGIMI.md`.
