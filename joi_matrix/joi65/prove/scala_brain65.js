// Prova di scala del Brain di Joi 6.5 (dati sintetici: frasi di Common Voice 21.0 it, CC0; nessuna persona vera).
// Nella pagina vera (Chromium) ricostruisce la classe Brain con dimensione d e dimensione d'ingresso m scelte da noi
// (nella 6.5: d = 16..40 dal genoma, m = 16) e la fa girare su una conversazione simulata:
//   turni 0..NA-1   frasi delle righe pari  (insieme A: per addestrare le letture)
//   turni NA..NA+NB frasi delle righe dispari (insieme B: cieco, per la prova)
// Nel blocco B, ogni 8 turni, ritorna una frase già detta in A (per la prova di riconoscimento).
// Ogni turno: step(frase dell'utente) e step(risposta di Joi), come nella pagina; la «risposta» è un'altra frase di CV.
// Registra lo stato del Brain dopo il passo dell'utente (float32) e il tempo di ogni passo.
// Uso: node scala_brain65.js pagina.html cv_it.txt uscita_dir "d1,d2,.." "m1,m2,.." [NA] [NB] [seme] [fissa|scala|ingresso|corretta[:g]|pagina]
const { chromium } = require('playwright'); const fs = require('fs');
const [F, CV, OUT, DS, MS, NA_, NB_, SEME_, OMEO] = process.argv.slice(2);
// OMEO = 'scala': il punto fisso dell'omeostasi (norma dello stato) cresce come la radice di d (la norma di uno stato tanh a d unità
// cresce così), e così la tolleranza di convergenza del modello di sé; senza, l'omeostasi tarata per d = 16..40 spinge il guadagno ricorrente al minimo nelle reti grandi.
const NA = +NA_ || 1200, NB = +NB_ || 800, SEME = +SEME_ || 1;
const righe = fs.readFileSync(CV, 'utf8').split('\n').filter(r => r.length > 15 && r.length < 160);
const pari = righe.filter((_, i) => i % 2 === 0), dispari = righe.filter((_, i) => i % 2 === 1);
const conv = [];   // [utente, risposta, indice di ritorno o -1]
for (let i = 0; i < NA; i++) conv.push([pari[(i * 2 + SEME * 7919) % pari.length], pari[(i * 2 + 1 + SEME * 7919) % pari.length], -1]);
for (let i = 0; i < NB; i++) {
  if (i % 8 === 7) { const j = (i * 131 + SEME) % NA; conv.push([conv[j][0], dispari[(i * 2 + 1 + SEME * 104729) % dispari.length], j]); }
  else conv.push([dispari[(i * 2 + SEME * 104729) % dispari.length], dispari[(i * 2 + 1 + SEME * 104729) % dispari.length], -1]);
}
fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(OUT + '/conversazione.json', JSON.stringify({ NA, NB, SEME, conv }));
const SEMEJS = `(() => { let a = ${20261217 + SEME}; Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();`;
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(); await ctx.addInitScript(SEMEJS);
  const pg = await ctx.newPage(); const errori = []; pg.on('pageerror', e => errori.push(String(e)));
  await pg.goto('file://' + F, { timeout: 900000 });
  await pg.waitForFunction("document.getElementById('btnSend') && !document.getElementById('btnSend').disabled", null, { timeout: 900000 });
  // la classe Brain della pagina, con la sola riga della dimensione resa esterna
  const ok = await pg.evaluate(() => {
    const src = Brain.toString();
    globalThis.__genomaScala = genome;
    // pagina 6.5.1 (OMEO = 'pagina'): il Brain della pagina così com'è (d e m da BRAIN651), con la sola diagnostica
    if (typeof BRAIN651 !== 'undefined') {
      const rigaB = 'let sFinal = sNew.map((v, i) => v + BRAIN651.gSe * (selfRes.s[i] - v));';
      if (!src.includes(rigaB)) return 'riga della 6.5.1 non trovata';
      (0, eval)('globalThis.BrainScala = ' + src.replace(rigaB, rigaB + ' this._sNew = sNew; this._gate = gate; this._ctx = norm(context); this._rec = norm(rec); this._xh = norm(xHidden);'));
      return 'ok';
    }
    const riga = "this.d = Math.round(16 + g['C1_scheletro'][0] * 24);";
    if (!src.includes(riga)) return 'riga della dimensione non trovata';
    const riga2 = 'let sFinal = selfRes.s;';
    if (!src.includes(riga2)) return 'riga del modello di sé non trovata';
    // diagnostica: lo stato PRIMA del modello di sé (sNew) e il cancello Phi, per capire dove si perde l'informazione
    // OMEO = 'corretta': come 'ingresso', e il predittore dell'ingresso usa la regola delta normalizzata (NLMS): passo
    // 0,1 / (1 + |s|²), uguale al passo fisso 0,02 della 6.5 per |s|² = 4 (d = 16..40), stabile per ogni d (con il passo fisso
    // diverge quando 0,02 |s|² > 2, e da lì i NaN nelle reti grandi)
    const riga3 = 'for (let j = 0; j < this.d; j++) this.WpredIn[i][j] += predLr * e * sPrev[j];';
    if (!src.includes(riga3)) return 'riga del predittore non trovata';
    globalThis.BrainScalaNLMS = (0, eval)('(' + src.replace(riga, "this.d = globalThis.__D_SCALA;").replace(riga2, riga2 + ' if (globalThis.__G_SE !== undefined) sFinal = sNew.map((v, i) => v + globalThis.__G_SE * (sFinal[i] - v)); this._sNew = sNew; this._gate = gate; this._ctx = norm(context); this._rec = norm(rec); this._xh = norm(xHidden);')
      .replace(riga3, 'const lrN = 0.1 / (1 + sPrev.reduce((p, q) => p + q * q, 0)); for (let j = 0; j < this.d; j++) this.WpredIn[i][j] += lrN * e * sPrev[j];') + ')');
    (0, eval)('globalThis.BrainScala = ' + src.replace(riga, "this.d = globalThis.__D_SCALA;").replace(riga2, riga2 + ' this._sNew = sNew; this._gate = gate; this._ctx = norm(context); this._rec = norm(rec); this._xh = norm(xHidden);'));
    globalThis.__genomaScala = genome; return 'ok';
  });
  if (ok !== 'ok') throw new Error(ok);
  const riassunto = [];
  for (const m of MS.split(',').map(Number)) for (const d of DS.split(',').map(Number)) {
    const r = await pg.evaluate(({ d, m, conv, OMEO: OMEO_ }) => {
      // 'corretta:g': lo stato tenuto dal Brain è sNew + g · (uscita del modello di sé − sNew); g = 1 è la 6.5 (opzione B: g < 1)
      const [OMEO, G_] = String(OMEO_ || '').split(':'); if (G_ !== undefined) globalThis.__G_SE = +G_; else delete globalThis.__G_SE;
      // stesso seme per ogni configurazione: pesi diversi solo per la dimensione
      let a = 4242 + d * 7 + m; Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
        t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      const fen = __genomaScala.phenotype.slice();
      globalThis.__D_SCALA = d; const b = new (OMEO === 'corretta' ? BrainScalaNLMS : BrainScala)(__genomaScala, m);
      if (OMEO === 'pagina' && (b.d !== d || b.inputDim !== m)) throw new Error('la pagina ha d = ' + b.d + ', m = ' + b.inputDim);
      const d0 = Math.round(16 + __genomaScala.g['C1_scheletro'][0] * 24);
      if (OMEO === 'scala' || OMEO === 'ingresso' || OMEO === 'corretta') { b.homSetpoint *= Math.sqrt(d / d0); b.selfModel.tol *= Math.sqrt(d / d0); }   // anche la tolleranza del modello di sé è una norma
      // OMEO = 'ingresso': in più i pesi d'ingresso hanno varianza 1 (non 1/m): la frase (vettore di norma 1) spinge ogni neurone
      // quanto la ricorrenza, qualunque sia m; nella 6.5 la spinta per neurone è 1/√m e con m grande la frase quasi non entra
      if (OMEO === 'ingresso' || OMEO === 'corretta') { const k = Math.sqrt(m); b.Win = b.Win.map(r => r.map(v => v * k)); }
      const S = new Float32Array(conv.length * d), S2 = new Float32Array(conv.length * d), diag = [], tU = new Float32Array(conv.length), tR = new Float32Array(conv.length);
      const conv_ = new Uint8Array(conv.length), anom = new Uint8Array(conv.length);
      for (let i = 0; i < conv.length; i++) {
        const [u, risp] = conv[i];
        let t0 = performance.now();
        const dg = b.step(textEmbed(u, m), Math.tanh((u.match(/[!?]/g) || []).length * 0.3));
        tU[i] = performance.now() - t0;
        S.set(b.s, i * d); S2.set(b._sNew, i * d); diag.push([b._gate, b._xh, b._rec, b._ctx, b.recGain, b.ctxGain, isFinite(b.s[0]) ? 1 : 0]); conv_[i] = dg.selfConverged ? 1 : 0; anom[i] = dg.anomaly ? 1 : 0;
        t0 = performance.now(); b.step(textEmbed(risp, m), 0); tR[i] = performance.now() - t0;
      }
      // peso del salvataggio come nella pagina (JSON di Win, Wrec, WpredIn, memoria KV, storia del se')
      let t0 = performance.now();
      const js = JSON.stringify({ Win: b.Win, Wrec: b.Wrec, WpredIn: b.WpredIn, memory: { keys: b.memory.keys, values: b.memory.values }, selfHistory: b.selfHistory, s: b.s });
      const tJ = performance.now() - t0;
      __genomaScala.phenotype.splice(0, fen.length, ...fen);
      const b64 = A => { const u8 = new Uint8Array(A.buffer); let bin = ''; for (let i = 0; i < u8.length; i += 32768) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 32768)); return btoa(bin); };
      const primoNaN = diag.findIndex(x => !x[6]);
      const med = x => { const y = Array.from(x).sort((p, q) => p - q); return y[y.length >> 1]; };
      return { d, m, d0, omeostasi: OMEO_ || 'fissa', g_se: globalThis.__G_SE, stati64: b64(S), stati_prima64: b64(S2), diag, primo_nan: primoNaN, ms_passo_utente: med(tU), ms_passo_risposta: med(tR), ms_p95: Array.from(tU).sort((p, q) => p - q)[Math.floor(tU.length * 0.95)],
        salvataggio_MB: js.length / 1e6, ms_json: tJ, convergenza: conv_.reduce((p, q) => p + q, 0) / conv.length, anomalie: anom.reduce((p, q) => p + q, 0) / conv.length,
        recGain: b.recGain, norma_s: Math.sqrt(b.s.reduce((p, q) => p + q * q, 0)) };
    }, { d, m, conv, OMEO });
    fs.writeFileSync(`${OUT}/stati_d${d}_m${m}.f32`, Buffer.from(r.stati64, 'base64')); delete r.stati64;
    fs.writeFileSync(`${OUT}/statiPrima_d${d}_m${m}.f32`, Buffer.from(r.stati_prima64, 'base64')); delete r.stati_prima64;
    fs.writeFileSync(`${OUT}/diag_d${d}_m${m}.json`, JSON.stringify(r.diag)); delete r.diag;
    console.log(JSON.stringify(r)); riassunto.push(r);
    fs.writeFileSync(OUT + '/tempi.json', JSON.stringify({ riassunto, errori }, null, 1));
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
