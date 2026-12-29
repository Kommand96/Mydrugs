# Joi 6.9.4 — risposte a tema, promemoria puntuali, niente vg

Parte dalla 6.9.2 con gli stessi collegamenti della 6.9.3 (`moduli693`). Licenza GPL-3.0. Tutto resta nel browser.

## Che cosa cambia
1. **vg non c'è più nella pagina.** Le frasi con le varianti sono semplici liste (`cpp/varianti.hpp`), il legame fra ricordi nel sonno è un cammino minimo sul grafo dei ricordi (`cpp/sonno.hpp`). Il codice con vg resta in `moduli693`.
2. **Promemoria mai in anticipo.** «Tra 20 minuti» si conta dal minuto successivo se quello in corso è già cominciato (`Prospettiva::resto`): arriva da 0 a 59 secondi dopo, mai prima.
3. **Altre frasi fisse** (`dati/fisse694.txt`): 80 per lingua nel modulo della relazione. Crisi, salute, minorenni, dipendenza, intimo, lascio_partner e ric_scorda sono identiche a prima. Quando un mazzo di frasi ricomincia, l'ultima detta non può uscire subito.
4. **Risposte a tema.** Prima, quando nessun modulo sapeva rispondere, parlava la banca di frasi della 6.5.5: battute di altre persone («lavoro in un ristorante», «mia sorella…»). Ora:
   - una rete (832 numeri che la pagina calcola già → 256 → 106 argomenti, più una correzione sulle parole) legge ogni frase del messaggio e dice **di che cosa parla** e **che cosa si chiede a Joi**;
   - la risposta si compone con frasi scritte a mano in sette lingue (`dati/frasi_a.txt`, `frasi_b.txt` e i nodi della 7.0 elencati in `casi_vecchi.txt`): una reazione all'argomento, una risposta sincera alla domanda («sono un programma»), una domanda per continuare;
   - della banca restano solo le frasi che stanno in piedi da sole (`strumenti/banca694.py`): circa 23–24 mila su 80 mila per lingua, di cui 10,7 mila sono le risposte alle frasi offensive, non toccate. Testi e vettori delle altre sono tolti davvero: la pagina pesa 108 MB in meno.

## Quando parla
Solo al posto di: banca, risposte di ripiego, «me lo segno», enciclopedia o «direi di no» quando la domanda è rivolta a Joi, e ascolto/gioia/interesse quando non c'è segno di disagio e l'argomento è chiaro. Mai sopra crisi, salute, relazione, ricordi, promemoria, comandi, conti, giochi, o un ascolto già cominciato.

## File
- `cpp/` moduli in C++ (nuovo: `risposte.hpp`; cambiati: `varianti.hpp`, `sonno.hpp`, `prospettiva.hpp`, `api.cpp`; gli altri come nella 6.9.3) · `js/risposte694.js` il collegamento con la pagina
- `strumenti/` `dati694.py` → `vettori694.py` → `addestra694.py` → `esporta694.py`; `maschere694.py` (banca e frasi fisse); `compila.sh`; `pagina694.py`
- `dati/` testi, esempi, etichette di sviluppo, rete e moduli compilati · `prove/` scene e conversazioni · `PROTOCOLLO.md`

## Dati
Etichette deboli (`regole694.py`) su Persona-Chat, Conversation Chronicles, SODA (le raccolte della 6.5.5, con le loro licenze) e domande della prova dell'enciclopedia; 1.039 esempi scritti a mano. Le altre sei lingue sono traduzioni locali.

