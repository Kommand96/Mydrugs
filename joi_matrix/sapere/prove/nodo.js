// carica JoiSFT (caratteristiche) e JoiSapere fuori dalla pagina, dai file esportati
'use strict'; const fs = require('fs'), zlib = require('zlib'), path = require('path'), vm = require('vm');
const C = process.env.JOI_SAPERE || '/home/user/vitae/esportato', leggi = f => { const b = zlib.gunzipSync(fs.readFileSync(path.join(C, f))), u = new Uint8Array(b.length); u.set(b); return u; };
for (const f of ['../../sft/js/sft655.js', '../js/sapere657.js']) vm.runInThisContext(fs.readFileSync(path.join(__dirname, f), 'utf8'), { filename: f });
const J = globalThis.JoiSapere, txt = u => new TextDecoder().decode(u); let pronto = false;
exports.apri = L => { if (!pronto) { J.usaModello(J.daBuffer(leggi('modello.bin.gz'))); pronto = true; } J.usaTavola(L, JSON.parse(txt(leggi(`concetti_${L}.json.gz`)))); return J._bancaDa(L, JSON.parse(txt(leggi(`banca_${L}.json.gz`))), leggi(`vettori_${L}.bin.gz`)); };
exports.J = J;
