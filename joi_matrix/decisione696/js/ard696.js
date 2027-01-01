// Joi 6.9.6 — ard696.js: il sé sceglie il comportamento con RL-ARD (gara a vantaggi, Win-All) invece di prendere sempre il punteggio migliore. Per il worker del corpo. GPL-3.0.
//   CTCS-HRRL (ctcs693.js) prevede per ogni comportamento un punteggio: spinta che resterà + quanto cambia il futuro. RL-ARD ne fa un «sollievo atteso»:
//     valore_i = 0,5 + (spinta di adesso − punteggio_i) / K            sopra 0,5 il comportamento aiuta, sotto 0,5 peggiora
//   I valori corrono (Eq. 7); chi vince si fa. Dieci minuti dopo si guarda quanto sollievo c'è stato davvero, e la differenza si impara con la regola delta (Eq. 1),
//   per ogni comportamento e per ogni bisogno dominante: Q non riparte da zero, corregge ciò che la rete già prevede. I pesi della rete non si toccano.
(function (radice) {
  'use strict';
  const CFG = { K: 1, alfa: .13, a: 2.14, t0: .11, V0: 2.46, wd: 2.25, ws: .36, impara: true, corre: true, abituale: .67 };      // K e abituale (di quanto il punteggio vissuto supera di solito quello previsto, uguale per tutti: le differenze fra comportamenti le impara Q) tarati sulla partenza delle 6:00; gli altri sono della tabella 1, esperimento 1
  class AgenteARD696 extends radice.JoiCTCS693.AgenteCTCS693 {
    constructor(M, D, o) { super(M, o); this.D = D; this.c = Object.assign({}, CFG, o.ard); const c = this.c; this.k = D._d_nuova(this.nAzioni, 2 * this.nOmeo, c.alfa, c.a, c.t0, c.V0, c.wd, c.ws, 0); D._d_seme(o.seme || 696); this.ultima = null; this.moto = null; }
    /** 6.9.7: il bisogno di muoversi entra nella spinta come gli altri, d = √(Σ pesi·z² + peso·zm²), ma la rete non lo conosce (è addestrata sui dieci di prima): quanto cambia con ogni comportamento si calcola a parte.
     *  moto = { valore 0..1, peso, scala, dopo: per ogni comportamento il valore fra dieci minuti } */
    premioMoto(d) { const m = this.moto; if (!m) return null; const q = x => Math.sqrt(d * d + m.peso * (x / m.scala) * (x / m.scala)), o = q(m.valore); return m.dopo.map(x => o - q(x)); }
    /** il bisogno più forte: variabile e verso */
    contesto(z) { let k = 0, m = -1; for (let i = 0; i < this.nOmeo; i++) { const q = this.peso[i] * z[i] * z[i]; if (q > m) { m = q; k = i; } } return 2 * k + (z[k] > 0 ? 1 : 0); }
    futuro(z) { this._z(z); return this.M._a_valore(this.i); }
    scegli(z, ammesse) {
      const base = super.scegli(z, ammesse), d = this.spinta(z), n = this.nAzioni, p = this.M._a_punti() >> 2, s = Array.from(this.M.HEAPF32.subarray(p, p + n)), D = this.D, v = D._d_valori() >> 3, cont = this.contesto(z);
      let m = 0; if (ammesse && ammesse.length) for (const a of ammesse) m |= 1 << a; else m = (1 << n) - 1; const B = this.premioMoto(d), val = s.map((x, i) => .5 + (d - x + (B ? B[i] : 0)) / this.c.K); D.HEAPF64.set(val, v);
      let a; if (this.c.corre) a = D._d_scegli(this.k, cont, m, 1, 1); else { const q = (D._d_Q(this.k) >> 3) + cont * n; a = -1; let b = -Infinity; for (let i = 0; i < n; i++) if (m >> i & 1 && val[i] + D.HEAPF64[q + i] > b) { b = val[i] + D.HEAPF64[q + i]; a = i; } }
      this.ultima = { z: Float64Array.from(z), d, J: this.futuro(z), a, cont, atteso: val[a] - (B ? B[a] / this.c.K : 0) }; return { azione: a, esplora: a !== base.azione, punteggio: s[a], tempo: this.c.corre ? D._d_tempo() : 0, valori: val, contesto: cont, punti: s, migliore: base.azione };
    }
    /** dieci minuti dopo: il sollievo vero contro quello atteso. disturbato: il corpo si è mosso per altri motivi, non si impara */
    dopo(z) { const u = this.ultima; if (!u || !this.c.impara) return null; this.ultima = null; const b = this.c.abituale, vero = .5 + (u.d - (this.spinta(z) + this.futuro(z) - u.J - (Array.isArray(b) ? b[u.a] : b))) / this.c.K; const e = this.D._d_impara(this.k, u.cont, u.a, vero - u.atteso); return { sollievo: vero, atteso: u.atteso, errore: e }; }
    ricordi() { const n = this.D._d_quanti(this.k), q = this.D._d_Q(this.k) >> 3; return Array.from(this.D.HEAPF64.subarray(q, q + n), x => +x.toFixed(4)); }
    ricorda(q) { if (!Array.isArray(q) || q.length !== this.D._d_quanti(this.k) || !q.every(Number.isFinite)) return false; this.D.HEAPF64.set(q.map(x => Math.max(-2, Math.min(2, x))), this.D._d_Q(this.k) >> 3); return true; }
    stato() { return Object.assign(super.stato(), { ard: this.ricordi() }); }      // si salva con i pesi, si rimette con ricorda()
    dimentica() { this.D._d_azzera(this.k); this.ultima = null; }
  }
  radice.JoiARD696 = { AgenteARD696, CFG };
})(typeof self !== 'undefined' ? self : globalThis);
