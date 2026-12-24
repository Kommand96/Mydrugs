/* Joi 6.5.9 — domande nella pagina VERA (Chromium), una lingua alla volta; registra che cosa dice Joi e quanto si dice sicura. Se si interrompe, riprende da dove era. GPL-3.0.
 * Uso: node pagina_v659.js <pagina.html> <uscita.json> <domande.json>…      domande: insiemi umani (testi, numeri) o scritti da me (q per lingua, attese come espressioni regolari).  Funziona anche sulla 6.5.8.
 * giusta = come in vere/prove/pagina_v1.js: uno dei testi accettati, a parole intere, o un numero entro il 3%. «Non lo so» non è una risposta. */
'use strict'; const { chromium } = require('playwright'), fs = require('fs'), path = require('path'); const [pagina, uscita, ...liste] = process.argv.slice(2), LL = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'];
const X = []; for (const f of liste) { const nome = path.basename(path.dirname(path.dirname(path.resolve(f)))) + '/' + path.basename(f, '.json'), D = JSON.parse(fs.readFileSync(f)); D.forEach((d, i) => { if (typeof d.q === 'string') X.push({ ...d, ins: nome, k: nome + '#' + i }); else for (const L of LL) X.push({ ins: nome, k: nome + '#' + i + L, L, tipo: d.tipo, tema: d.tema, q: d.q[L], attese: d.attese }); }); }
const parz = uscita + '.righe', R = fs.existsSync(parz) ? fs.readFileSync(parz, 'utf8').trim().split('\n').filter(Boolean).map(x => JSON.parse(x)) : [], fatte = new Set(R.map(r => r.k)), errori = [];
(async () => {
  for (const L of LL) {
    const Q = X.filter(d => d.L === L && !fatte.has(d.k)); if (!Q.length) continue; const b = await chromium.launch({ args: ['--no-sandbox', '--js-flags=--max-old-space-size=8192'] }), p = await b.newPage(); p.on('pageerror', e => errori.push(String(e)));
    await p.goto('file://' + path.resolve(pagina), { timeout: 600000, waitUntil: 'load' }); await p.waitForFunction('window.Joi653 && (Joi653.stato.pronto || Joi653.stato.errore)', null, { timeout: 600000 });
    for (const d of Q) {
      const q = d.attese || /[?？]\s*$/.test(d.q) ? d.q : d.q + '?', n0 = await p.evaluate(`document.querySelectorAll('#chat > *').length`), t = Date.now(); let scaduto = 0; await p.fill('#msgInput', q); await p.click('#btnSend');
      try { await p.waitForFunction(`document.querySelectorAll('#chat > *').length >= ${n0 + 2} && !document.getElementById('btnSend').disabled`, null, { timeout: 120000 }); } catch (e) { scaduto = 1; errori.push('tempo scaduto: ' + q); }
      const r = await p.evaluate(`(() => { const t = typeof lastJoiAnswer === 'string' ? lastJoiAnswer : '', k = typeof lastKnowledge !== 'undefined' ? lastKnowledge : null; return { testo: t, lingua: typeof lastLangInfo !== 'undefined' && lastLangInfo ? lastLangInfo.lang : null, ramo: typeof lastSmKind !== 'undefined' ? lastSmKind : null, noto: !!(k && (k.answered || k.sentences) || typeof lastMondo !== 'undefined' && lastMondo && t === lastMondo.testo), tipo: k ? k.tipo || k.kind || null : null, livello: k && k.livello || null, fiducia: k && k.fiducia !== undefined ? +(+k.fiducia).toFixed(4) : null, risposta: k && k.risposta || null, tok: JoiSFT.gettoni(t).map(w => w.replace(/^.{1,5}'(?=..)/, '')).join(' ') }; })()`);
      const num = (r.testo.match(/\d[\d.,\u00a0\u202f ]*/g) || []).flatMap(s => { const a = s.replace(/[\u00a0\u202f ]/g, '').replace(/[.,]$/, ''); return [parseFloat(a.replace(/,/g, '')), parseFloat(a.replace(/\./g, '').replace(',', '.'))]; });
      const ok = r.livello === 'ignota' ? false : d.attese ? d.attese.every(k => new RegExp(k, 'iu').test(r.testo)) : d.testi.some(t => (' ' + r.tok + ' ').includes(' ' + t + ' ')) || d.numeri.some(n => num.some(m => Math.abs(m - n) <= .03 * Math.abs(n)));
      const x = { ...d, ok, sec: (Date.now() - t) / 1000, scaduto, ...r }; delete x.tok; R.push(x); fs.appendFileSync(parz, JSON.stringify(x) + '\n');
    }
    await b.close(); console.log(L, 'fatte', Q.length, new Date().toISOString().slice(11, 19));
  }
  fs.writeFileSync(uscita, JSON.stringify({ pagina: path.basename(pagina), errori, R }, null, 1)); const S = {}; for (const r of R) { const s = S[r.ins + (r.tipo && r.attese ? ' ' + r.tipo : '')] ||= { n: 0, giuste: 0, livelli: {} }; s.n++; s.giuste += r.ok; const l = r.livello || (r.noto ? r.tipo || 'altro' : 'chat'), v = s.livelli[l] ||= [0, 0]; v[0]++; v[1] += r.ok; }
  for (const k in S) console.log(k, S[k].giuste + '/' + S[k].n, JSON.stringify(S[k].livelli)); console.log('errori', errori.length, errori.slice(0, 3));
})();
