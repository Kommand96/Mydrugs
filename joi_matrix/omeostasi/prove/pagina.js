// Joi 6.5.3 — prova della pagina dell'omeostasi in un browser vero (Chromium headless). GPL-3.0.
// Uso: node pagina.js <pagina.html> [minuti di tempo reale]
'use strict';
const { chromium } = require('playwright');
const pagina = process.argv[2], MIN = parseFloat(process.argv[3] || '1');

(async () => {
  const b = await chromium.launch({ args: ['--no-sandbox'] });
  const p = await b.newPage();
  const errori = [];
  p.on('pageerror', (e) => errori.push(String(e)));
  p.on('console', (m) => { if (m.type() === 'error') errori.push('console: ' + m.text()); });
  await p.goto('file://' + pagina);
  const t0 = Date.now();
  await p.click('#bAvvia');
  await p.waitForFunction('window.joiStato && window.joiStato.pronto', null, { timeout: 300000 });
  console.log(`pronto in ${((Date.now() - t0) / 1000).toFixed(1)} s (modulo + risorse + riscaldamento di 600 s)`);
  console.log(await p.textContent('#log'));

  // Il rapporto fra tempo fisiologico e tempo reale, misurato fra due campioni (il worker manda un
  // rapporto solo a ogni decisione, cioe' ogni 10 s: prendere t all'avvio falserebbe il conto).
  const a0 = await p.evaluate('window.joiStato.t'); const r0 = Date.now();
  await p.waitForTimeout(MIN * 60 * 1000);
  const s = await p.evaluate('window.joiStato');
  const reale = (Date.now() - r0) / 1000;
  console.log(`dopo ${reale.toFixed(1)} s reali: t fisiologico da ${a0.toFixed(0)} a ${s.t.toFixed(0)} s, ${s.decisioni} decisioni`);
  console.log(`rapporto tempo fisiologico / tempo reale = ${((s.t - a0) / reale).toFixed(3)}  (deve essere 1,000)`);
  console.log('tabella:\n' + (await p.textContent('#tab')).replace(/\n{2,}/g, '\n'));
  console.log('ultime righe:\n' + (await p.textContent('#log')).split('\n').slice(-8).join('\n'));
  console.log('riga di diagnostica: ' + (await p.textContent('#vLinea')));
  await p.click('#bComeStai');
  await p.waitForTimeout(200);
  console.log('«come stai?» -> ' + (await p.evaluate("Joi653.rispondi('come stai?')")));
  if (s.errore) console.log('ERRORE dal worker: ' + s.errore);
  if (errori.length) console.log('errori di pagina:\n' + errori.join('\n'));
  else console.log('nessun errore di pagina');
  await b.close();
})();
