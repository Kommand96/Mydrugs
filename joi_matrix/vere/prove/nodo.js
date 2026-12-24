// carica JoiSFT (caratteristiche) e JoiFatti fuori dalla pagina, dai file esportati
'use strict'; const fs = require('fs'), zlib = require('zlib'), path = require('path'), vm = require('vm');
const C = process.env.JOI_VERE_ESP || '/home/user/vere/esportato', leggi = f => { const b = zlib.gunzipSync(fs.readFileSync(path.join(C, f))), u = new Uint8Array(b.length); u.set(b); return u; };
for (const f of ['../../sft/js/sft655.js', '../js/fatti658.js']) vm.runInThisContext(fs.readFileSync(path.join(__dirname, f), 'utf8'), { filename: f });
globalThis.JoiSFT.blocco = async id => leggi(id.replace('j658_', '') + '.bin.gz'); exports.J = globalThis.JoiFatti; exports.leggi = leggi;
