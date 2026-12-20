// Joi 6.5.4 — prova della pagina VERA in Chromium headless. GPL-3.0.
// Uso: node pagina_joi.js <pagina.html> <uscita.json>
// Funziona anche sulla 6.5.3 (senza Joi654): le risposte sul mondo delle due pagine si confrontano poi con
// confronta_pagine.js, e devono essere identiche.
'use strict';
const { chromium } = require('playwright');
const fs = require('fs');
const [pagina, uscita] = process.argv.slice(2);
const MONDO = ['i cani possono volare?', 'i gatti hanno la coda?', 'il ghiaccio è freddo?', 'i pesci vivono nell\'acqua?',
  'le balene sono pesci?', 'se un cane avesse le ali potrebbe volare?', 'il fuoco è caldo?', 'un pinguino è un uccello?',
  'le mucche mangiano carne?', 'i bambini possono guidare?', 'le rose hanno le spine?', 'un pomodoro è un frutto?',
  'i serpenti hanno le zampe?', 'il latte è bianco?', 'le formiche sono più grandi degli elefanti?'];
const CHAT = ['giochiamo alle facce', 'occhiali', 'sì', 'la seconda', 'mostrami i calcoli', 'tocca a me', 'cappello', 'esatto',
  'no', 'la prima', 'basta giocare', 'cosa vuol dire alcuni?', 'se dico spesso intendo sempre?', 'mi piace il caffè', 'adoro la pizza',
  'quanto mi piace il caffè?', 'quanto mi piace la pizza?', 'i gatti hanno la coda?', 'perché hai detto sì?',
  'un pomodoro è un frutto?', 'quanto eri sicura?', "cos'è l'rsa?", 'come stai?', 'quanto sei alta?', 'ciao, come ti chiami?'];

(async () => {
  const b = await chromium.launch({ args: ['--no-sandbox', '--js-flags=--max-old-space-size=8192'] });
  const p = await b.newPage();
  const errori = [];
  p.on('pageerror', (e) => errori.push('pageerror: ' + String(e)));
  p.on('console', (m) => { if (m.type() === 'error') errori.push('console: ' + m.text().slice(0, 300)); });
  const t0 = Date.now(), R = { pagina, errori };
  await p.goto('file://' + pagina, { timeout: 600000, waitUntil: 'load' });
  R.caricata = (Date.now() - t0) / 1000;
  R.titolo = (await p.title()).slice(0, 90); R.h1 = await p.textContent('h1');
  await p.waitForFunction('window.Joi653 && (Joi653.stato.pronto || Joi653.stato.errore)', null, { timeout: 600000 });
  R.prontaDopo = (Date.now() - t0) / 1000;
  R.ha654 = await p.evaluate('typeof window.Joi654 !== "undefined"');

  // 1. le risposte sul mondo, direttamente dal motore (devono essere identiche fra 6.5.3 e 6.5.4)
  R.mondo = await p.evaluate(`(${JSON.stringify(MONDO)}).map(q => { const M = joiMondo(); const r = M && M.rispondi(q);
    return { q, testo: r && r.testo, p: r && r.p, enunciato: r && r.enunciato }; })`);
  // e nelle altre lingue (lingue64.js usa lo stesso parlante)
  R.lingue = await p.evaluate(`(() => { const out = []; for (const [l, q] of [['en', 'can dogs fly?'], ['es', '¿los gatos tienen cola?'], ['fr', 'les poissons vivent-ils dans l\\'eau ?'], ['de', 'können hunde fliegen?']]) {
    try { const M = joiMondoML(l); const r = M && M.rispondi(q); out.push({ l, q, testo: r && r.testo }); } catch (e) { out.push({ l, q, errore: String(e) }); } } return out; })()`);

  // 2. la chat vera, dal campo di testo
  if (R.ha654) await p.evaluate('Joi654._seme(7)');
  R.chat = [];
  for (const f of CHAT) {
    const n0 = await p.evaluate(`document.querySelectorAll('#chat > *').length`);
    await p.fill('#msgInput', f); await p.click('#btnSend');
    try { await p.waitForFunction(`document.querySelectorAll('#chat > *').length >= ${n0 + 2}`, null, { timeout: 20000 }); } catch (e) {}
    await p.waitForTimeout(300);
    const ultimo = await p.evaluate(`(() => { const v = [...document.querySelectorAll('#chat > *')]; const e = v[v.length - 1]; return e ? e.textContent.trim() : ''; })()`);
    const atto = await p.evaluate('typeof lastDialogo !== "undefined" && lastDialogo ? lastDialogo.atto : null');
    R.chat.push({ f, atto, risposta: ultimo.slice(0, 700) });
  }
  // 3. diagnostica e salvataggio
  R.diagnostica = await p.evaluate(`(() => { try { renderDiag(); } catch (e) {}
    const g = document.getElementById('diagGrid') || document.getElementById('diagBody') || document.getElementById('diag');
    const t = g ? g.textContent : ''; const i = t.indexOf('pragmatica');
    return i < 0 ? 'RIGA ASSENTE' : t.slice(i, i + 260).replace(/\\s+/g, ' '); })()`);
  R.salvataggio = await p.evaluate(`(() => { try { const o = serializeAll(); return { chiavi: Object.keys(o).filter(k => /rsa654|omeostasi653|previsione65/.test(k)), rsa654: o.rsa654 || null }; } catch (e) { return 'errore: ' + e.message; } })()`);
  fs.writeFileSync(uscita, JSON.stringify(R, null, 1));
  console.log(`caricata in ${R.caricata.toFixed(1)} s, pronta dopo ${R.prontaDopo.toFixed(1)} s; Joi654: ${R.ha654}; h1: ${R.h1}`);
  for (const c of R.chat) console.log(`» ${c.f}  [${c.atto}]\n  ${c.risposta.slice(0, 400)}`);
  console.log('diagnostica: ' + R.diagnostica);
  console.log('salvataggio: ' + JSON.stringify(R.salvataggio).slice(0, 300));
  console.log(errori.length ? 'ERRORI DI PAGINA:\n' + errori.slice(0, 10).join('\n') : 'nessun errore di pagina');
  await b.close();
})();
