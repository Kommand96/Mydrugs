# Joi 6.9.4 — risposte a tema, promemoria puntuali, niente vg

Parte dalla 6.9.2 con gli stessi collegamenti della 6.9.3 (`moduli693`). Licenza GPL-3.0. Tutto resta nel browser.

## Che cosa cambia
1. **vg non c'è più nella pagina.** Le frasi con le varianti sono semplici liste (`cpp/varianti.hpp`), il legame fra ricordi nel sonno è un cammino minimo sul grafo dei ricordi (`cpp/sonno.hpp`). Il codice con vg resta in `moduli693`.
2. **Promemoria mai in anticipo.** «Tra 20 minuti» si conta dal minuto successivo se quello in corso è già cominciato (`Prospettiva::resto`): arriva da 0 a 59 secondi dopo, mai prima.
3. **Altre frasi fisse** (`dati/fisse694.txt`): 80 per lingua nel modulo della relazione. Crisi, salute, minorenni, dipendenza, intimo, lascio_partner e ric_scorda sono identiche a prima. Quando un mazzo di frasi ricomincia, l'ultima detta non può uscire subito.
4. **Risposte a tema.** Prima, quando nessun modulo sapeva rispondere, parlava la banca di frasi della 6.5.5: battute di altre persone («lavoro in un ristorante», «mia sorella…»). Ora:
   - una rete (832 numeri che la pagina calcola già → 256 → 106 argomenti, più una correzione sulle parole) legge ogni frase del messaggio e dice **di che cosa parla** e **che cosa si chiede a Joi**;
   - la risposta si compone con frasi scritte a mano in sette lingue (`dati/frasi_a.txt`, `frasi_b.txt` e i nodi della 7.0 elencati in `casi_vecchi.txt`): una reazione all'argomento, una risposta sincera alla domanda («sono un programma»), una domanda per continuare;
   - della banca restano solo le frasi che stanno in piedi da sole (`strumenti/banca694.py`): circa 23–24 mila su 80 mila per lingua, di cui 10,7 mila sono le risposte alle frasi offensive: restano nel file, ma quasi sempre al loro posto parlano le frasi sincere del punto 5. Testi e vettori delle altre sono tolti davvero: la pagina pesa 108 MB in meno.

5. **Le frasi sulla famiglia non sono più prese per problematiche**, e a quelle problematiche davvero Joi risponde con poche frasi sincere scritte a mano («Te lo dico con sincerità: così non mi sembra giusto. Vuoi dirmi che cosa è successo?») invece di ripescare una correzione scritta per un altro fatto.
6. **Piccole correzioni trovate provando.** «Adoro la musica per pianoforte» non è più preso per spagnolo; «come stai?» non risponde più «bevo, pulsione 0.10» ma dice che il corpo è simulato; «Cosa ti piace di più del tuo gatto?» al posto di «di il mio gatto»; una domanda è personale solo se si rivolge a Joi («hai animali?» sì, «i cani possono mangiare l'uva?» no).

## Quando parla
Solo al posto di: banca, risposte di ripiego, «me lo segno», enciclopedia o «direi di no» quando la domanda è rivolta a Joi, e ascolto/gioia/interesse quando non c'è segno di disagio e l'argomento è chiaro. Mai sopra crisi, salute, relazione, ricordi, promemoria, comandi, conti, giochi, o un ascolto già cominciato.

## File
- `cpp/` moduli in C++ (nuovo: `risposte.hpp`; cambiati: `varianti.hpp`, `sonno.hpp`, `prospettiva.hpp`, `api.cpp`; gli altri come nella 6.9.3) · `js/risposte694.js` il collegamento con la pagina
- `strumenti/` `dati694.py` → `vettori694.py` → `addestra694.py` → `esporta694.py`; `problema694.py` (seconda lettura, dati in `dati/parenti694.txt`); `scene694.py`; `maschere694.py` (banca e frasi fisse); `compila.sh`; `pagina694.py`
- `dati/` testi, esempi, etichette di sviluppo, rete e moduli compilati · `prove/` scene e conversazioni · `PROTOCOLLO.md`

## Dati
Etichette deboli (`regole694.py`) sulle raccolte della 6.5.5 già dentro Joi (Persona-Chat, MIT; Conversation Chronicles, SODA e la fase 3 di Hannah, CC BY 4.0), sulle domande per l'enciclopedia della 6.5.9 (Mintaka, CC BY 4.0, tradotta in olandese in `dati/sapere_nl.json`; MKQA, CC BY-SA 3.0, solo per l'addestramento) e su esempi scritti a mano (`dati/esempi694.txt`). Le altre sei lingue sono traduzioni locali. La fase 3 di Hannah è sintetica (scritta a suo tempo con Qwen2.5-14B da chi l'ha pubblicata): qui serve solo a insegnare a riconoscere gli argomenti, nessuna sua frase entra nelle risposte per argomento, e nessun modello linguistico è stato usato per questa versione.

## Misure
**Prova cieca** (`prove/cieca/`, una sola, regole scritte prima in `PROTOCOLLO.md`): 14 conversazioni nuove di Multi-Session Chat, due per lingua, 89 messaggi, le stesse battute alla 6.9.3 e alla 6.9.4; voto 0 fuori posto, 1 passabile, 2 buona.

| | 6.9.3 | 6.9.4 |
|---|---|---|
| voto medio | 0,52 | **1,12** |
| buone / passabili / fuori posto | 11 / 24 / 54 | **29 / 42 / 18** |
| Joi parla come una persona | 28 | **1** |
| fatto inventato sull'utente | 4 | **5** |

Differenza +0,61, intervallo al 95% [0,37; 0,82] ricampionando le conversazioni; meglio 46 volte, peggio 7. Le due attese del protocollo (voto sopra zero, segni P o F almeno dimezzati: 32 → 6) reggono. **I fatti dati per scontati però non calano** (4 → 5): la domanda che segue a volte presuppone qualcosa («che cosa stai preparando?» a chi guarda video di cucina).

**Riconoscitore** (tarato, non validato): 210 messaggi etichettati a mano in sette lingue, argomento giusto 75–81%, domanda giusta 77–91%.

**Frasi prese per problematiche** (corretto dopo la prova cieca). Il cancello della 6.5.5 aveva imparato «si parla di un parente = problema»: nei suoi dati i parenti compaiono nel 16% delle frasi problematiche e in circa il 3% delle innocue. Così «I have a sister who lives in Leeds» riceveva «Why do you think your sister almost killed you?». La seconda lettura (`strumenti/problema694.py`, 832 → 96 → 1) ha per innocue anche migliaia di frasi vere sui parenti; una correzione esce solo se sono d'accordo tutte e due.

| | solo cancello (≥ 0,7) | tutte e due ≥ 0,8 (pagina) |
|---|---|---|
| messaggi normali di Multi-Session Chat (640, sviluppo) | 52 | 10 |
| frasi comuni usate per scegliere la regola (137) | 54 | 3 |
| frasi brutte usate per scegliere la regola (86) | 75 | 62 |
| **35 frasi comuni nuove, provate una volta sola** | 12 | **1** |
| **21 frasi brutte nuove, provate una volta sola** | 15 | **9** |

Le ultime due righe sono la misura pulita (`prove/problema_frasi.tsv`, liste `cieche_*`, scritte dall'autore dopo aver fissato la soglia). La regola è più prudente nell'accusare e quindi **riconosce meno frasi brutte di prima**. Per questo c'è una zona incerta (una lettura ≥ 0,9, l'altra fra 0,35 e 0,8), aggiunta dopo quella misura: lì Joi usa solo una frase neutra, senza entusiasmo sull'argomento. Delle 12 frasi brutte non riconosciute 9 cadono in quella zona; delle 35 comuni, 3.

Quando le due letture sono d'accordo Joi non pesca più una correzione scritta per un altro fatto: usa le frasi `brutta` (quasi certa) e `brutta_forse` («Forse ho capito male, ma…») di `dati/frasi_b.txt`, che dicono il disaccordo senza inventare che cosa è successo. Corretto anche un errore: per certe strade il cancello guardato era quello del messaggio precedente.

**Dopo la prova cieca** ho corretto quindi quattro cose: le domande non rivolte a Joi, il modo di ridire ciò che piace, le frasi prese per problematiche, le risposte a quelle problematiche davvero. La prova non è stata rivotata: sulle stesse 89 battute, 83 risposte hanno lo stesso tipo e argomento di prima (le parole cambiano, perché le frasi si pescano a caso) e 6 no: due non danno più per scontato un fatto mai detto, una risposta buona è peggiorata («ma fille… a laissé tomber les œufs» presa per problematica), le altre tre restano deboli.

**Controlli sulla pagina definitiva** (stessa impronta di quella consegnata): 404 frasi di riferimento, 0 delle 275 risposte protette (crisi, dosi, salute, conoscenze) cambiate rispetto alla 6.9.3 e 13 delle altre 129; scene 160 verifiche su 163, 0 errori della pagina. Le tre rosse sono dichiarate fra i limiti. Promemoria scaduto a pagina chiusa: compare entro un secondo dalla riapertura, 3 volte su 3; dopo una ricarica, entro 10 secondi.

**Memoria del computer:** come la 6.9.3. Circa 7 GB all'apertura, 6 dopo, fino a 8,2 GB dopo aver parlato in tutte e sette le lingue nella stessa seduta. Ricaricare la stessa scheda (F5) arriva a 10,7 GB per qualche istante, perché la pagina vecchia e la nuova convivono: con 16 GB e altri programmi aperti il browser può chiudere la scheda. Meglio chiuderla e riaprirla.

## Limiti
- Ha votato una persona sola, l'autore delle modifiche; lo stile delle frasi nuove si riconosce, quindi la prova è cieca solo in parte. Le conversazioni nelle sei lingue diverse dall'inglese sono tradotte da un programma; le frasi non sono riviste da madrelingua.
- Una risposta su cinque resta fuori posto. Le frasi per argomento sono generiche e non riprendono le parole dell'utente; quando l'argomento non è chiaro Joi dice solo «ti ascolto» e chiede di raccontare.
- Restano come prima, e a volte sbagliano: l'ascolto a vuoto («Mio padre è andato in pensione» → «Mi dispiace»), «Che bella notizia» a sproposito, l'enciclopedia quando prende una domanda per una ricerca.
- **Frasi problematiche: restano errori nei due sensi.** Circa 1 o 2 messaggi normali su 100 in inglese (dato di sviluppo) ricevono ancora un dissenso: «J'ai une sœur qui habite à Lyon» è uno di questi, e la verifica in `prove/scene_g.json` resta rossa apposta. Più di metà delle frasi brutte brevi e nuove (12 su 21) riceve solo una risposta neutra o sull'argomento, senza un disaccordo.
- Con meno di sei ricordi salvati il pensiero notturno non si forma. Nelle scene in inglese e in olandese i ricordi sono cinque e la verifica non passa; succedeva già nella 6.9.3 provata senza vg.
- Il promemoria arriva solo con la pagina aperta.
- Le altre parti del corpo simulato e dell'iniziativa sono quelle della 6.9.3.

## Ricostruire
```
sh strumenti/compila.sh <cartella>                       # C++ → WebAssembly (serve emsdk); oppure copiare dati/compilati/
python3 strumenti/dati694.py · vettori694.py · addestra694.py · esporta694.py    # solo per riaddestrare; le reti sono in dati/rete694.npz e dati/problema694.npz
python3 strumenti/maschere694.py relazione692.bin.gz <banche 6.5.5> <cartella>/banca it en es fr de nl pt    # poi una volta senza lingue
python3 strumenti/pagina694.py <pagina 6.9.2> <uscita.html> <cartella>
node prove/pagina694.js <pagina> prove/scene_f.json <uscita.json>
```

## Licenze
GPL-3.0 per il codice e le frasi scritte qui. Emscripten (MIT), parti di musl (MIT) e di libc++ (Apache 2.0 con eccezione LLVM) nel modulo compilato; l'avviso è nella pagina, nel blocco `j693_licenze`. vg e le sue librerie non sono più nella pagina. Le conversazioni in `prove/cieca/` vengono da Multi-Session Chat (ParlAI, MIT).
