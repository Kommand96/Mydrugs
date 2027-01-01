// Prova nel browser della memoria HRR di Joi 6.5: conversazione, correzioni, sonno, salvataggio e ripristino.
// Uso: node fumo_memoria65.js pagina.html cartella_uscita
const { chromium } = require('playwright'); const fs = require('fs');
const F = process.argv[2], OUT = process.argv[3];
const ready = pg => pg.waitForFunction("document.getElementById('btnSend') && !document.getElementById('btnSend').disabled", null, { timeout: 600000 });
async function ask(pg, q) {
  const n = await pg.$$eval('#chat .msg.ai', e => e.length);
  const t0 = Date.now();
  await pg.fill('#msgInput', q); await pg.click('#btnSend');
  await pg.waitForFunction((n) => document.querySelectorAll('#chat .msg.ai').length > n && !document.getElementById('btnSend').disabled, n, { timeout: 120000 });
  const t = await pg.$$eval('#chat .msg.ai', e => e[e.length - 1].firstChild.textContent);
  return { q, t, ms: Date.now() - t0 };
}
(async () => {
  const log = { errori: [], turni: [] };
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1300, height: 900 } });
  let pg = await ctx.newPage();
  pg.on('pageerror', e => log.errori.push(String(e)));
  let t0 = Date.now();
  await pg.goto('file://' + F, { timeout: 600000 }); await ready(pg);
  log.pronta_s = (Date.now() - t0) / 1000;
  log.avvio = await pg.evaluate(() => joiMemoria65 ? joiMemoria65.statistiche() : String(j65MemoriaErrore));
  const conv = ['Ciao', 'Mi piace la pizza', 'Abito a Torino', 'Oggi ho portato il cane dal veterinario', 'Non mi piace il freddo', 'Adoro la montagna',
    'Cosa mi piace?', 'Cosa non mi piace?', 'Dove vivo?', 'Abbiamo parlato del cane?', 'Abbiamo mai parlato di astronomia?', 'Cosa ricordi di me?',
    'Cosa sai di te?', 'Ora abito a Milano', 'Dove abito?', 'Non mi piace più la pizza', 'Cosa mi piace?', 'Il mio cane si chiama Rex',
    'I cani sono animali?', 'Com\'è fatta la tua memoria?'];
  for (const q of conv) { const r = await ask(pg, q); r.memoria = await pg.evaluate(() => memoriaLine()); log.turni.push(r); }
  log.sonno = await pg.evaluate(() => { const r = sonno('prova'); return r ? r.lines : null; });
  log.dopo_sonno = await ask(pg, 'Cosa ricordi di me?');
  await pg.evaluate(() => saveAll()); await pg.waitForTimeout(3000);
  await pg.evaluate(() => saveInFlight);
  log.prima_ricarica = await pg.evaluate(() => joiMemoria65.statistiche());
  await pg.close();
  pg = await ctx.newPage(); pg.on('pageerror', e => log.errori.push(String(e)));
  t0 = Date.now(); await pg.goto('file://' + F, { timeout: 600000 }); await ready(pg); log.ricarica_s = (Date.now() - t0) / 1000;
  log.dopo_ricarica = await pg.evaluate(() => joiMemoria65 ? joiMemoria65.statistiche() : String(j65MemoriaErrore));
  for (const q of ['Dove abito?', 'Cosa non mi piace?', 'Abbiamo parlato del veterinario?']) log.turni.push(Object.assign(await ask(pg, q), { dopoRicarica: true }));
  await pg.evaluate(() => { const d = document.getElementById('diag'); if (d && d.tagName === 'DETAILS') d.open = true; });
  await pg.screenshot({ path: OUT + '/fumo_memoria.png', fullPage: false });
  await browser.close();
  fs.writeFileSync(OUT + '/fumo_memoria65.json', JSON.stringify(log, null, 1));
  for (const r of log.turni) console.log((r.dopoRicarica ? '[ricarica] ' : '') + r.q + ' -> ' + r.t + '  (' + r.ms + ' ms)');
  console.log('sonno:', log.sonno && log.sonno.filter(l => /memoria HRR/.test(l)));
  console.log('pronta', log.pronta_s, 's; ricarica', log.ricarica_s, 's; errori', log.errori);
  console.log('prima', JSON.stringify(log.prima_ricarica), '\ndopo', JSON.stringify(log.dopo_ricarica));
})();
