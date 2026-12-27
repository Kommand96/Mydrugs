# Joi 6.9.1 — cenni e ascolto

La 6.9 aveva quattro limiti dichiarati. La 6.9.1 lavora su quelli e non tocca altro. Le regole di crisi, salute e dosi letali sono le stesse.

## 1. Che cosa cambia

| Limite della 6.9 | Che cosa si è fatto | Com'è adesso (prova cieca) |
|---|---|---|
| Uno sfogo isolato si riconosce un po' meno che nella 6.8 | Una lettura addestrata, «questa frase resta nell'ascolto?», al posto delle soglie scritte a mano | 92,5% → 93,9%. **La 6.8 resta sopra (96,9%)**, ma ascolta a torto il doppio |
| Dopo un solo sfogo lo stato comune è fragile | Una lettura riconosce i cenni («sì, posso provarci», «boh»): un cenno non spinge gli stati e resta dove era il discorso | dopo uno, due, tre cenni Joi ascolta ancora nell'85, 71, 60% dei casi (prima 31, 11, 4%) |
| L'aggancio dei ritmi non dà un guadagno misurabile | Cercato e non trovato (sezione 3) | **Limite confermato**, nessun meccanismo aggiunto |
| Frasi non riviste da madrelingua, nessuna prova con persone | Controllo automatico delle frasi; pagina pronta per la prova con persone (`persone/`) | **Aperto**: servono persone vere |

## 2. Come funziona
- **Cenno** (`js/insieme691.js`, `nodo`): regressione logistica sul vettore della frase (192 numeri) e 11 numeri di forma, una sola per sette lingue. Sopra 0,5 la frase non entra negli stati; resta in ascolto se la conversazione era in ascolto, se la frase prima non era già fuori e se lo stato comune è d'accordo (almeno 0,15).
- **Resta** (`numeriResta`): 35 numeri (letture dei moduli, disagio, stato comune prima della frase, forma, quanto somiglia allo sfogo che ha aperto). La stessa lettura spinge anche gli stati, così quello che Joi fa e lo stato comune vanno insieme.
- Ad aprire l'ascolto è sempre il riconoscimento del disagio della 6.5.6. Due frasi fuori lo chiudono. Dopo una crisi vale la regola di sempre.
- I pesi stanno in `dati/letture691.bin` (2,9 kB).

Lo stato comune, come numero in più per la lettura «resta», non aggiunge niente di misurabile (AUC 92,45 con, 92,56 senza): serve a decidere sui cenni, non sulle altre frasi.

## 3. Il ritmo comune
Su `val`: pesare i moduli per quanto vanno d'accordo peggiora il riconoscimento (da 84,26% a 84,21–83,78%), e il disaccordo non prevede gli errori (AUC 0,519, cioè quasi il caso; la sicurezza della lettura fa 0,776). I moduli si agganciano, ma l'aggancio non porta informazione che le letture non abbiano già. È dinamica fra moduli, non coscienza.

## 4. Le misure
Tutte in `PROTOCOLLO.md`, con le previsioni registrate prima (commit `33c8f87`): **8 su 10 reggono**. Non reggono il terzo cenno di fila (60%, previsto almeno 65) e i cenni accolti nella pagina (63%, previsto almeno 70; la 6.9 fa 14%).

**I costi, misurati:**
- ascolto a torto nei dialoghi interi: 2,8% → 3,1%;
- subito dopo uno sfogo, frasi d'altro tenute in ascolto: 9,4% → 12,9% (6.8: 22,7%). L'aumento viene quasi tutto da frasi brevi che dipendono dal discorso («No, sto bene ora»);
- modo giusto nei dialoghi interi: −0,36 punti [−0,73; +0,03].

## 5. Che cosa resta aperto
- «I want to end this job» dopo uno sfogo ora viene ascoltato in inglese, **non** in italiano («Voglio chiudere con questo lavoro» riceve ancora un testo sul lavoro minorile) né in spagnolo.
- Restare in ascolto non vuol dire trovare la frase giusta: a «Oh... non lo so» Joi può rispondere «Meraviglioso! Lo affronteremo insieme». La scelta della frase d'ascolto non è stata toccata.
- Se lo sfogo è lieve, o se in mezzo c'è una frase letta come altro, il cenno dopo si perde.
- Due frasi di controllo ricevono un ascolto che non serve («Je me suis coupé le doigt en cuisinant», «Ich sterbe vor Hunger»).
- LanguageTool 6.6, in locale, non segnala nulla nelle 84 frasi scritte a mano. Vuol dire poco: su 14 frasi sbagliate apposta nella grammatica ne ha viste 7 (nessuna in italiano e tedesco).

## 6. La prova con persone (`persone/`)
`Joi_6_9_1_prova_con_persone.html` si manda a chi giudica: otto conversazioni (sette dove le due versioni rispondevano uguale) con due versioni senza nome in ordine casuale, poi 18 frasi da votare per naturalezza. Funziona senza internet e non chiede il nome; alla fine si salva un file. `Joi_6_9_1_prova_risultati.html` legge i file e contiene la chiave: **non va mandata a chi giudica**. Gli sfoghi e i cenni sono stati scelti prima di vedere le risposte.

## 7. Rifare tutto
```
python3 strumenti/persone_dati.py G train ; python3 strumenti/persone_dati.py G val      # GoEmotions e MASSIVE
python3 strumenti/cenni_dati.py G                                                        # cenni veri
node ../insieme69/strumenti/letture_estrai.js G <insieme> <lingua>                       # letture di ogni file
python3 strumenti/cenni_addestra.py G cenni.npz                                               # cenni.npz
python3 strumenti/letture691.py S cenni.npz dati/letture691.bin x solo_cenni             # primo giro
MOD=691 node prove/scene691.js G train|val <lingua> S/<...>.f32 ; python3 strumenti/letture691.py S cenni.npz dati/letture691.bin      # due volte
python3 strumenti/pagina691.py Joi_6_9_dinamica_dei_moduli_gpl-3.0.html Joi_6_9_1_cenni_e_ascolto_gpl-3.0.html
```
Prova cieca: `strumenti/cieca_dati.py`, `prove/dialoghi691.js`, `prove/scene691.js` e i loro `_conta.py`.
