// Joi 6.5.8 — prova cieca V2 nella pagina VERA (Chromium headless): 30 domande per lingua, risposta della chat intera. GPL-3.0.
// Uso: node pagina_cieche.js <pagina.html> <uscita.json> [lingue separate da virgola]
'use strict';
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [pagina, uscita, lingue] = process.argv.slice(2);
const Q = JSON.parse(fs.readFileSync(path.join(__dirname, 'cieche.json'), 'utf8'));
const LL = lingue ? lingue.split(',') : ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'];
(async () => {
  const b = await chromium.launch({ args: ['--no-sandbox', '--js-flags=--max-old-space-size=8192'] }), p = await b.newPage(), errori = [];
  p.on('pageerror', e => errori.push(String(e))); p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errori.push(m.text().slice(0, 200)); });
  await p.goto('file://' + path.resolve(pagina), { timeout: 600000, waitUntil: 'load' });
  await p.waitForFunction('window.Joi653 && (Joi653.stato.pronto || Joi653.stato.errore)', null, { timeout: 600000 });
  const R = [], somme = {};
  for (const L of LL) for (const d of Q) {
    const n0 = await p.evaluate(`document.querySelectorAll('#chat > *').length`), t = Date.now();
    await p.fill('#msgInput', d.q[L]); await p.click('#btnSend');
    try { await p.waitForFunction(`document.querySelectorAll('#chat > *').length >= ${n0 + 2} && !document.getElementById('btnSend').disabled`, null, { timeout: 90000 }); } catch (e) { errori.push('tempo scaduto: ' + d.q[L]); }
    const r = await p.evaluate(`({ testo: typeof lastJoiAnswer === 'string' ? lastJoiAnswer : '', ramo: typeof lastSmKind !== 'undefined' ? lastSmKind : null, lingua: typeof lastLangInfo !== 'undefined' && lastLangInfo ? lastLangInfo.lang : null, sapere: typeof JoiSapere !== 'undefined' && JoiSapere.stato.usato ? JoiSapere.stato.usato : null, fatti: typeof JoiFatti !== 'undefined' ? JoiFatti.stato.usato : null, persone: typeof JoiPersone !== 'undefined' ? JoiPersone.stato.usato : null })`);
    const ok = d.attese.every(k => new RegExp(k, 'iu').test(r.testo));
    R.push({ L, tipo: d.tipo, tema: d.tema, q: d.q[L], ok, sec: (Date.now() - t) / 1000, ...r });
    const s = somme[L] || (somme[L] = { f: 0, c: 0 }); if (ok) s[d.tipo]++;
  }
  fs.writeFileSync(uscita, JSON.stringify({ pagina: path.basename(pagina), somme, errori, R }, null, 1)); console.log(JSON.stringify(somme), 'errori', errori.length, errori.slice(0, 3)); await b.close();
})();
