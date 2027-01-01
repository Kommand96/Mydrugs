// Prova di migrazione 6.5 -> 6.5.1 nel browser vero: stesso profilo (stessa IndexedDB di file://), prima la pagina 6.5
// (due messaggi, poi salvataggio), poi la 6.5.1: il Brain deve ripartire a 512 neuroni e il resto (nome dal dialogo, memoria)
// deve restare; dopo un altro messaggio e una ricarica il Brain a 512 neuroni deve essere ripristinato, non ricreato.
// Uso: node prova_migrazione651.js pagina65.html pagina651.html uscita.json
const { chromium } = require('playwright'); const fs = require('fs'); const os = require('os'); const path = require('path');
const [P0, P1, OUT] = process.argv.slice(2);
(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'joi651-'));
  const ctx = await chromium.launchPersistentContext(dir, {});
  const errori = []; const R = {};
  const apri = async (F) => { const pg = await ctx.newPage(); pg.on('pageerror', e => errori.push(String(e)));
    await pg.goto('file://' + F, { timeout: 900000 });
    await pg.waitForFunction("document.getElementById('btnSend') && !document.getElementById('btnSend').disabled", null, { timeout: 900000 }); return pg; };
  const ask = async (pg, q) => { const n = await pg.$$eval('#chat .msg.ai', e => e.length); await pg.fill('#msgInput', q); await pg.click('#btnSend');
    await pg.waitForFunction(n => document.querySelectorAll('#chat .msg.ai').length > n && !document.getElementById('btnSend').disabled, n, { timeout: 120000 });
    return pg.$$eval('#chat .msg.ai', e => e[e.length - 1].firstChild.textContent); };
  const stato = pg => pg.evaluate(() => ({ d: brain.d, m: brain.inputDim, t: brain.t, ricreato: typeof brainRicreato651 !== 'undefined' ? brainRicreato651 : null,
    finito: brain.s.every(Number.isFinite) }));
  let pg = await apri(P0);
  R.v65_a = await ask(pg, 'ciao, mi chiamo Luca'); R.v65_b = await ask(pg, 'mi piace la pizza');
  R.v65 = await stato(pg); await pg.evaluate(() => saveAll()); await pg.waitForTimeout(3000); await pg.close();
  pg = await apri(P1);
  R.v651_dopo_migrazione = await stato(pg);
  R.v651_nome = await ask(pg, 'come mi chiamo?'); R.v651_gusti = await ask(pg, 'cosa mi piace?');
  const t0 = Date.now(); R.v651_risposta = await ask(pg, 'oggi sono andato al mare con mia sorella'); R.ms_turno = Date.now() - t0;
  R.v651_dopo_turni = await stato(pg); await pg.evaluate(() => saveAll()); await pg.waitForTimeout(3000); await pg.close();
  pg = await apri(P1);
  R.v651_ricarica = await stato(pg); await pg.close();
  await ctx.close(); fs.rmSync(dir, { recursive: true, force: true });
  R.errori = errori; R.ok = R.v65.d < 41 && R.v651_dopo_migrazione.d === 512 && R.v651_dopo_migrazione.ricreato === true && /Luca/.test(R.v651_nome)
    && R.v651_ricarica.ricreato === false && R.v651_ricarica.t === R.v651_dopo_turni.t && R.v651_ricarica.finito && !errori.length;
  console.log(JSON.stringify(R, null, 1)); fs.writeFileSync(OUT, JSON.stringify(R, null, 1));
})().catch(e => { console.error(e); process.exit(1); });
