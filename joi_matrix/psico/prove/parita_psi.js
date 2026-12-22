const fs = require('fs'), z = require('zlib'), [c655, cp, casi] = process.argv.slice(2), g = p => { const b = z.gunzipSync(fs.readFileSync(p)); return new Uint8Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
let src = fs.readFileSync(__dirname + '/../../sft/js/sft655.js', 'utf8').replace('root.JoiSFT = { LINGUE,', 'root.JoiSFT = { Hvec, blocco, LINGUE,'); (0, eval)(src);
require('../js/crisi656.js'); require('../js/apri656.js'); require('../js/psi656.js');
JoiSFT.usaModello(JoiSFT.daBuffer(g(c655 + '/modello.bin.gz'))); const M = JoiPsi.usaModello(JoiPsi.daBuffer(g(cp + '/modello.bin.gz')));
for (const L of JoiSFT.LINGUE) if (fs.existsSync(`${cp}/banca_${L}.json.gz`)) JoiPsi._bancaDa(L, JSON.parse(z.gunzipSync(fs.readFileSync(`${cp}/banca_${L}.json.gz`))), g(`${cp}/vettori_${L}.bin.gz`));
let ok = 0, dP = 0, dc = 0; const C = JSON.parse(fs.readFileSync(casi));
for (const c of C) { const P = JoiPsi.teste(c.u), t = JoiPsi.temiDi(P).reduce((a, b) => a | 1 << b, 0), m = JoiPsi.migliori(c.L, c.u, c.p, c.h, { temi: c.temi, fase: c.fase })[0]; P.forEach((p, i) => dP = Math.max(dP, Math.abs(p - c.P[i]))); dc = Math.max(dc, Math.abs(m.cos - c.cos)); if (t === c.temi && (m.testo === c.testo || Math.abs(m.cos - c.cos) < 1e-5)) ok++; else console.log('DIVERSO', c.L, c.u.slice(0, 60)); }
console.log(`parità ${ok}/${C.length}, scarto massimo P ${dP.toExponential(1)}, coseno ${dc.toExponential(1)}`); process.exit(ok === C.length ? 0 : 1);
