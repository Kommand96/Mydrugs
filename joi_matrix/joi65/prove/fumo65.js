// Prova di fumo di Joi 6.5 nel browser vero (Chromium, file://): caricamento, dialogo, comandi del corpo,
// pannello Corpo (WebAssembly nel worker, movimento), Aspetto (WebGL2), Biologia, Modello fisico.
const { chromium } = require('playwright');
const F = process.argv[2], OUT = process.argv[3] || '/home/user/joi65/prove';
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1300, height: 900 }, acceptDownloads: true });
  const pg = await ctx.newPage();
  const errori = [];
  pg.on('pageerror', e => errori.push('pageerror: ' + e.message));
  pg.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errori.push(m.type() + ': ' + m.text().slice(0, 300)); });
  let t0 = Date.now();
  await pg.goto('file://' + F, { timeout: 600000 });
  await pg.waitForFunction("document.getElementById('btnSend') && !document.getElementById('btnSend').disabled", null, { timeout: 600000 });
  console.log('pronta in', (Date.now() - t0) / 1000, 's');
  const ask = async q => {
    const n = await pg.$$eval('#chat .msg.ai', e => e.length);
    await pg.fill('#msgInput', q); await pg.click('#btnSend');
    await pg.waitForFunction(n => document.querySelectorAll('#chat .msg.ai').length > n && !document.getElementById('btnSend').disabled, n, { timeout: 120000 });
    return pg.$$eval('#chat .msg.ai', e => e[e.length - 1].firstChild.textContent);
  };
  for (const q of ['ciao, mi chiamo Luca', 'i cani possono volare?', 'quanto sei alta?', 'di che colore sono i tuoi occhi?', 'quanti muscoli hai?'])
    console.log('>', q, '\n ', await ask(q));
  await pg.click('#btnCorpo');
  // aspetto
  t0 = Date.now();
  const fa = pg.frameLocator('.j65Vista[data-s="aspetto"] iframe');
  const frA = () => pg.frames().find(f => f.url().startsWith('about:srcdoc') && f.parentFrame() === pg.mainFrame());
  await pg.waitForFunction(() => { const f = document.querySelector('.j65Vista[data-s="aspetto"] iframe'); return f && f.contentWindow && (f.contentWindow.__fatto || f.contentWindow.__errore); }, null, { timeout: 1800000, polling: 2000 });
  console.log('aspetto:', await pg.evaluate(() => { const w = document.querySelector('.j65Vista[data-s="aspetto"] iframe').contentWindow; return w.__errore || w.document.getElementById('stato').textContent; }), (Date.now() - t0) / 1000, 's');
  await pg.screenshot({ path: OUT + '/fumo_aspetto.png' });
  // corpo: un movimento dal dialogo
  await pg.click('#j65Chiudi');
  console.log('> fai uno squat\n ', await ask('fai uno squat'));
  t0 = Date.now();
  const cw = "document.querySelector('.j65Vista[data-s=\"corpo\"] iframe').contentWindow";
  await pg.waitForFunction(cw + ".joiCorpo && " + cw + ".joiCorpo.stato().pronto || " + cw + ".__errore", null, { timeout: 900000, polling: 1000 });
  console.log('corpo pronto in', (Date.now() - t0) / 1000, 's:', await pg.evaluate(cw + ".document.getElementById('stato').textContent"));
  await pg.waitForTimeout(3000);
  await pg.screenshot({ path: OUT + '/fumo_corpo_movimento.png' });
  await pg.waitForFunction(cw + ".joiCorpo.stato().ultimoEsito", null, { timeout: 900000, polling: 1000 });
  console.log('esito:', JSON.stringify(await pg.evaluate(cw + ".joiCorpo.stato().ultimoEsito")));
  console.log('misure:', await pg.evaluate(cw + ".document.getElementById('misure').textContent"));
  // deformazione: GPU = CPU? (un vertice della pelle e uno dei capelli nella posa corrente)
  await pg.screenshot({ path: OUT + '/fumo_corpo_fine.png' });
  // biologia e modello
  await pg.click('#j65Schede button[data-s="biologia"]');
  await pg.waitForTimeout(1500);
  await pg.screenshot({ path: OUT + '/fumo_biologia.png' });
  console.log('biologia: tabelle', await pg.$$eval('.j65Vista[data-s="biologia"] table', t => t.length));
  await pg.click('#j65Schede button[data-s="modello"]');
  const [dl] = await Promise.all([pg.waitForEvent('download', { timeout: 120000 }), pg.click('button[data-f="j65_modello_corpo"]')]);
  const p = OUT + '/' + dl.suggestedFilename(); await dl.saveAs(p); console.log('scaricato', p);
  await pg.click('#j65Chiudi');
  console.log('chat sys:', await pg.$$eval('#chat .msg.sys', e => e.slice(-2).map(x => x.textContent)));
  console.log('errori/avvisi:', errori.length); errori.slice(0, 15).forEach(e => console.log('  ', e));
  await b.close();
})().catch(e => { console.error('FALLITA', e); process.exit(1); });
