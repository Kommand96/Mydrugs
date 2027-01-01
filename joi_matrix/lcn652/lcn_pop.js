// Joi 6.5.2: rete a level crossing con POPOLAZIONI di m neuroni per level crossing (GPL-3.0).
// Prende il codice della pagina (estratto con estrai_sorgente.py: TREES JS, Dendrify JS, LevelCrossingNet) e lo generalizza:
//   - neuroni i = slot + 100 * copia (slot = a * 10 + b - 1 come prima, copia = 0..m-1); con m = 1 il codice fa le stesse
//     operazioni nello stesso ordine della pagina (verificato rifacendo la misura della rete della pagina);
//   - il neurone i cresce dall'albero TREES di seme i: la copia 0 ha gli stessi 100 alberi di prima, le altre alberi nuovi;
//   - un level crossing insegna (corrente d'insegnamento) a tutte le copie del suo slot, e le fa nascere tutte;
//   - glia: ogni neurone appartiene alle popolazioni gliali dei due livelli del suo slot; w_ng diviso per m, così l'ingresso
//     alla glia di un livello resta quello di prima;
//   - sinapsi: la posizione (distale o prossimale, ramo) dipende dagli slot, come prima;
//   - lettura: per ogni passaggio (b -> c) si registra la risposta di ciascuna copia; la caratteristica della pagina è il
//     massimo nel tempo dell'AMPA alle punte distali; con m copie si usa la media dei log delle risposte (vedi valuta.py).
const fs = require('fs'); const vm = require('vm');

function carica(m, src) {
  let s = src || fs.readFileSync(process.env.LCN_SRC || '/home/user/joi65/lcn/lcn_pagina_src.js', 'utf8');
  const R = (a, b, n = 1) => { const c = s.split(a).length - 1; if (c !== n) throw new Error(`atteso ${n}, trovato ${c}: ${a.slice(0, 70)}`); s = s.split(a).join(b); };
  R('const LCN_NL = 11, LCN_NS = 100;', `const LCN_NL = 11, LCN_POP = ${m}, LCN_NS = 100 * LCN_POP;`);
  R('for (let s = 0; s < 100; s++) { const t = grow(s, head.treeOpts);', 'for (let s = 0; s < LCN_NS; s++) { const t = grow(s, head.treeOpts);');
  // costruttore: posizione delle sinapsi e popolazioni gliali dagli slot
  R('const ai = Math.floor(i / 10), nb = this.nb[i];', 'const ai = Math.floor((i % 100) / 10), nb = this.nb[i];');
  R('const aj = Math.floor(j / 10), bj = j % 10 + 1, k = aj % nb,', 'const aj = Math.floor((j % 100) / 10), bj = (j % 100) % 10 + 1, k = aj % nb,');
  R('this.mu = D.mu ? Float64Array.from(D.mu) : Float64Array.from(this.ml, (m, i) => -this.lamL[Math.floor(i / 10)] * m);',
    'this.mu = D.mu ? Float64Array.from(D.mu) : Float64Array.from(this.ml.slice(0, 100), (m, i) => -this.lamL[Math.floor(i / 10)] * m);');
  R('for (let i = 0; i < NS; i++) { this.Bm[Math.floor(i / 10) * NS + i] += 0.5; this.Bm[(i % 10 + 1) * NS + i] += 0.5; }',
    'for (let i = 0; i < NS; i++) { this.Bm[Math.floor((i % 100) / 10) * NS + i] += 0.5; this.Bm[((i % 100) % 10 + 1) * NS + i] += 0.5; }');
  R('G.acc_ng[g] += P.w_ng * s;', 'G.acc_ng[g] += P.w_ng / LCN_POP * s;');
  // nascita e insegnamento: tutte le copie dello slot
  R("for (const [, a, b] of cr) { const i = lcnSlot(a, b); if (!this.alive[i]) { this.alive[i] = 1; this.stats.born++;",
    "for (const [, a, b] of cr) { const i = lcnSlot(a, b); if (!this.alive[i]) { for (let cp = 0; cp < LCN_POP; cp++) this.alive[i + 100 * cp] = 1; this.stats.born++;");
  R('Iext.fill(0); if (on >= 0 && k < onUntil) Iext[on] = this.Iteach[on];',
    'Iext.fill(0); if (on >= 0 && k < onUntil) for (let cp = 0; cp < LCN_POP; cp++) Iext[on + 100 * cp] = this.Iteach[on + 100 * cp];');
  // caratteristiche: una risposta per copia (r ha LCN_NL * LCN_POP posti: r[c * LCN_POP + copia])
  R("b, c: cr[k + 1][2], r: new Float64Array(LCN_NL).fill(-1e9) })) : null;", "b, c: cr[k + 1][2], r: new Float64Array(LCN_NL * LCN_POP).fill(-1e9) })) : null;");
  R("for (let c = 1; c < LCN_NL; c++) { if (c === b) continue; const i = lcnSlot(b, c); if (this.alive[i]) r[c] = Math.max(r[c], this._distMax(st, i)); }",
    "for (let c = 1; c < LCN_NL; c++) { if (c === b) continue; const i0 = lcnSlot(b, c); if (this.alive[i0]) for (let cp = 0; cp < LCN_POP; cp++) r[c * LCN_POP + cp] = Math.max(r[c * LCN_POP + cp], this._distMax(st, i0 + 100 * cp)); }");
  const ctx = { console, Math, Float64Array, Int32Array, Uint8Array, Array, Object, Map, Set, JSON, Infinity, NaN, isFinite, performance: { now: () => Number(process.hrtime.bigint()) / 1e6 } };
  vm.createContext(ctx);
  vm.runInContext(s + '\n;globalThis.__esporta = { LevelCrossingNet, lcnMorphFromTrees, lcnSlot, LCN_LEVELS, LCN_NL, LCN_NS, LCN_POP };', ctx);
  return ctx.__esporta;
}

// rete da LCN61_DATA (stato della pagina) o nuova; morfologie cresciute qui
function rete(L, D, opz = {}) {
  const t0 = Date.now(), morph = L.lcnMorphFromTrees(D.morphHead);
  const NS = L.LCN_NS, base = { P: Object.assign({}, D.P, opz.P || {}), morph, Iteach: new Array(NS).fill(1), tune: { on: false } };
  if (opz.stato) Object.assign(base, { W: D.W, alive: D.alive, ml: D.ml, G: D.G, Pn: D.Pn, n: D.n, stats: D.stats, lamL: D.lamL, mu: D.mu, lam0: D.lam0, mu0: D.mu0, counts: D.counts });
  const net = new L.LevelCrossingNet(base);
  net.Iteach = Float64Array.from(net.calibrate());
  net.tune.on = false;
  return { net, msMorph: Date.now() - t0, compartimenti: net.NCt };
}

// caratteristiche di lettura di un insieme di frasi (senza apprendimento): [b, c, r[...]] per ogni passaggio
function caratteristiche(net, frasi) {
  const out = [];
  for (const u of frasi) { const f = []; net.observe(u, false, f); for (const [b, c, r] of f) out.push([b, c, Array.from(r, x => x <= -1e8 ? null : +x.toPrecision(9))]); }
  return out;
}

module.exports = { carica, rete, caratteristiche };
