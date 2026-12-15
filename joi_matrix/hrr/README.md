# Memoria associativa HRR di Joi 6.5 (`hrr/`)

La memoria di Joi distribuita nei «neuroni» di tracce olografiche (Holographic Reduced Representations, Plate 1995), scritta
con un filtro di Kalman a covarianza piena e letta con l'inferenza bayesiana. Codice C (`joi_hrr.c`, GPL-3.0) compilato in
WebAssembly (`wasm/joi_hrr.js`, un solo file con il wasm incluso); la logica della pagina è in `../joi65/memoria65.js`.

## Come funziona

- **Simboli e fatti.** Ogni simbolo è un vettore di 1024 componenti con spettro di modulo 1 a ogni frequenza (inverso esatto
  per lo slegamento), generato dal suo seme a 64 bit. Un fatto (soggetto, relazione, oggetto) è h = s ⊛ r ⊛ o (convoluzione
  circolare). La memoria registra l'ampiezza y = ⟨T, h⟩: +1 vero, −1 falso, 0 non più vero.
- **Scrittura: filtro di Kalman completo (livello 3).** La traccia attiva è gaussiana, T ~ N(m, Λ⁻¹), Λ = αI + G/r. Ogni
  osservazione è un passo di Kalman esatto con covarianza 1024 × 1024 in forma d'informazione: aggiornamento di rango 1 del
  fattore di Cholesky di Λ (stabile) e media m = Λ⁻¹b/r. Una correzione toglie l'osservazione vecchia in modo esatto, con un
  aggiornamento di Cholesky al ribasso.
- **Neurogenesi.** Quando il rumore di lettura di un fatto mai scritto, ‖m‖²/1024, supera 0,03 (circa 36 fatti), la traccia
  si chiude: ne resta la media, 1024 numeri, e la sua lettura resta quella del Kalman. Poi se ne apre una nuova.
- **Lettura bayesiana.**
  - Livello 1: lo slegamento in frequenza (una FFT) dà l'ampiezza di ogni candidato in una traccia.
  - Modello delle letture:
    - fatto registrato: a ~ N(κy, v), con κ = 1/(1+αr) e v = 0,002;
    - fatto assente: a ~ N(0, ‖m‖²/1024).
  - Livello 2, fra le tracce: un filtro di Kalman 1-D lungo la sequenza delle tracce segue il valore di un fatto nel tempo.
    Per gli episodi, il rapporto di verosimiglianza dà la probabilità a posteriori che una parola sia stata detta in quel turno.
- **Sonno.** Sulla traccia attiva:
  1. oblio ×0,98;
  2. scelta del rumore r per evidenza marginale fra 0,02, 0,05, 0,1 e 0,25;
  3. nuova fattorizzazione di Cholesky esatta, che azzera la deriva degli aggiornamenti in linea.
- **Nella pagina.**
  - A ogni turno vengono scritti l'episodio (le parole di contenuto del messaggio) e i fatti raccontati, cioè quelli della
    memoria relazionale e del dialogo della 6.4. Alla nascita vengono scritti i dati di Joi su di sé.
  - Il Brain riceve come termine a lungo termine (prima `Wassoc`, mai scritto: valeva sempre zero) lo stato che aveva negli
    episodi richiamati dal messaggio.
  - Domande: «cosa mi piace?», «cosa non mi piace?», «dove vivo/lavoro?», «cosa ricordi di me?», «cosa sai di te?»,
    «abbiamo parlato di …?», «cosa ti ho detto di …?», «com'è fatta la tua memoria?».

## Misure (tutte rifacibili)

| file | cosa |
|---|---|
| `prova_riferimento.py` → `prova_riferimento.json` | C contro un riferimento numpy (float64) indipendente: legame 3e-8; media del Kalman su 900 fatti 3e-5; varianza 6e-7 relativo; rimozione esatta di 100 osservazioni 4e-5; evidenze marginali uguali a 0,01 su 1048; deriva della fattorizzazione in linea 5e-5 |
| `tempi_wasm.js` → `tempi_wasm.json` | WebAssembly in node: scrittura 1,4 ms (p95 2,0); slegamento 0,04 ms; 1000 candidati 7,4 ms; sonno con 3 evidenze 0,48 s |
| `kalman_prova.c` → `kalman_prova.jsonl` | Kalman denso d = 1024: rango 1 0,9 ms (WASM f32); osservazione completa (Cholesky) 133 ms f32, 260 ms f64 |
| `taratura_letture.py`, `taratura_varianze.py` | taratura (semi 1-3): varianza delle letture per carico e r. Il residuo dei fatti registrati è il restringimento noto 1/(1+r) più un rumore di circa 0,0005 |
| `valuta_memoria.js` → `taratura_memoria_A.jsonl` | taratura su frasi vere (Common Voice 21.0 it, CC0, righe pari), griglia di chiusura e priore per Kalman ed hebbiana |
| `valuta_memoria.js` → `prova_cieca_memoria_B.jsonl`, `riassunto_prova_cieca_B.json` | **prova cieca** (righe dispari, semi 11-13, parametri fissati prima) |

Prova cieca (insieme B, medie su 3 semi):

| | turni | tracce | precisione episodi | richiamo | «ne abbiamo parlato?» parola detta / mai detta | fatti con correzioni | Brier |
|---|---|---|---|---|---|---|---|
| **Kalman completo** | 300 | 49 | **0,998** | **1,000** | **100% / 100%** | **100%** | 0,00000 |
| HRR hebbiana (sua config. migliore) | 300 | 53 | 0,937 | 0,980 | 98,2% / 98,0% | 100% | 0,00022 |
| traccia unica (niente neurogenesi) | 300 | 1 | 0 | 0 | 0% / 100% | 52% | 0,00343 |
| **Kalman completo** | 1000 | 161 | **0,995** | **1,000** | **100% / 100%** | **100%** | 0,00001 |
| HRR hebbiana | 1000 | 171 | 0,882 | 0,970 | 97,8% / 84,7% | 99,1% | 0,00016 |
| traccia unica | 1000 | 1 | 0 | 0 | 0% / 100% | 19% | 0,00146 |

Costi nella pagina: 9 ms per turno (circa 8 osservazioni); 13 ms per parola cercata con 1000 turni (161 tracce); 4 KB per
traccia chiusa; 8 MB per la traccia attiva (fattore di Cholesky e G).

Limiti, detti chiaramente:
- Un fatto mai scritto si legge con lo stesso rumore dell'HRR classica, ‖m‖²/D: il Kalman non lo migliora. Per evitare falsi
  ricordi le tracce si tengono poco cariche, circa 36 fatti, lontano dai circa 1000 che il Kalman saprebbe tenere esatti.
- La pesatura per frequenza (Wiener) peggiora le letture con simboli unitari (misurato): non è usata.
- Le probabilità sono tarate sull'insieme A e verificate sull'insieme B (ECE ≤ 0,0004), ma su questi dati quasi tutte valgono
  circa 0 o 1. La taratura nei casi davvero incerti è poco messa alla prova.
- Le parole si confrontano con una radice grezza (si tolgono le vocali finali): «cane» = «cani», ma anche «caso» = «casa».
- Il testo mostrato quando Joi ricorda un episodio viene dal registro dei turni (prime 100 lettere), non dalle tracce: le
  tracce sanno *se e quando* una parola è stata detta, la frase intera no.

## Ricostruire

```bash
./compila_wasm_hrr.sh                        # wasm/joi_hrr.js (Emscripten)
gcc -O3 -shared -fPIC joi_hrr.c -o libhrr.so -lm
python prova_riferimento.py ./libhrr.so      # contro numpy
node tempi_wasm.js
node valuta_memoria.js cv_it.txt B 11 1000 kalman 0.03 0.002   # cv_it.txt: il corpus Common Voice incluso in Joi 6.4
```
