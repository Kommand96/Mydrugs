// Prova dei «risultati della previsione» nella memoria HRR (Node, modulo WebAssembly vero): medie per registro scritte fra
// molti episodi (con neurogenesi e sonni), confrontate con la media esatta dei valori scritti.
// Uso: node prova_risultati_hrr.js
const M65 = require('../memoria65.js');
const fabbrica = require('../../hrr/wasm/joi_hrr.js');
(async () => {
  const W = await fabbrica(), m = new M65.Memoria(W);
  let a = 12345; const rnd = () => { a = (a * 1103515245 + 12345) % 2147483648; return a / 2147483648; };
  const veri = { conversazionale: [], naturale: [], aforisma: [] }, medieVere = { conversazionale: -0.4, naturale: 0.1, aforisma: 0.6 };
  const parole = 'casa mare montagna libro cane gatto stelle tempo musica treno scuola lavoro pioggia sole amico città'.split(' ');
  for (let t = 1; t <= 300; t++) {
    m.scriviEpisodio(Array.from({ length: 8 }, () => parole[Math.floor(rnd() * parole.length)] + Math.floor(rnd() * 50)).join(' '), null);
    const reg = Object.keys(veri)[Math.floor(rnd() * 3)];
    const y = Math.max(-1, Math.min(1, medieVere[reg] + (rnd() - 0.5) * 1.2));
    veri[reg].push(y); m.scriviRisultato('stile:' + reg, 'accoglienza', y);
    m._forseChiudi();
    if (t % 100 === 0) m.sonno();
  }
  const out = {};
  for (const r of Object.keys(veri)) {
    const v = m.valoreRisultato('stile:' + r, 'accoglienza'), esatta = veri[r].reduce((x, y) => x + y, 0) / veri[r].length;
    out[r] = { n: v.n, letta: +v.media.toFixed(4), esatta: +esatta.toFixed(4), scarto: +(v.media - esatta).toFixed(4) };
  }
  const st = m.statistiche();
  console.log(JSON.stringify({ tracce: st.tracce, fatti: st.fatti, sonni: st.sonni, risultati: out }, null, 1));
  require('fs').writeFileSync(__dirname + '/prova_risultati_hrr.json', JSON.stringify({ tracce: st.tracce, sonni: st.sonni, risultati: out }, null, 1));
})();
