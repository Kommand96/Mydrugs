// Validazione della memoria HRR di Joi 6.5 (joi65/memoria65.js + wasm/joi_hrr.js) su frasi italiane vere.
// Corpus: le frasi di Common Voice 21.0 (it, train; CC0) incluse in Joi; insieme A = righe pari (taratura), B = righe dispari (prova cieca).
// Uso: node valuta_memoria.js cv_it.txt insieme(A|B) seme turni variante(kalman|hebb|unica) [chiusura] [priore]
// Stampa una riga JSON con: episodi (Brier, ECE, AUROC, precisione/richiamo per episodio, «ne abbiamo parlato?» giusto),
//                           fatti con correzioni (accuratezza del valore attuale, Brier), tempi.
const fs = require('fs');
const M65 = require('../joi65/memoria65.js');
const [CV, INS, SEME, TURNI, VAR, CHIUS, PRIORE] = process.argv.slice(2);
(async () => {
  const W = await require('./wasm/joi_hrr.js')();
  let x = BigInt(+SEME * 7919 + 17);
  const rnd = () => { x = (x * 6364136223846793005n + 1442695040888963407n) & ((1n << 64n) - 1n); return Number(x >> 11n) / 2 ** 53; };
  const righe = fs.readFileSync(CV, 'utf8').split('\n').filter((_, i) => (i % 2 === 0) === (INS === 'A'));
  const N = +TURNI, frasi = Array.from({ length: N }, () => righe[Math.floor(rnd() * righe.length)]);
  const cfg = {};
  if (VAR === 'hebb') cfg.hebb = true;
  if (VAR === 'unica') cfg.rumoreChiusura = Infinity;
  if (CHIUS && VAR !== 'unica') cfg.rumoreChiusura = +CHIUS;
  if (PRIORE) cfg.prioreEpisodio = +PRIORE;
  const m = new M65.Memoria(W, cfg);
  // fatti dell'utente con correzioni: 40 oggetti dal vocabolario, 6 citta'
  const voc = [...new Set(righe.slice(0, 4000).flatMap(r => M65.paroleContenuto(r)))];
  const oggetti = Array.from({ length: 40 }, () => voc[Math.floor(rnd() * voc.length)]);
  const citta = ['torino', 'milano', 'napoli', 'bari', 'trento', 'cagliari'];
  const vero = new Map(); let casa = null; const tScr = [];
  const parolaEp = [];   // verita': parole di contenuto per episodio (come le scrive la memoria)
  for (let t = 0; t < N; t++) {
    const fatti = [];
    if (rnd() < 0.15) {
      if (rnd() < 0.8) { const o = oggetti[Math.floor(rnd() * oggetti.length)]; const y = vero.has(o) && rnd() < 0.6 ? -vero.get(o) : (rnd() < 0.5 ? 1 : -1); vero.set(o, y); fatti.push({ subject: 'utente', predicate: 'gradimento', object: o, polarity: y }); }
      else { casa = citta[Math.floor(rnd() * citta.length)]; fatti.push({ subject: 'utente', predicate: 'luogo_residenza', object: casa, polarity: 1 }); }
    }
    const t0 = performance.now();
    m.dopoTurno(frasi[t], fatti, null, null);
    tScr.push(performance.now() - t0);
    parolaEp.push(new Set(M65.paroleContenuto(frasi[t]).slice(0, m.cfg.maxParole)));
    if ((t + 1) % 100 === 0 && VAR !== 'hebb') m.sonno();   // un sonno ogni 100 turni
  }
  // ---- episodi: 150 parole dette (almeno una volta) e 50 mai dette
  const dette = [...new Set(parolaEp.flatMap(s => [...s]))];
  const tutte = new Set(dette);
  const mai = voc.concat([...new Set(righe.slice(4000, 9000).flatMap(r => M65.paroleContenuto(r)))]).filter(w => !tutte.has(w));
  const q = [];
  for (let i = 0; i < 150; i++) q.push(dette[Math.floor(rnd() * dette.length)]);
  for (let i = 0; i < 50; i++) q.push(mai[Math.floor(rnd() * mai.length)]);
  const coppie = [], perDomanda = []; const tLet = [];
  for (const w of q) {
    const t0 = performance.now();
    const ris = m.cercaEpisodi([w]);
    tLet.push(performance.now() - t0);
    let tp = 0, fp = 0, fn = 0, quale = false;
    for (const r of ris) {
      const y = parolaEp[r.episodio.t - 1].has(w) ? 1 : 0, p = r.tutte;
      coppie.push([p, y]);
      if (p > 0.5 && y) tp++; else if (p > 0.5) fp++; else if (y) fn++;
      if (p > 0.5) quale = true;
    }
    perDomanda.push({ detta: tutte.has(w), risposta: quale, tp, fp, fn });
  }
  const brier = coppie.reduce((s, [p, y]) => s + (p - y) ** 2, 0) / coppie.length;
  const bins = Array.from({ length: 10 }, () => [0, 0, 0]);
  for (const [p, y] of coppie) { const b = Math.min(9, Math.floor(p * 10)); bins[b][0]++; bins[b][1] += p; bins[b][2] += y; }
  const ece = bins.reduce((s, [n, sp, sy]) => s + (n ? Math.abs(sp - sy) : 0), 0) / coppie.length;
  const pos = coppie.filter(c => c[1]).map(c => c[0]), neg = coppie.filter(c => !c[1]).map(c => c[0]);
  neg.sort((a, b) => a - b);
  let auc = 0; for (const p of pos) { let lo = 0, hi = neg.length; while (lo < hi) { const mid = (lo + hi) >> 1; if (neg[mid] < p) lo = mid + 1; else hi = mid; } let eq = lo; while (eq < neg.length && neg[eq] === p) eq++; auc += lo + 0.5 * (eq - lo); }
  auc /= pos.length * neg.length;
  const TP = perDomanda.reduce((s, d) => s + d.tp, 0), FP = perDomanda.reduce((s, d) => s + d.fp, 0), FN = perDomanda.reduce((s, d) => s + d.fn, 0);
  // ---- fatti
  let giusti = 0, bri = 0, n = 0;
  for (const [o, y] of vero) {
    const v = m.valoreFatto('utente', 'gradimento', o);
    const pred = v.vero > 0.5 ? 1 : v.falso > 0.5 ? -1 : 0;
    giusti += pred === y; bri += ((y === 1 ? 1 : 0) - v.vero) ** 2 + ((y === -1 ? 1 : 0) - v.falso) ** 2; n++;
  }
  let casaOk = null;
  if (casa) { const L = m.oggetti('utente', 'luogo_residenza'); casaOk = L.filter(z => z.vero > 0.5).map(z => z.oggetto).join() === casa; }
  const med = a => { const b = a.slice().sort((p, q) => p - q); return +b[b.length >> 1].toFixed(2); };
  const st = m.statistiche();
  console.log(JSON.stringify({ insieme: INS, seme: +SEME, turni: N, variante: VAR, chiusura: m.cfg.rumoreChiusura, priore: m.cfg.prioreEpisodio,
    tracce: st.tracce, fatti_scritti: st.fatti,
    episodi: { coppie: coppie.length, brier: +brier.toFixed(5), ece: +ece.toFixed(4), auroc: +auc.toFixed(4),
      precisione: +(TP / Math.max(1, TP + FP)).toFixed(4), richiamo: +(TP / Math.max(1, TP + FN)).toFixed(4),
      parlato_giusto_dette: +(perDomanda.filter(d => d.detta && d.risposta).length / 150).toFixed(3),
      parlato_giusto_mai: +(perDomanda.filter(d => !d.detta && !d.risposta).length / 50).toFixed(3) },
    fatti: { oggetti: n, accuratezza: +(giusti / Math.max(1, n)).toFixed(4), brier: +(bri / Math.max(1, n)).toFixed(4), casa_giusta: casaOk },
    ms: { scrittura_turno_mediana: med(tScr), lettura_parola_mediana: med(tLet) } }));
})();
