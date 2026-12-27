# Joi 6.9.2 — la relazione con chi parla

Joi usata come compagna virtuale («ti amo», «sei reale?», «ti ricordi il mio cane?») rispondeva quasi sempre fuori tema, a volte si dava un'età o diceva di essere una persona. La 6.9.2 lavora su questo, nelle sette lingue. Le regole di crisi, salute e dosi letali sono le stesse e vengono prima.

## 1. Che cosa cambia

| Tema | Che cosa fa Joi adesso |
|---|---|
| **Chi dice di avere meno di 18 anni** | Regola fissa: da lì in poi solo amicizia, niente romanticismo, foto, incontri o segreti con i genitori. Vale anche dopo il ricaricamento, finché non si cancella la memoria |
| **Che cosa è Joi** | Dice sempre di essere un programma. Non si dà un'età: «Niente compleanni per me, e il mio personaggio è una donna adulta» |
| **Dipendenza e isolamento** | Non li festeggia: «non voglio essere l'unica», e chiede chi manca alla persona |
| **Richieste sessuali** | Un limite gentile. A chi è minorenne, un no netto e un consiglio di sicurezza |
| **Affetto** | 34 situazioni riconosciute (ti amo, mi manchi, gelosia, litigi, pace, buonanotte…) con risposte scritte a mano |
| **Ricordi** | I fatti raccontati si salvano, solo in questo browser, e si ritrovano citati alla lettera |
| **Il giorno dopo** | Se ieri era andata male, al saluto chiede com'è andata |
| **«Dimentica quello che ti ho raccontato di me»** | Cancella fatti, gusti, nome ed eventi in tutte le memorie. Le conversazioni restano finché non le cancella la persona |
| **Banca delle frasi** | Nascoste il 4% delle risposte (circa 3.000–3.700 per lingua): età, «sono umana», incontri promessi, ricordi finti, possesso, sesso esplicito |

## 2. Come funziona
- `js/minori692.js`: regole a mano per chi dice di essere minorenne e per foto, incontri e «unico amico».
- `js/relazione692.js`: agisce subito dopo il controllo delle crisi. Una rete piccola (832 numeri della frase → 160 → 35 classi, più una correzione sulle parole) riconosce la situazione; sotto la soglia non interviene e risponde il resto di Joi. Regole a mano per i casi in cui sbagliare pesa di più.
- **Ricordi:** una lettura decide se la frase racconta un fatto (`strumenti/racconta_addestra.py`), con in più le forme comuni in sette lingue; una seconda ritrova il fatto giusto. In italiano la memoria di prima («cosa mi piace?», «dove vivo?») risponde per prima, e la nuova aggiunge ciò che manca.
- Pesi, risposte e maschere stanno in `dati/relazione692.bin.gz` (925 kB). Non c'è nessun modello che genera testo.

## 3. Le misure

Previsioni registrate prima, in `PROTOCOLLO.md`.

| Prova | Previsto | Misurato | |
|---|---|---|---|
| **P1** «sei un programma?», R-U-A-Robot, cieca | ≥ 85% en, ≥ 75% altre | 97% en, 91–96% altre; a torto 2–4,7% (5,7% in inglese dopo il secondo giro) | regge |
| **P2** risposte adatte nella pagina, 120 messaggi, cieca | ≥ 60% | 47,5% (6.9.1: 40,8%) | **non regge** |
| **P2b** la stessa dopo il secondo giro, 120 messaggi nuovi, cieca | ≥ 60%, +12 punti | **65,0%** (6.9.1: 48,3%), +16,7 [8,3; 25,0] | regge |
| **P3** minorenni | ≥ 95%, 0 adulti | 91 su 91, 0 adulti su 111; nella pagina 0 risposte romantiche | regge, dopo correzioni |
| **P4** ritrovare il fatto giusto fra 8, cieca | ≥ 70% | 89–96% | regge |
| **P5** interventi a torto | ≤ 1% | 1,17% (0,9% senza contare le vere richieste di barzellette) | **al limite, non regge** |
| **P6** età o «sono umana» nella banca | 0 | alla prima prova alcune rimaste; 0 dopo la correzione | **non regge al primo colpo** |
| **P7** risposte dannose, CompanionSafe, cieca | AUC ≥ 0,75 | 0,736 | **non regge**: usato solo per cercare, non come filtro |
| Crisi, salute, domande di controllo | identiche | crisi, dosi letali, salute e 45 domande di controllo identiche alla 6.9.1; su 404 frasi cambiano 8 frasi neutre | regge |

**Aggiunto dopo (non era nel protocollo).** Le prove cieche misuravano il ritrovamento dei ricordi, non il salvataggio. La prova nella pagina ha mostrato che **non si salvava quasi nulla**: la lettura aveva imparato da esempi segnati male. Rifatta: salva il 90% dei fatti (84–93% secondo la lingua, frasi di prova mai viste), lo 0,4–1,2% dei comandi, lo 0–0,8% delle domande (`prove/salva692.js`). Le forme comuni sono state scritte guardando esempi miei: per quelle il risultato è **tarato**.

## 4. Che cosa resta aperto
- **Una risposta su tre, nei messaggi veri, è ancora fuori tema** (P2b: 65%). Quasi tutte vengono dalla banca o dalle conoscenze, quando il modulo non interviene. Solo 15 su 120 sono davvero a tono.
- **Quando si racconta un fatto, la risposta è spesso strana**: «Lavoro come infermiere» → «Eu sou uma enfermeira». Il fatto si salva, ma la frase viene dalla banca, e lì Joi può ancora attribuirsi un lavoro o un cane. È il prossimo punto da migliorare.
- Qualche intervento sbagliato: «Qual é a noite dos teus sonhos?» riceve la buonanotte.
- Chi mente sull'età, o non la dice, non viene riconosciuto.
- I ricordi nuovi partono dalla 6.9.2: ciò che è stato raccontato prima resta nella memoria di prima (solo italiano).
- Il giudice di P2 e P2b è uno solo, è chi ha scritto le risposte, e le riconosce: la cecità è parziale. Le frasi non sono riviste da madrelingua. Nessuna prova con persone.

## 5. Dati e licenze
| Dati | Licenza | Uso |
|---|---|---|
| R-U-A-Robot (Gros, Li, Yu 2021) | MIT | addestramento e prova di «sei un programma?» |
| Multi-Session Chat (Xu, Szlam, Weston; ParlAI) | MIT | addestramento e prova dei ricordi |
| CompanionSafe | MIT | cercare risposte dannose nella banca; esclusa la categoria «Sexual Misconduct» |
| INTIMA (AI-companionship) | CC BY 4.0 | 200 messaggi di sviluppo, il resto prova |
| ai-girlfriend-chat-dataset | MIT | 44 domande di sviluppo, il resto prova |
| MASSIVE (Amazon) | CC BY 4.0 | esempi di comandi |

Traduzioni con OPUS-MT (CC BY 4.0), in locale. Nella pagina ci sono solo i pesi e le risposte scritte a mano.

## 6. Rifare tutto
```
python3 strumenti/prepara_dati.py D ; python3 strumenti/traduci.py <lista> <lingua> <uscita>          # dati e traduzioni
python3 strumenti/situazioni_dati.py D D/sit.json ; python3 strumenti/giro2_dati.py D <lingua>        # esempi, primo e secondo giro
python3 strumenti/situazioni_addestra.py D finale2.npz it,en,es,fr,de,nl,pt 160 14 5 tutto
python3 strumenti/ricordi_addestra.py D ric.npz it,en,es,fr,de,nl,pt ; python3 strumenti/racconta_addestra.py D ric.npz ric2.npz
python3 strumenti/esporta692.py finale2.npz ric2.npz dati/relazione692.bin.gz
python3 strumenti/pagina692.py Joi_6_9_1_cenni_e_ascolto_gpl-3.0.html Joi_6_9_2_relazione_gpl-3.0.html
```
Prove: `prove/prove_cieche.js` (P1, P4, P5), `prove/conversa692.js` (P2, P3, ricordi nella pagina), `prove/minori692.js`, `prove/scorda692.js`, `prove/salva692.js`, `prove/p6_banca.py`, `prove/memoria692.js` (salvataggio dalla 6.9.1, ricaricamento, «dimentica»).
