/* Il modulo dei fatti della 6.5.8 sulle stesse domande di validazione: serve ancora, accanto alla lettura? GPL-3.0.  Uso: node fatti_val.js <domande.json,…> <uscita.json> */
const fs = require('fs'), { giusta } = require('./valuta.js'), { J } = require('../../vere/prove/nodo.js'); (async () => {
  const X = process.argv[2].split(',').flatMap(f => JSON.parse(fs.readFileSync(f))), o = {}; for (const L of ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']) await J.prepara(L); let n = 0, r = 0, g = 0;
  for (const d of X) { const q = /[?？]\s*$/.test(d.q) ? d.q : d.q + '?'; let a = null; try { a = await J.rispondi(q, d.L); } catch (e) { console.log(String(e).slice(0, 80)); } n++; if (a) { r++; const k = giusta(a.testo, d); g += k; o[d.id + d.L] = { t: a.testo, ok: k, f: a.fiducia ?? a.s, p: a.prob, i: a.intento, e: a.e, tit: a.titolo, q: d.q, L: d.L, m: d.m, fo: d.f, id: d.id, sa: d.testi.slice(0, 3), n: d.numeri }; } }
  fs.writeFileSync(process.argv[3], JSON.stringify(o)); console.log('domande', n, 'risposte', r, 'giuste', g, 'precisione', (g / r).toFixed(3));
})();
