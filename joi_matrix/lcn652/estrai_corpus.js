// Joi 6.5.2, LCN: estrae dalla pagina vera (Chromium) il corpus della rete a level crossing già diviso in chunk, come lo usa la
// pagina (lcnConsCorpus + lcnEnc): righe del corpus preinstallato (Common Voice 21.0 it, train, CC0) con almeno 3 parole;
// le ultime 2.000 sono tenute da parte (le prime 1.000 sviluppo, le ultime 1.000 test della 6.1.2, mai usato), il resto addestra.
// Salva anche LCN61_DATA (stato e parametri della rete della pagina). Uso: node estrai_corpus.js pagina.html cartella
const { chromium } = require('playwright'); const fs = require('fs');
const [F, OUT] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); const pg = await (await b.newContext()).newPage();
  await pg.goto('file://' + F, { timeout: 900000 });
  await pg.waitForFunction("document.getElementById('btnSend') && !document.getElementById('btnSend').disabled", null, { timeout: 900000 });
  await pg.waitForFunction(async () => { const r = await idbGet('dataset'); return !!(r && r.text); }, null, { timeout: 900000, polling: 2000 });
  const R = await pg.evaluate(async () => {
    const rec = await idbGet('dataset'); const lines = [];
    for (const line of rec.text.split('\n')) { const w = line.toLowerCase().replace(/[.,;:!?()"“”]/g, ' ').split(/\s+/).filter(Boolean); if (w.length < 3) continue; lines.push(line); }
    const t0 = performance.now(); const enc = lines.map(lcnEnc);
    return { n: lines.length, ms: performance.now() - t0, enc, data: LCN61_DATA };
  });
  fs.mkdirSync(OUT, { recursive: true });
  const held = R.enc.slice(-2000);
  fs.writeFileSync(OUT + '/corpus_lcn.json', JSON.stringify({ nota: 'righe del corpus della pagina divise in chunk [livello, parole] (lcnEnc)', train: R.enc.slice(0, -2000), dev: held.slice(0, 1000), test: held.slice(1000) }));
  fs.writeFileSync(OUT + '/lcn61_data_pagina.json', JSON.stringify(R.data));
  console.log('righe', R.n, 'ms', Math.round(R.ms), 'train', R.n - 2000);
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
