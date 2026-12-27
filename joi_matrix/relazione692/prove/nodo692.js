/* Joi 6.9.2 — il modulo della relazione fatto girare in Node, con gli stessi codificatori della pagina. GPL-3.0. */
const fs = require('fs'), zlib = require('zlib'), path = require('path'), u8 = b => new Uint8Array(b.buffer, b.byteOffset, b.length), gz = f => u8(zlib.gunzipSync(fs.readFileSync(f)));
function carica(blocco) {
  const { carica: c } = require('../../lettore/prove/nodo659.js'); c(['it']); const S = globalThis.JoiSFT; S.usaModello(S.daBuffer(gz('/home/user/hannah/sft/esportato/modello.bin.gz'))); globalThis.JoiCerca = { prepara: async () => {} };
  { const H = S.Hvec || null; if (!H) { const v = require('vm'), t = fs.readFileSync(path.join(__dirname, '../../sft/js/sft655.js'), 'utf8').replace('root.JoiSFT = { LINGUE,', 'root.JoiSFT = { Hvec, LINGUE,'), m = S; v.runInThisContext('(function(module, exports){' + t + '\n})')({ exports: {} }, {}); const N = globalThis.JoiSFT; N.usaModello(N.daBuffer(gz('/home/user/hannah/sft/esportato/modello.bin.gz'))); } } require('../js/minori692.js'); require('../js/relazione692.js'); globalThis.JoiRelazione.leggi(gz(blocco || process.env.BLOCCO || path.join(__dirname, '..', 'dati', 'relazione692.bin.gz'))); return globalThis.JoiRelazione;
}
module.exports = { carica, gz };
