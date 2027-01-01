// Ablazione degli anelli auto-riferiti di Joi 6.5: si spegne un anello alla volta e si misura quanto cambia il comportamento.
// Math.random ha un seme fisso (stessa Joi alla nascita, stesse scelte casuali): due prove «base» devono coincidere, cosi' ogni
// differenza viene dall'ablazione. Ogni configurazione: pagina nuova (IndexedDB vuoto), 120 messaggi in una conversazione:
// 30 domande si'/no e 30 aperte (insieme di prova della 6.4) alternate a 60 frasi libere (Common Voice it, righe dispari, CC0).
// Uso: node ablazione65.js pagina.html domande.json cv_it.txt configurazione uscita.json
const { chromium } = require('playwright'); const fs = require('fs');
const [F, DOM, CV, CONF, OUT] = process.argv.slice(2);
const D = JSON.parse(fs.readFileSync(DOM, 'utf8'));
const righe = fs.readFileSync(CV, 'utf8').split('\n').filter((r, i) => i % 2 === 1 && !/[?]\s*$/.test(r) && r.length > 25 && r.length < 110);
const libere = Array.from({ length: 60 }, (_, i) => righe[(i * 1409) % righe.length]);
const domande = D.SN.slice(0, 30).map(([q, a]) => ({ q, tipo: 'sn', a })).concat(D.QU.slice(0, 30).map(([q, acc]) => ({ q, tipo: 'qu', acc })));
const msg = [];
for (let i = 0; i < 60; i++) { msg.push({ q: libere[i], tipo: 'libera' }); msg.push(domande[i]); }

// sostituzioni nel sorgente (ogni stringa deve esserci, altrimenti la prova si ferma)
const ABL = {
  base: {}, base2: {},
  modello_di_se: { step: [['const selfRes = this.selfModel.step(sNew, attnEntropy, this.selfHistory);', 'const selfRes = { s: sNew, converged: true, iters: 0, entropy: 0 };']] },
  sorpresa: { step: [['+ 0.5 * predErrIn)', '+ 0 * predErrIn)']] },
  omeostasi: { step: [
    ['this.recGain = clip(this.recGain - this.homGain * error - (selfRes.converged ? 0 : 0.02), 0.1, 3.0);', ''],
    ['this.ctxGain = clip(this.ctxGain - this.homGain * error, 0.1, 3.0);', ''],
    ['this.memory.decayLambda = Math.max(0.001, this.memory.decayLambda - this.homGain * error);', ''],
    ['this.phi.deltaThreshold = clip(', 'this.__sogliaSpenta = clip(']] },
  continuita: { step: [['this.continuity = clip(dot(this.identityAnchor, sFinal) / (nA * nS), -1, 1);', 'this.continuity = 1;']] },
  cancello_phi: { step: [['x = x.map(v => v * gate);', 'x = x;']] },
  autopercezione: { send: [['const selfDiag = brain.step(selfVec, 0);', 'const selfDiag = diag;'],
    ['valence.set(t, prevV + VALENCE_LR * e * (outcome - prevV));', 'void 0;'],
    ['curiosity.set(respText, prevC + CURIOSITY_LR * (selfDiag.deltaPhi - prevC));', 'void 0;']] },
  memoria_hrr: { globali: ['j65RicordoBrain = () => null;'] },
  // controllo: nessun anello spento, solo un disturbo insignificante (1e-6) allo stato a ogni passo
  controllo_1e6: { step: [['const sNew = tanhV(pre);', 'const sNew = tanhV(pre.map(v => v + 1e-6));']] },
  sonno: { globali: ['sonno = () => null;'] },
};
ABL.tutti = { step: [].concat(...['modello_di_se', 'sorpresa', 'omeostasi', 'continuita', 'cancello_phi'].map(k => ABL[k].step)),
  send: ABL.autopercezione.send, globali: ABL.memoria_hrr.globali.concat(ABL.sonno.globali) };

const SEME = `(() => { let a = 20261215; Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();`;
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1300, height: 900 } });
  await ctx.addInitScript(SEME);
  const pg = await ctx.newPage();
  const errori = []; pg.on('pageerror', e => errori.push(String(e)));
  await pg.goto('file://' + F, { timeout: 600000 });
  await pg.waitForFunction("!document.getElementById('btnSend').disabled && typeof joiMemoria65 !== 'undefined' && joiMemoria65", null, { timeout: 600000 });
  await pg.evaluate(a => {
    const sost = (src, pairs) => { for (const [x, y] of pairs) { if (!src.includes(x)) throw new Error('manca: ' + x); src = src.split(x).join(y); } return src; };
    if (a.step) { const s = sost(Brain.prototype.step.toString(), a.step); Brain.prototype.step = (0, eval)('(function ' + s + ')'); }
    // la stessa funzione per tutte le configurazioni (anche «base»): sendMessage ricompilata e chiamata per nome
    sendMessage = (0, eval)('(' + sost(sendMessage.toString(), a.send || []) + ')');
    for (const g of a.globali || []) (0, eval)(g);
  }, ABL[CONF]);
  const out = [];
  for (const m of msg) {
    const n = await pg.$$eval('#chat .msg.ai', e => e.length);
    await pg.evaluate(q => { document.getElementById('msgInput').value = q; sendMessage(); }, m.q);
    await pg.waitForFunction(n => document.querySelectorAll('#chat .msg.ai').length > n && !document.getElementById('btnSend').disabled, n, { timeout: 120000 });
    const r = await pg.evaluate(() => ({ t: [...document.querySelectorAll('#chat .msg.ai')].pop().firstChild.textContent,
      energia: brain.energy, tensione: brain.tension, continuita: brain.continuity, convergente: brain.lastSelfConverged, recGain: brain.recGain,
      norma: Math.hypot(...brain.s), sonni: sonnoStato ? sonnoStato.n : 0 }));
    out.push(Object.assign({}, m, r));
  }
  await browser.close();
  fs.writeFileSync(OUT, JSON.stringify({ conf: CONF, errori, out }, null, 1));
  console.log(CONF, 'fatto', errori.length, 'errori');
})();
