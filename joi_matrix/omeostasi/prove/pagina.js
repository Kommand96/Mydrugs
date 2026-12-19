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
  await p.waitForFunction('window.joiStato && window.joiStato.pronto', null, { timeout: 180000 });
  console.log(`pronto in ${((Date.now() - t0) / 1000).toFixed(1)} s (modulo + risorse + riscaldamento di 600 s)`);
  console.log(await p.textContent('#log'));

  await p.click('#bParti');
  const attesa = MIN * 60;
  const t1 = Date.now();
  await p.waitForTimeout(attesa * 1000);
  const s = await p.evaluate('window.joiStato');
  const reale = (Date.now() - t1) / 1000;
  console.log(`dopo ${reale.toFixed(1)} s reali: t fisiologico ${s.t.toFixed(1)} s, ${s.decisioni} decisioni`);
  console.log(`rapporto tempo fisiologico / tempo reale = ${(s.t - 600) / reale >= 0 ? ((s.t - 600) / reale).toFixed(3) : '?'}  (deve essere 1,000)`);
  console.log('tabella:\n' + (await p.textContent('#tab')).replace(/\n{2,}/g, '\n'));
  console.log('ultime righe:\n' + (await p.textContent('#log')).split('\n').slice(-8).join('\n'));
  if (s.errore) console.log('ERRORE dal worker: ' + s.errore);
  if (errori.length) console.log('errori di pagina:\n' + errori.join('\n'));
  else console.log('nessun errore di pagina');
  await b.close();
})();
