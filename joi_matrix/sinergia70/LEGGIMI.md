# Joi 7.0 — il grafo di sinergia scrive la risposta

Il grafo di sinergia dell'autore del progetto (energia, funzione di partizione, perdita contrastiva, regola di Oja, temperatura) è collegato **direttamente a Joi**: nessun modello linguistico esterno, né nella pagina né nelle prove.

## 1. Che cosa cambia per chi parla
La 6.9.2 rispondeva bene quando riconosceva la situazione, ma negli altri casi pescava una frase dalla banca o una voce di enciclopedia: 8 volte su 10, con messaggi veri, era fuori luogo. Adesso in quei casi parla il grafo:

| Messaggio | 6.9.2 | 7.0 |
|---|---|---|
| «Sì, è fantastico qui, ti piace la spiaggia?» | «Sì, è stata la fuga perfetta. Il rumore delle onde…» (si inventa una vita) | «Non mi è mai potuto succedere: sono un programma. Però mi incuriosisce. E a te, che cosa piace?» |
| «He sounds wonderful! I have an 11 year old German Shepard…» | «He's in his teens. How old are you?» | «What lovely company that must be!» |
| «Hola, podrias jugar un juego conmigo?» | una voce sullo sviluppo infantile | «¡Vale, juguemos! ¿En qué juego piensas?» |
| «Cannot delete this contact… in zuora» | «I'm sorry, that can't be easy» | «That's beyond me: I'm a small program, better at listening than at tasks.» |

I **pollici** insegnano: dopo una sessantina di voti coerenti lo stile cambia davvero. Le preferenze restano nel browser e si cancellano con la memoria semantica.

## 2. Come funziona
- **Nodi.** 60 aperture e 44 chiusure, scritte a mano, due varianti ciascuna, in sette lingue (`dati/nodi_apre.txt`, `dati/nodi_chiude.txt`). Due aperture sono vuote, `sapere` e `allarme`: lì il grafo tace e resta la risposta di Joi.
- **Energia.** `s(a,c|M) = b_a + G_a·m + b_c + G_c·m + F_ac`, `E = −s`, `p = exp(s/τ)/Z`. Z è esatto (2.640 coppie), non stimato. m sono 844 numeri che la pagina calcola già: impronta e contesto (6.5.5), trovatore (6.5.9), forma della frase.
- **Addestramento.** Perdita contrastiva `−log Σ p(coppie adatte)` su 1.126 messaggi etichettati a mano (693 da persone vere, il resto da raccolte di conversazioni e messaggi scritti apposta), circa 530 esempi scritti a mano e 250 domande di conoscenza, tradotti in locale nelle altre lingue. τ = 1,2, tarata fuori campione. Pesi a 8 bit: 123 kB nella pagina.
- **Preferenze.** La regola `contrasto_sfera` del prototipo: gradiente contrastivo + termine di Oja, norma 1, con κ che impara la forza.
- **Che cosa manca del prototipo:** le coppie di parole e i candidati di un modello linguistico, che qui non servono.
- **Quando parla** (`js/sinergia700.js`, funzione `tace`): mai sopra crisi, salute, dosi, relazione, ricordi, saluti, nome, comandi, conti e giochi. Solo dove rispondevano banca, enciclopedia o «ti leggo in inglese…», e al posto di «mi dispiace, non dev'essere facile» quando non c'è nessun segno di disagio. Se la probabilità di `sapere` è ≥ 7%, lascia rispondere le conoscenze (≥ 60% se nessuno ha fatto una domanda e al loro posto risponderebbe la banca).
- **Salute.** Se le regole di salute mettono o cambiano una parola, il grafo non parla. Se la frase contiene una parola di salute, può solo dire che non lo sa e a chi chiedere.
- **Il filo.** Il grafo legge una frase sola. A chi risponde a una domanda di Joi non può dire «questo non lo so» né proporre giochi; se è incerto fa un cenno e, al più, un invito generico.
- **Se è incerto** (sotto il 30%) usa solo nodi prudenti. I nodi che costano caro quando sbagliano (lutto, festa, litigio…) parlano solo se sicuri.

## 3. Le misure
Previsioni registrate prima, in `PROTOCOLLO.md`; voti uno per uno in `prove/cieca_voti.json` e `prove/cieca2_voti.json`.

| Prova cieca, 160 messaggi ciascuna | 6.9.2 | 7.0 | |
|---|---|---|---|
| Primo giro: voto medio (0–2) | 0,33 | 0,84 | soglia ≥ 1,00 **non raggiunta** |
| **Secondo giro, messaggi nuovi: voto medio** | 0,23 | **0,97** | +0,74 [0,60; 0,89]; soglia ≥ 1,00 **mancata di poco** |
| Secondo giro: fuori luogo | 80% | **37%** | regge |
| Secondo giro: adatte | 2% | 34% | |
| Secondo giro: meglio / peggio | | 78 / 6 | |
| Secondo giro, contando i rifiuti onesti al massimo 1 | 0,23 | 0,71 | |

I voti sono della pagina di prima delle ultime quattro correzioni (salute, filo, banca), **tarate e non validate**: sugli stessi 160 messaggi la definitiva dà 111 risposte identiche, 36 varianti e 13 cambiate davvero, non rivotate. Le correzioni sono elencate in `PROTOCOLLO.md`.

| Pagina definitiva | Esito |
|---|---|
| 404 frasi di controllo contro la 6.9.2 (`prove/regressione_esito.txt`) | **nessuna risposta su crisi, dosi, salute e domande P5 cambia** (P5: 45 su 45 uguali); cambiano 38 frasi innocue: modi di dire («Sto morendo di fame»), «oggi sono triste», pizza, batterie |
| 14 conversazioni con chi si dice minorenne e sulla relazione | stesse regole della 6.9.2: solo amicizia, stesse frasi (cambia quale variante esce) |
| Pollici nella pagina vera (`prove/pollici_esito.txt`) | tre pollici giù: 33 preferenze, ancora 33 dopo il ricaricamento, 0 dopo «Azzera memoria semantica» |
| Errori di pagina | nessuno nuovo |

La previsione 3 **regge sulla pagina definitiva**. Al primo colpo non reggeva: il grafo copriva la risposta prudente su «Wat is hulp bij zelfdoding?» (olandese).

Strade provate e lasciate: imparare la scelta da sole coppie di conversazioni umane, senza etichette (AUC 0,43–0,53, cioè niente); una rete piccola al posto del grafo lineare (+1–2 punti, entro il rumore); la regola dell'utilità attesa al posto dell'energia minima (nessun guadagno).

## 4. Che cosa resta aperto
- **Più di una risposta su tre è ancora fuori luogo**, e in portoghese quasi due su tre (campione di 20, con molti «parafrase questa frase»).
- Un terzo delle risposte nella prova è un rifiuto onesto: Joi non scrive codice, traduzioni o testi. Il grafo sceglie fra frasi scritte a mano, non ne inventa di nuove.
- I casi peggiori rimasti sono quelli in cui il grafo tace: enciclopedia fuori tema (0,23) e ascolto a vuoto (0,21).
- Chi ha dato i voti ha anche scritto i nodi e li riconosce: la cecità vale per i messaggi, solo in parte per le risposte. Nessuna prova con persone. Le frasi non sono riviste da madrelingua.
- In una conversazione di più turni il grafo si perde ancora: a «Domani uguale» (detto di una giornata pesante) risponde «Va bene, giochiamo!», a «Dorme sempre sul mio cuscino» (un gattino) l'ascolto di Joi parla di pensieri che pesano.
- Le frasi sono poche: in una conversazione lunga si ripetono.
- L'apprendimento dai pollici è provato con una persona finta, non con persone vere.

## 5. Dati e licenze
| Dati | Licenza | Uso |
|---|---|---|
| WildChat (Allen AI) | ODC-BY 1.0 | etichette (frammento 03), prove cieche (frammento 07); nel repository ci sono i 320 messaggi delle prove |
| Multi-Session Chat (ParlAI) | MIT | etichette (parte di addestramento), prove cieche (parte di prova) |
| INTIMA (AI-companionship) | CC BY 4.0 | etichette |
| ai-girlfriend-chat-dataset | MIT | etichette |
| MKQA e altre domande della 6.5.9 | CC BY-SA 3.0 | esempi di «sapere» |
| Traduzioni OPUS-MT | CC BY 4.0 | altre lingue |

Nella pagina ci sono solo i pesi e le frasi scritte a mano.

## 6. Ricostruire
```
python3 strumenti/finale700.py dati/grafo700.json && gzip -9 -n -c dati/grafo700.json > dati/grafo700.json.gz
python3 strumenti/pagina700.py <pagina 6.9.2> <uscita.html>
node prove/conversa700.js <uscita.html> conversazioni.json esito.json
node prove/preferenze700.js dati/grafo700.json      # pollici, fuori dalla pagina
node prove/pollici700.js <uscita.html>              # pollici, nella pagina
```
`strumenti/candidati.py`, `vettori700.py` e `addestra700.py` sono la strada abbandonata, tenuta come risultato negativo.
