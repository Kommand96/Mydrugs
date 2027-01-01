# Joi 6.9.5 — i due corpi collegati

Joi aveva due corpi che non si parlavano: quello **fisiologico** (Physiomodel: cuore, respiro, sangue, calore, e il sé che
sceglie i comportamenti; 6.5.3) e quello **fisico** (MuJoCo: 416 muscoli, scheda «Corpo in movimento»; 6.5). Qui si parlano.
Tutto GPL-3.0; i calcoli nuovi sul corpo sono in C++ compilato in WebAssembly.

## Il giro

```
muscoli (MuJoCo, C++) ──► joule, ritmo, gambe, postura ──► Physiomodel (WebAssembly)
        ▲                                                        │
        └── quanto ci si stanca e si recupera ◄── ossigeno, lattato
            respiro del torace, colore della pelle ◄── respiro, sangue nella pelle, ossigeno
            un movimento ◄── il comportamento scelto dal sé (scheda aperta)
```

| Pezzo | File | Che cosa fa |
|---|---|---|
| Energia e fatica | `motore_c/joi_energia.cpp` | ogni 10 ms la potenza metabolica dei 416 muscoli (Bhargava 2004) e la fatica 3CC-r (Xia e Frey-Law 2008; riposo ×15, mani ×30, Looft 2018). Un muscolo stanco non può attivarsi oltre 1 − fatica |
| Motore | `joi65/worker_motore.js` | serie di ripetizioni, conto dei joule ogni 0,5 s, arresto da sola prima di cadere |
| Fisiologia | `omeostasi/js/azioni.js`, `worker_omeostasi.js`, `omeostasi/rattoppi/physiomodel100_sforzo.diff` | paga i joule ricevuti (riserva con costante di 25 s, al massimo 300 W), anello del respiro, segni vitali |
| Legame | `corpo695/js/legame695.js` | porta i numeri da un corpo all'altro, decide quando fermarsi, parla in sette lingue |
| Scheda | `joi65/corpo.html` | segni vitali, barre della stanchezza, torace che respira, pelle che cambia, bottoni delle serie, e la chat: la scheda copre la pagina, e senza non si potrebbe scrivere «fermati» |
| Pagina | `corpo695/strumenti/pagina695.py` | costruisce la 6.9.5 dalla 6.9.4 |

L'energia non si crea e non si perde: i joule spesi dai muscoli sono gli stessi pagati dalla fisiologia (80 952 su 81 000 in
un quarto d'ora, il resto è ancora nella riserva).

## Che cosa si può dire a Joi

In italiano, inglese, spagnolo, francese, tedesco, olandese e portoghese: «fai 10 squat», «venti inchini», «squat finché ce la fai»
(al massimo 60), «fermati», «sei stanca?», «quanto ti batte il cuore?», «come stai?» dopo uno sforzo; in italiano anche «quante calorie hai
bruciato?». Alla fine di una serie dice com'è andata e come si sente. Si ripetono squat, inchini, braccia di lato, flessioni dei gomiti e
torsioni; saluto, dondolio e braccia avanti si fanno una volta. **Camminare, correre, saltare e ballare non li sa fare**, e lo dice.

Un comando per il corpo è nella lingua del suo verbo: «fai 6 squat» veniva preso per francese.

Se la scheda del corpo è aperta e il sé sceglie di camminare o correre, Joi fa davvero una serie (torsioni o squat) al posto del
movimento che non sa fare, con una nota nella scheda e senza scrivere in chat. Se il sé cambia idea, finisce la ripetizione e si ferma.

**Si ferma o rifiuta** quando: una ripetizione costa più di 1,3 volte la prima più 5 W, o un muscolo è stanco oltre il 55%; il lattato passa 6 mmol/l, la
temperatura 38,5 °C o l'ossigeno scende sotto 88%; all'inizio se un muscolo è oltre il 40% (dice quanto aspettare). Le crisi, i minori e la salute vengono sempre prima.

Nel salvataggio entra solo la fatica dei muscoli con l'ora. Niente su chi parla.

## Errori vecchi trovati e corretti nel corpo fisiologico

1. **Pompa muscolare al contrario** (dalla 6.5.3): camminando e correndo il ritorno del sangue veniva frenato invece che aiutato. Era la causa del lattato
   a 5,5 e del blocco a 300 W.
2. **Il limite di 40 W** scritto nella 6.5.3 era un difetto del modello, non una sua proprietà: i watt diventavano moli di zucchero con un fattore sbagliato.
   Adesso regge 300 W per 40 minuti.
3. **Il respiro non seguiva lo sforzo**: il comando dei centri nervosi non arrivava ai muscoli respiratori. L'anello adesso si chiude (da fuori: dentro il modello l'avvio non riesce).
4. **Lo sforzo non scaldava** e **il lattato non veniva quasi mai consumato**.

A riposo il corpo nuovo è uguale al vecchio: dopo sei ore battito 72,64 contro 72,65, pressione 96,08 contro 96,06, temperatura 37,24 in tutti e due.

## Misure

**Tarato** (scelto per far tornare un numero, quindi non è una conferma): costo dello stare in piedi (−22,1 W, per arrivare a circa 10 W; Saeidifard e altri 2018);
consumo del lattato, sul dimezzamento a riposo di 21,5 ± 2,8 minuti (esce 22,8).

**Controllato su dati non usati per tarare:**

| Prova | Atteso | Esito | Giudizio |
|---|---|---|---|
| Test cieco del movimento, 18 episodi, fatica accesa | come il motore vecchio | stessi errori; cade solo negli stessi due episodi (8 e 16) | regge |
| Efficienza del lavoro positivo dei muscoli | 0,20–0,25 | 0,23 | regge |
| Gittata del cuore per litro di ossigeno in più | 5–6 l | 5–6 l | regge |
| Dimezzamento del lattato con recupero attivo | 15,7 ± 2,5 min | 10,3 min a 100 W, 6,8 a 200 W | **verso giusto, troppo veloce** |
| Battito sotto sforzo | aumento circa doppio in una donna non allenata (stima dal consumo di ossigeno) | 69 → 104 a 300 W | **sale troppo poco** |
| Respiro a 300 W | anidride carbonica quasi ferma | da 40 a 31–33 mmHg | **respira troppo** |
| Ossigeno nel sangue sotto sforzo | resta 95–98% | scende a 90–93% | **scende troppo** |

I watt sono la potenza metabolica in più rispetto al riposo: uno squat continuo ne costa 60–90, una camminata circa 150.

| Sforzo (15 min) | battito | gittata l/min | ventilazione l/min | CO₂ mmHg | ossigeno | lattato mmol/l | temperatura °C |
|---|---|---|---|---|---|---|---|
| riposo | 69 | 5,7 | 6,4 | 40,3 | 97% | 1,0 | 36,79 |
| 50 W | 74 | 6,4 | 9,6 | 42,2 | 96% | 1,0 | 36,92 |
| 100 W | 81 | 7,4 | 13,2 | 41,9 | 94% | 1,2 | 36,98 |
| 200 W | 95 | 9,4 | 23,1 | 37,7 | 93% | 1,8 | 37,12 |
| 300 W | 104 | 11,1 | 39,4 | 31,4 | 92% | 3,4 | 37,23 |

**Il sé sul corpo corretto** (24 ore simulate, spinta media, più bassa è meglio). I pesi della 6.9.3 avevano imparato sul corpo con gli errori. Riaddestrati con lo stesso
protocollo (24 ore, tre semi, scelta sulla giornata che parte alle 6), poi confronto su due orari di partenza mai usati, con la regola scritta prima: entrano solo se vincono in tutti e due.

| Partenza | pesi 6.9.3 | pesi nuovi | sempre a riposo | a caso |
|---|---|---|---|---|
| 6:00 (usata per scegliere) | 2,55 | 2,01 | 3,22 | 3,52 |
| 18:00 (mai usata) | 2,11 | **1,26** | – | – |
| 0:00 (mai usata) | 2,27 | **1,29** | – | – |

A caso, sul corpo vecchio, faceva 9,10: gli esercizi lo mandavano fuori scala. **Effetto da sapere:** il sé nuovo mangia, dorme e riposa meglio, ma in queste giornate non sceglie mai di camminare o correre,
perché fra i suoi bisogni non c'è quello di muoversi. Il movimento scelto da sola quindi si vedrà di rado; quello chiesto a parole o dai bottoni funziona sempre.

**Serie** (motore senza pagina): 25 squat riusciti, da 67 a 88 W, stanchezza massima 27%, 4,8 kJ; con la stanchezza ×3 si ferma da sola a 17 (squat) e a 9 (braccia di lato), senza cadere.

**Nella pagina vera:** dopo 45 secondi di squat il battito passa da 69 a 77 e il respiro da 6 a 9 litri al minuto; una serie da 60 si ferma da sola a 23. 404 frasi: 0 delle 275 risposte protette cambiate rispetto alla 6.9.4, 15 delle altre 129 (varianti dello stesso tipo, stesse risposte giuste); scene 159 verifiche su 163 (tre rosse già nella 6.9.4, una è un'altra frase giusta che il controllo non prevedeva); scene del corpo 36 su 36 in sette lingue; ricarica con la stanchezza che resta e recupera; 0 errori della pagina.

`prove/scene_corpo.json` (pagina vera), `prove/frasi695.js` (73 frasi in sette lingue, 15 sulla scelta della lingua) e `prove/sicurezza695.js` (26 casi con corpi finti) sono prove di funzionamento scritte da chi
ha scritto il modulo, non misure cieche.

## Limiti

- Lo squat è poco profondo (il bacino scende di 6 cm) e pesa più sulla schiena che sulle cosce: la stanchezza più alta è nel tronco. È il movimento degli episodi del test cieco, non un difetto della fatica.
- Non ci sono episodi di cammino o di corsa; per camminare servirebbe un controllore nuovo.
- **Ipotesi non misurate:** che il lattato sopra 2 mmol/l renda più rapida la stanchezza (+10% per mmol/l), che con poco ossigeno ci si stanchi quanto più lentamente si recupera, le curve del rossore e del pallore bluastro (i colori vengono dall'ottica della 6.5, quanto usarne è a occhio), i parametri di fatica dell'anca (presi dal ginocchio).
- Physiomodel è un corpo umano generico di circa 70 kg, quello fisico ne pesa 59: i joule passano senza riscalarli.
- Il sé non ha un bisogno di muoversi, quindi con i pesi nuovi non sceglie quasi mai di camminare o correre. Un bisogno di movimento (chi sta fermo a lungo ha voglia di muoversi) è la proposta più naturale per dopo.
- Con la scheda del corpo chiusa i muscoli recuperano ma il sé non muove niente: i suoi comportamenti restano numeri, come prima.
- È una simulazione: Joi dice sempre che il corpo è simulato.

## Ricostruire

```
bash omeostasi/strumenti/costruisci_corpo.sh …                        # corpo fisiologico con il rattoppo (circa 75 s); servono joicorpo_pagina.js, risorse_corpo.js, corpo_variabili.json
cd motore_c && EMSDK=… bash compila_wasm_pagina.sh <cartella MuJoCo>   # motore: wasm/joi_motore_pagina.js, già nel repository
python3 corpo695/strumenti/pagina695.py <pagina 6.9.4> <uscita.html> <cartella del corpo>
```
L'agente del sé è in `dati/corpo.bin`; si riaddestra con `CORPO=<cartella> node moduli693/prove/corpo693.js cpp <seme> 24 24 moduli693/dati/joimoduli693.js <uscita.bin>`.

Prove: `prove/fisiologia695.js` (scenari di sforzo), `prove/lattato695.js` (dimezzamento), `prove/motore695.js` (test cieco e serie), `prove/frasi695.js`, `prove/sicurezza695.js`; per il sé `CORPO=<cartella> node moduli693/prove/corpo693.js …`.

## Fonti

- Potenza metabolica: Bhargava, Pandy, Anderson 2004. Fatica: Xia e Frey-Law 2008; Frey-Law e altri 2012; Looft e altri 2018 (parametri dalla documentazione di MyoSuite, Apache 2.0).
- Costo dello stare in piedi: Saeidifard e altri 2018.
- Recupero della fosfocreatina e ossigeno: Haseler e altri 1999, <https://pubmed.ncbi.nlm.nih.gov/10368368/>; persone sedentarie: <https://scilit.com/publications/272a7903d945978a4e0eb2b8d270d20a>.
- Lattato dopo lo sforzo: <https://pubmed.ncbi.nlm.nih.gov/8833711/>.
- Physiomodel 1.0.0 (GPL-3.0), MuJoCo 3.17 (Apache 2.0).
