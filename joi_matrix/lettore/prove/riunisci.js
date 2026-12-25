/* Joi 6.5.9 — prova della consegna: apre in Chromium la pagina che riunisce le parti, le sceglie, salva il file e ne stampa byte e sha256. GPL-3.0.
 * Uso: node riunisci.js <cartella delle parti> <nome breve, es. Joi_6_5_9> <file salvato>      Serve libero su disco almeno il doppio del peso della pagina; con - al posto del file non se ne tiene copia e basta una volta. */
'use strict'; const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), crypto = require('crypto'); const [cartella, nome, uscita] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ acceptDownloads: true }), errori = []; p.on('pageerror', e => errori.push(String(e))); p.setDefaultTimeout(1500000); await p.goto('file://' + path.resolve(cartella, nome + '_riunisci.html'));
  const parti = fs.readdirSync(cartella).filter(f => f.startsWith(nome + '.zip.')).sort().map(f => path.resolve(cartella, f)), t = Date.now(), scarico = p.waitForEvent('download'); await p.setInputFiles('#f', parti);
  p.waitForFunction(() => document.getElementById('s').className === 'no').then(async () => { console.log('non riuscito:', await p.textContent('#s')); process.exit(1); }).catch(() => {});
  const d = await scarico, file = uscita === '-' ? await d.path() : uscita; if (uscita !== '-') await d.saveAs(uscita); const h = crypto.createHash('sha256'); for await (const x of fs.createReadStream(file)) h.update(x);
  console.log('parti', parti.length, '· nome', d.suggestedFilename(), '·', fs.statSync(file).size, 'byte · sha256', h.digest('hex'), '·', Math.round((Date.now() - t) / 1000), 's ·', (await p.textContent('#s')).slice(0, 60), '· errori', errori.length); await b.close();
})();
