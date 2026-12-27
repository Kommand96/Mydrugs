/* Dinamica fra moduli — dinamica690.js: prepara e fa girare motore690.c (WebAssembly) e misura che cosa fa l'insieme. GPL-3.0. Esperimento separato: nella pagina di Joi non c'è. */
'use strict';
(function (root) {
  const DT = .02, A = 4000;      // passo e tabella dei tassi fino a un'età di 80 tempi medi
  /** tassi di uscita per età di una distribuzione dei tempi con media 1: { tipo: 'gamma', cv } (cv piccolo = quasi fissi, 1 = esponenziale), { tipo: 'pareto', a } (coda pesante), { tipo: 'misto', q, corto, lungo, cv } (due gobbe) */
  function tassi(d, dt = DT, n = A) {
    const H = new Float32Array(n), sotto = 20, dens = x => { const g = (k, m) => Math.exp((k - 1) * Math.log(x / m * k) - x / m * k - lg(k)) * k / m; return d.tipo === 'gamma' ? g(1 / d.cv ** 2, 1) : d.tipo === 'pareto' ? d.a * (d.a - 1) ** d.a / (x + d.a - 1) ** (d.a + 1) : d.q * g(1 / d.cv ** 2, d.corto) + (1 - d.q) * g(1 / d.cv ** 2, d.lungo); };
    if (d.tipo === 'gamma' && d.cv === 1) return H.fill(1); if (d.tipo === 'pareto') { for (let i = 0; i < n; i++) H[i] = d.a / ((i + .5) * dt + d.a - 1); return H; }
    let S = 1, u = 0; const e = dt / sotto; for (let i = 0; i < n; i++) { let m = 0; for (let j = 0; j < sotto; j++) m += dens((i * sotto + j + .5) * e) * e; const T = Math.max(0, S - m); if (T > 1e-7 && S > 1e-7) u = Math.log(S / T) / dt; H[i] = u; S = T; } return H;
  }
  const lg = z => { const c = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155, .1208650973866179e-2, -.5395239384953e-5]; let x = z, y = z, t = x + 5.5; t -= (x + .5) * Math.log(t); let s = 1.000000000190015; for (const a of c) s += a / ++y; return -t + Math.log(2.5066282746310005 * s / x); };
  let W = null; const avvia = b64 => { const u = typeof Buffer !== 'undefined' ? Buffer.from(b64, 'base64') : Uint8Array.from(atob(b64), c => c.charCodeAt(0)); W = new WebAssembly.Instance(new WebAssembly.Module(u), {}).exports; return W; };
  /** o: { moduli: [{ n, tempi: distribuzione, tau: tempo medio, P: S×S }], S, K: M×M, sparsi: dispersione delle velocità, seme, unita: quante unità registrare o 0 } */
  class Dinamica {
    constructor(o) {
      this.o = o; const M = this.M = o.moduli.length, S = this.S = o.S, N = this.N = o.moduli.reduce((s, m) => s + m.n, 0), g = casuale(o.seme * 7919 + 13); this.dt = o.dt || DT; let p = W.base() + 15 & ~15; const prendi = (C, n) => { const a = p; p = p + C.BYTES_PER_ELEMENT * n + 15 & ~15; return [C, a, n]; };
      this.a = { s: prendi(Uint8Array, N), eta: prendi(Float32Array, N), mod: prendi(Uint8Array, N), v: prendi(Float32Array, N), H: prendi(Float32Array, M * A), P: prendi(Float32Array, M * S * S), K: prendi(Float32Array, M * M), E: prendi(Float32Array, M * S), f: prendi(Float32Array, M * S) }; this.libero = p; this.cresci(p);
      const t = k => this.v(k), mod = t('mod'), v = t('v'), s = t('s'), eta = t('eta'); let i = 0; o.moduli.forEach((m, j) => { t('H').set(tassi(m.tempi, this.dt), j * A); m.P.forEach((r, x) => t('P').set(r, (j * S + x) * S)); for (let k = 0; k < m.n; k++, i++) { mod[i] = j; v[i] = (1 + (o.sparsi || 0) * gauss(g)) / m.tau; s[i] = o.uguali ? 0 : Math.floor(g() * S); eta[i] = g(); } });
      o.K.forEach((r, j) => t('K').set(r, j * M)); t('E').fill(0); W.semina(o.seme >>> 0);
    }
    cresci(b) { const m = W.memory; if (m.buffer.byteLength < b) m.grow(Math.ceil((b - m.buffer.byteLength) / 65536)); }
    v(k) { const [C, a, n] = this.a[k]; return new C(W.memory.buffer, a, n); }
    /** avanza per T tempi e registra ogni `ogni` passi: { f: [righe × M·S], u: stati delle unità o null, righe } */
    gira(T, ogni = 5, unita = false) {
      const n = Math.round(T / this.dt), R = Math.floor(n / ogni), out = this.libero, us = out + 4 * R * this.M * this.S + 15 & ~15; this.cresci(us + (unita ? R * this.N : 0) + 64); const a = k => this.a[k][1];
      const righe = W.passi(n, ogni, this.N, this.M, this.S, A, this.dt, a('s'), a('eta'), a('mod'), a('v'), a('H'), a('P'), a('K'), a('E'), a('f'), out, unita ? us : 0); return { f: new Float32Array(W.memory.buffer, out, righe * this.M * this.S).slice(), u: unita ? new Uint8Array(W.memory.buffer, us, righe * this.N).slice() : null, righe };
    }
  }
  const casuale = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, gauss = g => Math.sqrt(-2 * Math.log(1 - g())) * Math.cos(2 * Math.PI * g());
  root.JoiDinamica = { DT, A, tassi, avvia, Dinamica, casuale, gauss }; if (typeof module !== 'undefined') module.exports = root.JoiDinamica;
})(typeof window !== 'undefined' ? window : globalThis);
