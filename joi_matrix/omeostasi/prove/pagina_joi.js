// Joi 6.5.3 — prova della pagina VERA di Joi in Chromium headless. GPL-3.0.
// Carica la pagina unica, aspetta che il corpo fisiologico sia acceso, le scrive «come stai?» e
// guarda che non ci siano errori. Uso: node pagina_joi.js <pagina.html> [minuti di tempo reale]
'use strict';
const { chromium } = require('playwright');
const pagina = process.argv[2], MIN = parseFloat(process.argv[3] || '2');

(async () => {
  const b = await chromium.launch({ args: ['--no-sandbox', '--js-flags=--max-old-space-size=8192'] });
  const p = await b.newPage();
  const errori = [];
  p.on('pageerror', (e) => errori.push('pageerror: ' + String(e)));
  p.on('console', (m) => { if (m.type() === 'error') errori.push('console: ' + m.text().slice(0, 300)); });
  const t0 = Date.now();
  await p.goto('file://' + pagina, { timeout: 600000, waitUntil: 'load' });
  console.log(`pagina caricata in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  console.log('titolo: ' + (await p.title()).slice(0, 80) + '…');
  console.log('h1: ' + (await p.textContent('h1')));

  await p.waitForFunction('window.Joi653 && (Joi653.stato.pronto || Joi653.stato.errore)', null, { timeout: 600000 });
  console.log(`corpo fisiologico pronto in ${((Date.now() - t0) / 1000).toFixed(1)} s dal caricamento`);
  const st0 = await p.evaluate('({ pronto: Joi653.stato.pronto, errore: Joi653.stato.errore, variabili: Joi653.stato.variabili, comportamenti: Joi653.stato.comportamenti })');
  console.log('pronto=' + st0.pronto + (st0.errore ? '  ERRORE: ' + st0.errore : ''));
  console.log('variabili: ' + (st0.variabili || []).join(', '));
  console.log('comportamenti: ' + (st0.comportamenti || []).join(', '));

  const a0 = await p.evaluate('Joi653.stato.t'); const r0 = Date.now();
  await p.waitForTimeout(MIN * 60 * 1000);
  const s = await p.evaluate('({ t: Joi653.stato.t, decisioni: Joi653.stato.decisioni, azione: Joi653.stato.azione, spinta: Joi653.stato.spinta, errore: Joi653.stato.errore })');
  const reale = (Date.now() - r0) / 1000;
  console.log(`tempo fisiologico da ${a0.toFixed(0)} a ${s.t.toFixed(0)} s in ${reale.toFixed(1)} s reali` +
    `  ->  rapporto ${((s.t - a0) / reale).toFixed(3)}`);
  console.log('riga di diagnostica: ' + await p.evaluate('Joi653.linea()'));

  // il dialogo: «come stai?» deve passare per Joi653 prima del resto
  await p.fill('#msgInput', 'come stai?');
  await p.click('#btnSend');
  await p.waitForTimeout(4000);
  const ultime = await p.evaluate(`[...document.querySelectorAll('#chat > *')].slice(-2).map(e => e.className + ' :: ' + e.textContent.trim().slice(0, 300))`);
  console.log('ultimi due messaggi in chat:\n  ' + ultime.join('\n  '));
  console.log('Joi653.rispondi(\'come stai?\'): ' + JSON.stringify(await p.evaluate("Joi653.rispondi('come stai?')")));
  console.log('la vista del Brain e\' arrivata: ' + JSON.stringify(await p.evaluate('Joi653.stato.brain || null')));

  // il pannello della diagnostica deve portare la riga del corpo fisiologico
  const diag = await p.evaluate(`(() => { try { renderDiag(); } catch (e) {} 
    const g = document.getElementById('diagGrid') || document.getElementById('diagBody') || document.getElementById('diag');
    const t = g ? g.textContent : ''; const i = t.indexOf('corpo fisiologico');
    return i < 0 ? 'RIGA ASSENTE dal pannello' : t.slice(Math.max(0, i - 70), i + 120); })()`);
  console.log('pannello di diagnostica: …' + diag.replace(/\s+/g, ' '));
  // regressione: le risposte della 6.5 e della 6.5.2 devono essere ancora al loro posto
  for (const d of ['quanto sei alta?', 'come vanno le tue previsioni?', 'come è fatta la tua memoria?']) {
    const r = await p.evaluate(`(() => { const f = (typeof joiCorpo65 === 'function' && joiCorpo65(${JSON.stringify(d)}))
      || (typeof joiMemoria65Risposta === 'function' && joiMemoria65Risposta(${JSON.stringify(d)}))
      || (typeof J65P !== 'undefined' && J65P.rispondi(${JSON.stringify(d)})); 
      return f ? (f.testo || String(f)).slice(0, 90) : 'NIENTE'; })()`);
    console.log(`  «${d}» -> ${r}`);
  }
  const salvato = await p.evaluate(`(() => { try { const k = Object.keys(localStorage).find(x => x.toLowerCase().includes('joi'));
      if (!k) return 'nessuna chiave joi in localStorage';
      const o = JSON.parse(localStorage.getItem(k)); 
      return k + ' -> ' + Object.keys(o).filter(x => /previsione65|memoria65|omeostasi653|brain|genome/.test(x)).join(', '); } catch (e) { return 'errore: ' + e.message; } })()`);
  console.log('salvataggio: ' + salvato);
  if (s.errore) console.log('ERRORE dal worker: ' + s.errore);
  console.log(errori.length ? 'ERRORI DI PAGINA:\n' + errori.slice(0, 10).join('\n') : 'nessun errore di pagina');
  await b.close();
})();
