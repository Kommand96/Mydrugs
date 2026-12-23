/* Joi 6.5.9 — gli stessi moduli della pagina fatti girare in Node, per misure e per preparare gli esempi del lettore. GPL-3.0. */
const fs = require('fs'), zlib = require('zlib'), path = require('path'), R = path.join(__dirname, '..', '..'), V = process.env.JOI_V659 || '/home/user/v659', D = path.join(V, 'pagina');
require(path.join(R, 'sft/js/sft655.js')); require(path.join(R, 'lettore/js/gettoni659.js')); require(path.join(R, 'lettore/js/lettura659.js')); for (const f of ['confronti659.js', 'risposta659.js', 'voci659.js']) if (fs.existsSync(path.join(R, 'lettore/js', f))) require(path.join(R, 'lettore/js', f));
const J = globalThis.JoiLettura, u8 = b => new Uint8Array(b.buffer, b.byteOffset, b.length), gz = f => u8(zlib.gunzipSync(fs.readFileSync(path.join(D, f))));
class Motore {   // un filo solo: per andare più veloci si aprono più processi
  constructor() { this.m = {}; const r = fs.readFileSync(path.join(V, 'mini_r.wasm')); this.w = new WebAssembly.Module(WebAssembly.validate(r) ? r : fs.readFileSync(path.join(V, 'mini_s.wasm'))); }
  modello(nome, u, max) { const x = new WebAssembly.Instance(this.w, {}).exports, p = x.alloca_(u.length); new Uint8Array(x.memory.buffer).set(u, p); const t = new Int32Array(u.slice(0, 64).buffer), c = x.crea(p, max), q = x.alloca_(4 * max); this.m[nome] = { x, c, q, max, nu: t[8], d: t[2] }; }
  async corri(nome, testi, media) { const m = this.m[nome]; return testi.map(ids => { const n = Math.min(ids.length, m.max); new Int32Array(m.x.memory.buffer, m.q, n).set(ids.slice(0, n)); const p = m.x.corri(m.c, m.q, 0, n, media ? 1 : 0); if (!media) return new Float32Array(m.x.memory.buffer, p, n * m.nu).slice(); const o = new Float32Array(m.nu + m.d); o.set(new Float32Array(m.x.memory.buffer, p, m.nu)); o.set(new Float32Array(m.x.memory.buffer, m.x.nascosto(m.c), m.d), m.nu); return o; }); }
}
function carica(lingue, cosa = {}) {
  const g = JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(D, 'gettoni.json.gz')))); globalThis.JoiGettoni.usa(g.voci, Float32Array.from(g.punti)); J.usa.grafo(gz('grafo.bin.gz')); for (const l of new Set(['en', ...lingue])) J.usa.nomi(l, gz(`nomi_${l}.bin.gz`)); if (cosa.solo !== 'grafo') { J.usa.vettori(gz('vettori.bin.gz')); J.usa.teste(gz('teste.bin.gz')); } if (globalThis.JoiConfronti && fs.existsSync(path.join(D, 'confronti.bin.gz'))) globalThis.JoiConfronti.usa(gz('confronti.bin.gz')); if (cosa.solo === 'grafo') return J;
  const f = fs.openSync(path.join(D, 'testi.bin'), 'r'); J.usa.testi({ leggi: async (a, b) => { const x = Buffer.alloc(b - a); fs.readSync(f, x, 0, b - a, a); return u8(x); } });
  if (globalThis.JoiVoci && cosa.voci) for (const l of lingue) if (fs.existsSync(path.join(D, `voci_${l}.bin.gz`))) { const f2 = fs.openSync(path.join(D, `vocit_${l}.bin`), 'r'); globalThis.JoiVoci.usa(l, gz(`voci_${l}.bin.gz`), { leggi: async (a, b) => { const x = Buffer.alloc(b - a); fs.readSync(f2, x, 0, b - a, a); return u8(x); } }); }
  const m = new Motore(); m.modello('trovatore', gz('trovatore.bin.gz'), 256); if (cosa.lettore) m.modello('lettore', gz('lettore.bin.gz'), 256); J.usa.motore(m); return J;
}
module.exports = { J, carica, gz, V, D };
