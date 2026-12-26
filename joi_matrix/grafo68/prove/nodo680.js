/* Joi 6.8 — la catena della pagina in Node, senza browser: VERS=68 (filo riaddestrato e rete del grafo) o VERS=67 (com'era), con la metacognizione. GPL-3.0. */
'use strict'; const fs = require('fs'), path = require('path'), zlib = require('zlib'), V68 = (process.env.VERS || '68') === '68', D = path.join(__dirname, '..', 'dati'); if (V68) process.env.JOI_INNESTI = path.join(__dirname, '..', 'strumenti', 'innesti680.json'); else delete process.env.JOI_INNESTI;
const N = require('../../metacognizione/prove/nodo660.js'), apri = f => new Uint8Array(zlib.gunzipSync(fs.readFileSync(f))), Meta = N.conMeta(path.join(N.Q, 'metacognizione/dati/esperienza.bin.gz')); N.gira('reti67/js/filo670.js', N.innesta('filo670')); globalThis.JoiFilo.daBlocco(apri(V68 ? path.join(D, 'filo680.bin.gz') : path.join(N.Q, 'reti67/dati/filo670.bin.gz')));
if (V68) { N.gira('grafo68/js/grafo680.js'); globalThis.JoiGrafo.daBlocco(apri(path.join(D, 'grafo680.bin.gz'))); }
/** la catena della chat: turni [{ q, a }] già detti (le risposte sono quelle vere del dataset), poi la domanda; torna la risposta di cerca659 */
async function chiedi(testo, l, turni, conv) {
  const F = globalThis.JoiFilo, C = N.C; await C.prepara(l); F.CFG.ultimo = null; let t = /[?？]\s*$/.test(testo) ? testo : testo + '?';
  if (turni && turni.length) { F.dimentica(conv); for (const y of turni) { F.CFG.ultimo = null; const q = /[?？]\s*$/.test(y.q) ? y.q : y.q + '?', c = await F.completa(q, l, conv); await F.osserva(conv, q, y.a || '', l, true); void c; } t = await F.completa(t, l, conv); }
  const fa = await N.F.rispondi(t, l).catch(() => null), r = await C.rispondi(t, l, fa && fa.testo ? fa : null, false); return { t, u: F.CFG.ultimo, r };
}
module.exports = { ...N, V68, Meta, chiedi };
