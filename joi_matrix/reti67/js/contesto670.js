// ---- Joi 6.7: la piccola rete di contesto accanto alla rete a impulsi ----
// La rete a impulsi ha un neurone per passaggio a->b e ricorda poco più dell'ultimo livello; questa (GRU, 128 neuroni) legge tutti i livelli della frase
// fin qui e quante parole ha ognuno, e prevede il livello successivo. Pesi fissi, addestrati da strumenti/contesto670.py; la rete a impulsi resta per
// imparare dal vivo. I prodotti fra matrici girano nello stesso WebAssembly del Brain.
const CONTESTO670 = '@CONTESTO@', PESO_CONTESTO670 = 0.85;   // sullo sviluppo 1 sarebbe meglio di 3 millesimi, ma toglierebbe ogni voce a ciò che Joi impara dal vivo
class Contesto670 {
  constructor() {
    const b = atob(CONTESTO670), u = new Uint8Array(b.length); for (let i = 0; i < u.length; i++) u[i] = b.charCodeAt(i); const w = new Float32Array(u.buffer);
    const n = atob(NUCLEO670), m = new Uint8Array(n.length); for (let i = 0; i < m.length; i++) m[i] = n.charCodeAt(i); const x = this.W = new WebAssembly.Instance(new WebAssembly.Module(m), {}).exports;
    let p = (x.base() + 63) & ~63, o = 0; const T = [['a', 11 * 32], ['b', 8 * 16], ['wi', 384 * 48], ['wh', 384 * 128], ['bi', 384], ['bh', 384], ['wo', 11 * 128], ['bo', 11], ['x', 48], ['h', 128], ['yi', 384], ['yh', 384], ['z', 12]];
    const manca = Math.ceil((p + 4 * T.reduce((s, t) => s + t[1], 0) - x.memory.buffer.byteLength) / 65536); if (manca > 0) x.memory.grow(manca); this.p = {};
    for (const [k, q] of T) { this.p[k] = p; this[k] = new Float32Array(x.memory.buffer, p, q); p += q * 4; if (o < w.length) { this[k].set(w.subarray(o, o + q)); o += q; } }
  }
  da_capo() { this.h.fill(0); return this; }
  /** entra nel livello b (0..10) con n parole: torna log P(livello successivo | tutta la frase), senza START e senza b stesso */
  passo(b, n) {
    const { W, p, h, yi, yh, bi, bh, x, z } = this, s = v => 1 / (1 + Math.exp(-v)); x.set(this.a.subarray(b * 32, b * 32 + 32)); n = Math.min(n, 7); x.set(this.b.subarray(n * 16, n * 16 + 16), 32);
    W.mv(p.wi, p.x, p.yi, 384, 48); W.mv(p.wh, p.h, p.yh, 384, 128);
    for (let i = 0; i < 128; i++) { const r = s(yi[i] + bi[i] + yh[i] + bh[i]), k = s(yi[128 + i] + bi[128 + i] + yh[128 + i] + bh[128 + i]); h[i] = (1 - k) * Math.tanh(yi[256 + i] + bi[256 + i] + r * (yh[256 + i] + bh[256 + i])) + k * h[i]; }
    W.mv(p.wo, p.h, p.z, 11, 128); const o = new Array(11); let mx = -Infinity, S = 0; for (let c = 0; c < 11; c++) { o[c] = c && c !== b ? z[c] + this.bo[c] : -Infinity; mx = Math.max(mx, o[c]); } for (const v of o) S += Math.exp(v - mx); S = Math.log(S) + mx; return o.map(v => v - S);
  }
}
let contesto670 = null; const reteContesto670 = () => contesto670 || (contesto670 = new Contesto670());
/** unisce i punteggi della catena (con la spinta della rete a impulsi) e la previsione lp della rete di contesto: dentro i passaggi verso un altro livello P ∝ catena^(1-w) · contesto^w,
 *  e quanto sia probabile restare nel livello non cambia. Lo stato di Joi (cautela, energia…) si aggiunge dopo, a piena forza */
function contestoNellaCatena670(tipi, base, from, lp, w = PESO_CONTESTO670) {
  const I = []; tipi.forEach((t, i) => { if (t !== from && lp[LCN_IDX[t]] > -Infinity) I.push(i); }); if (I.length < 2) return base;
  const lse = v => { const m = Math.max(...v); return m + Math.log(v.reduce((s, x) => s + Math.exp(x - m), 0)); }, Z = lse(I.map(i => base[i])), q = I.map(i => (1 - w) * (base[i] - Z) + w * lp[LCN_IDX[tipi[i]]]), S = lse(q), o = base.slice(); I.forEach((i, k) => { o[i] = Z + q[k] - S; }); return o;
}
