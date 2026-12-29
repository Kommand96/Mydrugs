// Joi 6.9.3 — ctcs693.js: l'agente CTCS-HRRL in C++ (WebAssembly) con la stessa interfaccia di quello in JavaScript della 6.5.3, per il worker del corpo. GPL-3.0.
// Differenze: il tempo si conta in decisioni (Δt = 1); un registro delle esperienze si ripassa quando il corpo dorme.
(function (radice) {
  'use strict';
  class AgenteCTCS693 {
    constructor(M, { variabili, azioni, gamma = 0.95, eps = 0.3, nNeuroni = 128, lr = 1e-3, dropout = 0.1, seme = 693, fermo = false }) {
      this.M = M; this.variabili = variabili; this.nOmeo = variabili.length; this.nZeta = this.nOmeo; this.azioni = azioni; this.nAzioni = azioni.length;
      this.fermo = fermo; if (fermo) eps = 0;   // fermo: sceglie con i pesi già addestrati, senza esplorare né imparare (imparando mentre vive il corpo peggiora: LEGGIMI, parte 3)
      this.i = M._a_crea(this.nOmeo, 0, this.nAzioni, nNeuroni, seme, gamma, eps, lr, dropout); this._eps = eps; M._a_equa(this.i);
      this.setPoint = Float64Array.from(variabili.map(v => v.setPoint)); this.scala = Float64Array.from(variabili.map(v => v.scala)); this.peso = Float64Array.from(variabili.map(v => v.peso));
      this.J = { avanti: z => { this._z(z); return M._a_valore(this.i); } };
    }
    get eps() { return this._eps; } set eps(e) { this._eps = e; this.M._a_eps(this.i, e); }
    _z(z) { this.M.HEAPF32.set(z, this.M._a_z() >> 2); this.M.HEAPF32.set(this.peso, this.M._a_peso(this.i) >> 2); }
    componi(v) { return Float64Array.from(v, (x, i) => (x - this.setPoint[i]) / this.scala[i]); }
    spinta(z) { this._z(z); return this.M._a_spinta(this.i); }
    scegli(z, ammesse) { this._z(z); let m = 0; if (ammesse && ammesse.length) for (const a of ammesse) m |= 1 << a; else m = (1 << this.nAzioni) - 1; const a = this.M._a_scegli(this.i, m); return { azione: a % 1000, esplora: a >= 1000, punteggio: this.M.HEAPF32[(this.M._a_punti() >> 2) + a % 1000] }; }
    impara(z, azione, zDopo) { if (this.fermo) return null; this._z(z); this.M.HEAPF32.set(zDopo, this.M._a_z2() >> 2); this.M._a_impara(this.i, azione); return { perditaF: this.M._a_perdita(this.i, 0), perditaSegno: 0, residuoJ: this.M._a_perdita(this.i, 1), J: this.M._a_valore(this.i) }; }
    ripassa(n) { return this.fermo ? 0 : this.M._a_ripassa(this.i, n); }
    stato() { const n = this.M._a_numeri(this.i), p = this.M._a_pesi(this.i); return { cpp: 1, pesi: this.M.HEAPU8.slice(p, p + 2 * n), setPoint: Array.from(this.setPoint), peso: Array.from(this.peso) }; }
    carica(s) { if (!s || !s.cpp || s.pesi.length !== 2 * this.M._a_numeri(this.i)) return false; const p = this.M._malloc(s.pesi.length); this.M.HEAPU8.set(s.pesi, p); this.M._a_carica(this.i, p); this.M._free(p); if (s.setPoint) this.setPoint.set(s.setPoint); if (s.peso) this.peso.set(s.peso); return true; }
  }
  radice.JoiCTCS693 = { AgenteCTCS693 };
})(typeof self !== 'undefined' ? self : globalThis);
