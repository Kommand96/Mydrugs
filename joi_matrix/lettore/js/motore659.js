/* Joi 6.5.9 — motore659.js: fa girare mini.c (WebAssembly) in uno o più «worker», così la pagina non si blocca. GPL-3.0. */
(function (root) {
  'use strict';
  const LAVORO = `
let M = {}, W = null;
onmessage = async e => { const d = e.data; try {
  if (d.wasm) { W = await WebAssembly.compile(d.wasm); postMessage({ n: d.n }); return; }
  if (d.pesi) { const i = await WebAssembly.instantiate(W, {}), x = i.exports, u = new Uint8Array(d.pesi), p = x.alloca_(u.length); if (!p) throw new Error('memoria'); new Uint8Array(x.memory.buffer).set(u, p); const c = x.crea(p, d.max), q = x.alloca_(4 * d.max); M[d.nome] = { x, c, q, max: d.max, nu: (new Int32Array(u.buffer, u.byteOffset, 9))[8], d: (new Int32Array(u.buffer, u.byteOffset, 9))[2] }; postMessage({ n: d.n }); return; }
  const m = M[d.nome], t = performance.now(), r = d.testi.map(ids => { const n = Math.min(ids.length, m.max); new Int32Array(m.x.memory.buffer, m.q, n).set(ids.subarray ? ids.subarray(0, n) : ids.slice(0, n)); const p = m.x.corri(m.c, m.q, 0, n, d.media ? 1 : 0); const f = new Float32Array(m.x.memory.buffer, p, (d.media ? 1 : n) * m.nu); if (!d.media) return f.slice(); const o = new Float32Array(m.nu + m.d); o.set(f); o.set(new Float32Array(m.x.memory.buffer, m.x.nascosto(m.c), m.d), m.nu); return o; });
  postMessage({ n: d.n, r, ms: performance.now() - t }, r.map(a => a.buffer));
} catch (err) { postMessage({ n: d.n, errore: String(err && err.message || err) }); } };`;
  /* con media = true ogni risultato è [testa…, media dei gettoni…] */
  class Motore {
    constructor(fili) { const u = URL.createObjectURL(new Blob([LAVORO], { type: 'text/javascript' })); this.w = Array.from({ length: fili }, () => { const w = new Worker(u); w.attese = new Map(); w.onmessage = e => { const f = w.attese.get(e.data.n); w.attese.delete(e.data.n); if (f) e.data.errore ? f[1](new Error(e.data.errore)) : f[0](e.data); }; w.onerror = e => { for (const f of w.attese.values()) f[1](new Error(e.message || 'worker')); w.attese.clear(); }; w.carico = 0; return w; }); this.n = 0; this.ms = 0; }
    _di(w, d) { return new Promise((si, no) => { d.n = ++this.n; w.attese.set(d.n, [si, no]); w.postMessage(d); }); }
    avvia(wasm) { return Promise.all(this.w.map(w => this._di(w, { wasm }))); }
    modello(nome, pesi, max, soli) { return Promise.all(this.w.slice(0, soli || this.w.length).map(w => { w.sa = (w.sa || new Set()).add(nome); return this._di(w, { nome, pesi, max }); })); }
    /** testi: elenco di gettoni; li divide fra i worker, i più lunghi prima */
    async corri(nome, testi, media) {
      const ww = this.w.filter(w => w.sa && w.sa.has(nome)), parti = ww.map(() => []), peso = ww.map(() => 0), o = new Array(testi.length); testi.map((t, i) => [t.length * (t.length + 300), i]).sort((a, b) => b[0] - a[0]).forEach(([p, i]) => { let k = 0; for (let j = 1; j < ww.length; j++) if (peso[j] < peso[k]) k = j; peso[k] += p; parti[k].push(i); });
      await Promise.all(ww.map(async (w, k) => { if (!parti[k].length) return; const r = await this._di(w, { nome, testi: parti[k].map(i => testi[i]), media }); this.ms += r.ms; r.r.forEach((x, j) => { o[parti[k][j]] = x; }); })); return o;
    }
    ha(nome) { return this.w.some(w => w.sa && w.sa.has(nome)); }
    chiudi() { this.w.forEach(w => w.terminate()); }
  }
  // le istruzioni «relaxed» sono più veloci; dove mancano si usa la versione di base, con gli stessi risultati interi
  root.JoiMotore = { Motore, scegli: (r, s) => { try { return WebAssembly.validate(r) ? r : s; } catch { return s; } } };
})(typeof window !== 'undefined' ? window : globalThis);
