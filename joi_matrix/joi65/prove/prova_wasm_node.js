// prova del motore della pagina in node: stesso episodio del test cieco, confronto col nativo
const fs = require('fs');
const crea = require(process.argv[2]);
const dati = process.argv[3], corpo = process.argv[4];
const eps = process.argv.slice(5).map(Number);
crea().then(W => {
  W.FS.mkdir('/dati');
  W.FS.writeFile('/dati/joi_cmc.mjb', fs.readFileSync(corpo));
  W.FS.writeFile('/dati/parametri.bin', fs.readFileSync(dati + '/parametri.bin'));
  for (const i of eps) W.FS.writeFile('/dati/episodio_' + String(i).padStart(2, '0') + '.bin', fs.readFileSync(dati + '/episodio_' + String(i).padStart(2, '0') + '.bin'));
  const nb = W._jp_carica(); console.error('corpi', nb);
  for (const i of eps) {
    W._jp_avvia(i);
    while (W._jp_passo()) {}
    const p = W._jp_esito() >> 3, r = W.HEAPF64.subarray(p, p + 11);
    console.log(JSON.stringify({ i, caduta: !!r[0], durata: +r[1].toFixed(3), errore_rms_gradi: +r[2].toFixed(4), ms_totale: +r[6].toFixed(3), tempo_reale: +r[7].toFixed(3), iterazioni_medie: +r[8].toFixed(2) }));
  }
});
