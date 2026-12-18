# Prova di scala delle reti di Joi 6.5 (17/12/2026)

Dati sintetici: frasi di Common Voice 21.0 it (dev, CC0), righe pari per addestrare le letture (insieme A, 1200 turni), righe
dispari per la prova cieca (insieme B, 800 turni; ogni 8 turni ritorna una frase di A). Nessuna persona vera.

- `../scala_brain65.js`: fa girare la classe Brain della pagina vera con d neuroni e ingresso m (varianti `scala`, `ingresso`,
  `corretta`, vedi l'intestazione); `../analizza_scala_brain65.py`: letture lineari addestrate solo su A e provate su B.
- `analisi_<variante>_stati.json`: lo stato del Brain (dopo il modello di sé, quello che il Brain tiene e usa);
  `analisi_<variante>_statiPrima.json`: lo stato prima del modello di sé.
- `tempi_hrr_nativo.jsonl`: Kalman della memoria HRR in C nativo (gcc -O3) a 1024, 2048 e 4096 neuroni per traccia
  (macchina condivisa con le prove del Brain: tempi indicativi).
