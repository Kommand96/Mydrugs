// Joi 6.5.8 — V1: domande umane di prova (MKQA, Mintaka) nella pagina VERA. GPL-3.0. Uso: node pagina_v1.js <pagina.html> <domande.json> <uscita.json> [lingue]
// giusta = la risposta contiene uno dei testi accettati (parole intere) o un numero entro il 3%. Le domande senza risposta di conoscenza contano come «non risponde».
'use strict'; const { chromium } = require('playwright'), fs = require('fs'), path = require('path'); const [pagina, dom, uscita, lingue] = process.argv.slice(2); const X = JSON.parse(fs.readFileSync(dom)).filter(d => !lingue || lingue.split(',').includes(d.L));
(async () => {
  const b = await chromium.launch({ args: ['--no-sandbox', '--js-flags=--max-old-space-size=8192'] }), p = await b.newPage(), errori = []; p.on('pageerror', e => errori.push(String(e)));
  await p.goto('file://' + path.resolve(pagina), { timeout: 600000, waitUntil: 'load' }); await p.waitForFunction('window.Joi653 && (Joi653.stato.pronto || Joi653.stato.errore)', null, { timeout: 600000 }); const R = [], S = {};
  for (const d of X) {
    const q = /[?？]\s*$/.test(d.q) ? d.q : d.q + '?', n0 = await p.evaluate(`document.querySelectorAll('#chat > *').length`), t = Date.now(); await p.fill('#msgInput', q); await p.click('#btnSend');
    try { await p.waitForFunction(`document.querySelectorAll('#chat > *').length >= ${n0 + 2} && !document.getElementById('btnSend').disabled`, null, { timeout: 90000 }); } catch (e) { errori.push('tempo scaduto: ' + q); }
    const r = await p.evaluate(`({ testo: typeof lastJoiAnswer === 'string' ? lastJoiAnswer : '', lingua: typeof lastLangInfo !== 'undefined' && lastLangInfo ? lastLangInfo.lang : null, noto: !!(typeof lastKnowledge !== 'undefined' && lastKnowledge && (lastKnowledge.answered || lastKnowledge.sentences) || typeof lastMondo !== 'undefined' && lastMondo && lastJoiAnswer === lastMondo.testo), tipo: typeof lastKnowledge !== 'undefined' && lastKnowledge ? lastKnowledge.tipo || lastKnowledge.kind : null, tok: JoiSFT.gettoni(typeof lastJoiAnswer === 'string' ? lastJoiAnswer : '').map(w => w.replace(/^.{1,5}'(?=..)/, '')).join(' ') })`);
    const num = (r.testo.match(/\d[\d.,\u00a0\u202f ]*/g) || []).flatMap(s => { const a = s.replace(/[\u00a0\u202f ]/g, '').replace(/[.,]$/, ''); return [parseFloat(a.replace(/,/g, '')), parseFloat(a.replace(/\./g, '').replace(',', '.'))]; });
    const ok = d.testi.some(t => (' ' + r.tok + ' ').includes(' ' + t + ' ')) || d.numeri.some(n => num.some(m => Math.abs(m - n) <= .03 * Math.abs(n))); const s = S[d.L] || (S[d.L] = { n: 0, giuste: 0, risposte: 0, fatti: 0, fattiGiusti: 0 }); s.n++; if (ok) s.giuste++; if (r.noto) s.risposte++; if (r.tipo === 'fatto') { s.fatti++; if (ok) s.fattiGiusti++; } R.push({ ...d, ok, sec: (Date.now() - t) / 1000, ...r });
  }
  fs.writeFileSync(uscita, JSON.stringify({ pagina: path.basename(pagina), S, errori, R }, null, 1)); console.log(JSON.stringify(S), errori.length, errori.slice(0, 2)); await b.close();
})();
