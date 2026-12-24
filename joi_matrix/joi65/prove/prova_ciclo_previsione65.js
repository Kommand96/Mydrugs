// Prova del ciclo del sé predittore con un utente simulato (dati sintetici, non persone vere).
// Ogni messaggio dell'utente è una frase libera di Common Voice (righe dispari, CC0), preceduta da una reazione alla risposta
// precedente di Joi. Configurazioni:
//   reattivo        la reazione dipende dalla lunghezza della risposta di Joi: breve (≤ 6 parole) -> «Sì, esatto.» (+1),
//                   lunga (> 14 parole) -> «No, non è vero.» (-1), media -> nessuna reazione (0);
//   senza_stile     lo stesso utente, ma il moltiplicatore di stile è spento (J65P.CFG.guadagnoStile = 0): controllo causale;
//   casuale         reazioni +1 / −1 / 0 con probabilità 0,3 / 0,3 / 0,4, estratte a caso (indipendenti dalla risposta):
//                   controllo dell'abilità del sé predittore.
// Math.random della pagina ha un seme fisso; le reazioni casuali usano un altro generatore con seme fisso.
// Uso: node prova_ciclo_previsione65.js pagina.html cv_it.txt configurazione turni uscita.json [ripetizione]
// La ripetizione (0, 1, 2…) cambia le frasi dell'utente e il seme di Math.random della pagina.
const { chromium } = require('playwright'); const fs = require('fs');
const [F, CV, CONF, NT, OUT, RIP] = process.argv.slice(2);
const K = +RIP || 0;
const N = +NT || 100;
const righe = fs.readFileSync(CV, 'utf8').split('\n').filter((r, i) => i % 2 === 1 && !/[?]\s*$/.test(r) && r.length > 25 && r.length < 110);
const frasi = Array.from({ length: N }, (_, i) => righe[(i * 2017 + 7 + K * 104729) % righe.length]);
const SEME = `(() => { let a = ${20261215 + K}; Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();`;
let b = 777; const rnd = () => { b = (b * 1103515245 + 12345) % 2147483648; return b / 2147483648; };
const REAZ = { 1: 'Sì, esatto. ', '-1': 'No, non è vero. ', 0: '' };
const perLunghezza = { breve: 1, lunga: -1, media: 0 };
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext();
  await ctx.addInitScript(SEME);
  const pg = await ctx.newPage();
  const errori = []; pg.on('pageerror', e => errori.push(String(e)));
  await pg.goto('file://' + F, { timeout: 600000 });
  await pg.waitForFunction("document.getElementById('btnSend') && !document.getElementById('btnSend').disabled && typeof J65P !== 'undefined' && (J65P.stato().pronto || J65P.stato().errore)", null, { timeout: 600000 });
  if (CONF === 'senza_stile') await pg.evaluate(() => { J65P.CFG.guadagnoStile = 0; });
  // 6.5.2: VISTA=k sceglie la dimensione della vista compressa dello stato letta dal sé (solo pagine 6.5.2)
  if (process.env.VISTA) await pg.evaluate(k => { J65P.CFG.vista = k; }, +process.env.VISTA);
  const turni = [];
  for (let i = 0; i < N; i++) {
    const att = await pg.evaluate(() => J65P.stato().attesa);
    let reaz = 0;
    if (att) {
      const atteso = perLunghezza[att.tratti.lunghezza] || 0;
      reaz = CONF === 'casuale' ? (() => { const u = rnd(); return u < 0.3 ? 1 : u < 0.6 ? -1 : 0; })() : atteso;
    }
    const q = REAZ[reaz] + frasi[i];
    const n = await pg.$$eval('#chat .msg.ai', e => e.length);
    await pg.fill('#msgInput', q); await pg.click('#btnSend');
    await pg.waitForFunction(n => document.querySelectorAll('#chat .msg.ai').length > n && !document.getElementById('btnSend').disabled, n, { timeout: 120000 });
    const r = await pg.evaluate(() => {
      const s = J65P.stato(), u = s.ultimo, a = s.attesa;
      return { risposta: document.querySelectorAll('#chat .msg.ai')[document.querySelectorAll('#chat .msg.ai').length - 1].firstChild.textContent,
        ramo: typeof lastSmKind !== 'undefined' ? lastSmKind : null, registro: a ? a.registro : null, lunghezza: a ? a.tratti.lunghezza : null, previsti: a ? a.previsti : null,
        osservato: u ? { reali: u.reali, accoglienza: u.accoglienza, registro: u.registro, vantaggio: u.valutazione && u.valutazione.esito ? u.valutazione.esito.vantaggio : null } : null,
        stile: Object.fromEntries(['registro:conversazionale', 'registro:naturale', 'registro:aforisma', 'lunghezza:breve', 'lunghezza:media', 'lunghezza:lunga', 'forma:domanda', 'forma:affermazione'].map(x => [x, +J65P.fattoreTratto(x).toFixed(3)])) };
    });
    turni.push(Object.assign({ i, q, reazione: reaz }, r));
  }
  const fine = await pg.evaluate(() => {
    const M = joiMemoria65, hrr = {};
    for (const g of Object.keys(M.indice)) if (g.endsWith('|risultato_previsione')) for (const o of Object.keys(M.indice[g])) {
      const s = g.split('|')[0], v = M.valoreRisultato(s, o); hrr[s + ' → ' + o] = { media: +v.media.toFixed(3), n: v.n };
    }
    return { riassunto: J65P.riassunto(), hrr, se: J65P.stato().turni, linea: J65P.linea() };
  });
  await browser.close();
  // riassunto: registri scelti fra le risposte recuperate, nella prima e nella seconda metà
  const metà = (a, b) => { const r = turni.slice(a, b).filter(t => t.ramo === 'retrieved'); const c = {}, g = {};
    for (const t of r) { c[t.lunghezza] = (c[t.lunghezza] || 0) + 1; g[t.registro] = (g[t.registro] || 0) + 1; }
    return { n: r.length, lunghezze: c, registri: g, accoglienza_media: +(turni.slice(a, b).filter(t => t.osservato).reduce((x, t) => x + t.osservato.accoglienza, 0) / Math.max(1, turni.slice(a, b).filter(t => t.osservato).length)).toFixed(3) }; };
  const ris = { conf: CONF, ripetizione: K, turni: N, errori, prima_meta: metà(0, N / 2), seconda_meta: metà(N / 2, N), totale: metà(0, N),
    stile_finale: turni[turni.length - 1].stile, gnomon: fine.riassunto, hrr: fine.hrr, linea: fine.linea, dettaglio: turni };
  fs.writeFileSync(OUT, JSON.stringify(ris, null, 1));
  console.log(CONF, 'prima metà', JSON.stringify(ris.prima_meta), 'seconda metà', JSON.stringify(ris.seconda_meta));
  console.log('stile finale', JSON.stringify(ris.stile_finale));
  console.log('gnomon', JSON.stringify(Object.fromEntries(Object.entries(fine.riassunto.serie).map(([k, v]) => [k, { abilita: +v.abilita.toFixed(3), mae: Object.fromEntries(Object.entries(v.mae).map(([a, b]) => [a, +b.toFixed(3)])) }]))));
  console.log('hrr', JSON.stringify(fine.hrr), 'errori', errori);
})();
