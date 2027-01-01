// Prova nel browser del sé predittore di Joi 6.5: gnomon (in JavaScript), previsioni, valutazioni, memoria HRR, stile, salvataggio.
// Uso: node fumo_previsione65.js pagina.html cartella_uscita
const { chromium } = require('playwright'); const fs = require('fs');
const F = process.argv[2], OUT = process.argv[3];
const ready = pg => pg.waitForFunction("document.getElementById('btnSend') && !document.getElementById('btnSend').disabled", null, { timeout: 600000 });
const gnomonPronto = pg => pg.waitForFunction("typeof J65P !== 'undefined' && (J65P.stato().pronto || J65P.stato().errore)", null, { timeout: 600000 });
async function ask(pg, q) {
  const n = await pg.$$eval('#chat .msg.ai', e => e.length);
  const t0 = Date.now();
  await pg.fill('#msgInput', q); await pg.click('#btnSend');
  await pg.waitForFunction((n) => document.querySelectorAll('#chat .msg.ai').length > n && !document.getElementById('btnSend').disabled, n, { timeout: 120000 });
  const t = await pg.$$eval('#chat .msg.ai', e => e[e.length - 1].firstChild.textContent);
  return { q, t, ms: Date.now() - t0 };
}
(async () => {
  const log = { errori: [], avvisi: [], turni: [] };
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1300, height: 900 } });
  let pg = await ctx.newPage();
  const ascolta = p => { p.on('pageerror', e => log.errori.push(String(e))); p.on('console', m => { if (m.type() === 'warning' || m.type() === 'error') log.avvisi.push(m.text().slice(0, 300)); }); };
  ascolta(pg);
  let t0 = Date.now();
  await pg.goto('file://' + F, { timeout: 600000 }); await ready(pg);
  log.pronta_s = (Date.now() - t0) / 1000;
  await gnomonPronto(pg);
  log.gnomon_s = (Date.now() - t0) / 1000;
  log.avvio = await pg.evaluate(() => J65P.stato());
  const conv = ['Ciao', 'Mi piace la montagna', 'Sì, esatto!', 'Oggi ho camminato molto in montagna', 'No, non è vero', 'Che cosa pensi del mare?',
    'Interessante, grazie', 'Il mare d\'inverno è bellissimo', 'Ma che dici?', 'Raccontami qualcosa', 'Bello!', 'Le stelle di notte mi fanno pensare',
    'Hai ragione', 'Il tempo passa in fretta', 'Non ha senso', 'Oggi sono molto felice, ho superato l\'esame', 'Sono un po\' triste e stanca',
    'Thank you so much, that is wonderful', 'Come vanno le tue previsioni?'];
  for (const q of conv) {
    const r = await ask(pg, q);
    r.se = await pg.evaluate(() => { const s = J65P.stato(); return s.ultimo ? { previsti: s.ultimo.previsti, reali: s.ultimo.reali, accoglienza: s.ultimo.accoglienza, registro: s.ultimo.registro, ramo: s.ultimo.ramo,
      gnomon: s.ultimo.valutazione && Object.fromEntries(Object.entries(s.ultimo.valutazione).map(([k, v]) => [k, { errori: v.errori, vantaggio: +v.vantaggio.toFixed(3), stato: v.stato_valutazione }])), hrr: s.ultimo.hrr } : null; });
    r.predErrSelf = await pg.evaluate(() => brain.predErrSelf);
    log.turni.push(r);
  }
  log.linea = await pg.evaluate(() => J65P.linea());
  log.riassunto = await pg.evaluate(() => J65P.riassunto());
  log.hrr = await pg.evaluate(() => {
    const M = joiMemoria65, out = {};
    for (const g of Object.keys(M.indice)) if (g.endsWith('|risultato_previsione')) for (const o of Object.keys(M.indice[g])) {
      const s = g.split('|')[0], v = M.valoreRisultato(s, o), e = M.indice[g][o];
      out[s + ' → ' + o] = { media: +v.media.toFixed(3), varianza: +v.varianza.toExponential(2), n: v.n, peso: e.w, classe: e.classe };
    }
    return { risultati: out, statistiche: M.statistiche() };
  });
  log.stile = await pg.evaluate(() => Object.fromEntries(['conversazionale', 'naturale', 'aforisma'].map(r => [r, J65P.fattoreStile(r)])));
  log.WpredSelf = await pg.evaluate(() => ({ nelBrain: 'WpredSelf' in brain, nelSalvataggio: JSON.stringify(serializeAll()).includes('WpredSelf') }));
  log.byte_salvataggio_previsione = await pg.evaluate(() => JSON.stringify(J65P.serializza()).length);
  log.vista = await pg.evaluate(() => (JSON.stringify(J65P.serializza()).match(/"(k|d)":\d+/g) || []).slice(0, 4));
  log.sonno = await pg.evaluate(() => { const r = sonno('prova'); return r ? r.lines.filter(l => /memoria HRR/.test(l)) : null; });
  await pg.evaluate(() => saveAll()); await pg.waitForTimeout(3000);
  await pg.evaluate(() => saveInFlight);
  log.prima_ricarica = await pg.evaluate(() => ({ turni: J65P.stato().turni, riassunto: J65P.riassunto() }));
  await pg.close();
  pg = await ctx.newPage(); ascolta(pg);
  t0 = Date.now(); await pg.goto('file://' + F, { timeout: 600000 }); await ready(pg); await gnomonPronto(pg); log.ricarica_s = (Date.now() - t0) / 1000;
  for (const q of ['Ciao di nuovo', 'Sì, proprio così']) log.turni.push(Object.assign(await ask(pg, q), { dopoRicarica: true }));
  log.dopo_ricarica = await pg.evaluate(() => ({ turni: J65P.stato().turni, riassunto: J65P.riassunto(), ultimo: J65P.stato().ultimo && J65P.stato().ultimo.valutazione ? Object.keys(J65P.stato().ultimo.valutazione) : null }));
  await pg.evaluate(() => { const d = document.getElementById('diag'); if (d && d.tagName === 'DETAILS') d.open = true; });
  await pg.screenshot({ path: OUT + '/fumo_previsione.png', fullPage: false });
  await browser.close();
  fs.writeFileSync(OUT + '/fumo_previsione65.json', JSON.stringify(log, null, 1));
  for (const r of log.turni) console.log((r.dopoRicarica ? '[ricarica] ' : '') + r.q + ' -> ' + r.t.slice(0, 90) + '  (' + r.ms + ' ms)' + (r.se ? ' | acc ' + r.se.accoglienza.toFixed(2) + ' emo ' + r.se.reali.emozione.toFixed(2) + ' esito ' + r.se.reali.esito + ' ' + r.se.registro + ' gnomon ' + (r.se.gnomon ? 'sì' : 'no') : ''));
  console.log('linea:', log.linea);
  console.log('hrr:', JSON.stringify(log.hrr.risultati));
  console.log('stile:', JSON.stringify(log.stile), 'WpredSelf:', JSON.stringify(log.WpredSelf));
  console.log('pronta', log.pronta_s, 's; gnomon', log.gnomon_s, 's (', log.avvio.msAvvio, 'ms ); ricarica', log.ricarica_s, 's');
  console.log('prima', JSON.stringify(log.prima_ricarica.turni), 'dopo', JSON.stringify(log.dopo_ricarica.turni), JSON.stringify(log.dopo_ricarica.ultimo));
  console.log('errori', log.errori, '\navvisi', log.avvisi.slice(0, 15));
})();
