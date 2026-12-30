// Joi 6.9.5 — il lavoratore del motore (WebAssembly) senza pagina: serie di ripetizioni, energia, fatica. GPL-3.0.
// uso: node motore695.js <cartella con joi_cmc.mjb, parametri.bin, episodio_XX.bin> <prova>    prove: cieca:<primo>:<ultimo>[:senza], serie:<episodio>:<da>:<periodo>:<n>[:affatica]
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), Q = path.join(__dirname, '../..'), D = path.resolve(process.argv[2]), [che, ...a] = process.argv[3].split(':');
const glue = fs.readFileSync(process.env.MOTORE || Q + '/motore_c/wasm/joi_motore_pagina.js', 'utf8'), lav = fs.readFileSync(Q + '/joi65/worker_motore.js', 'utf8');
const L = []; let attesa = null; const senza = a[2] === 'senza';
const mondo = { console, performance, setTimeout, setInterval, clearInterval, WebAssembly, TextDecoder, TextEncoder, URL, atob, Buffer, process, require, __dirname, __filename, MessageChannel,
  postMessage(m) { L.push(m); if (attesa && attesa(m)) { attesa = null; } } };
mondo.self = mondo.globalThis = mondo; vm.createContext(mondo); vm.runInContext(glue + '\n;' + lav.replace("let W = null", "var W = null"), mondo);
const manda = (m) => mondo.onmessage({ data: m }), aspetta = tipo => new Promise((si, no) => { attesa = m => { if (m.tipo === 'errore') { no(new Error(m.messaggio)); return true; } if (m.tipo === tipo) { si(m); return true; } }; });
const ab = f => { const b = fs.readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
(async () => {
  const n = fs.readdirSync(D).filter(f => /^episodio_\d\d\.bin$/.test(f)).sort(); let p = aspetta('pronto'); manda({ cmd: 'carica', mjb: ab(D + '/joi_cmc.mjb'), parametri: ab(D + '/parametri.bin'), episodi: n.map(f => ab(D + '/' + f)), iniziale: 0 }); await p;
  if (!mondo.W._jp_energia) { const v = 8 * (mondo.W.HEAPF64.length - 40); Object.assign(mondo.W, { _jp_energia: () => v, _jp_fatica() {}, _jp_recupera() {}, _jp_posto_fatica: () => v, _jp_metti_fatica() {} }); }   // motore vecchio, per il confronto
  if (senza) mondo.W._jp_fatica(0);
  if (che === 'cieca') for (let i = +a[0]; i <= +a[1]; i++) {
    if (!senza) { mondo.W._jp_posto_fatica(); manda({ cmd: 'fatica', regioni: [0, 0, 0, 0, 0, 0, 0] }); }
    p = aspetta('fine'); const k = L.length; manda({ cmd: 'avvia', i }); const f = await p, e = f.esito, En = L.slice(k).filter(m => m.tipo === 'energia');
    console.log(i, e.caduta ? 'CADE ' + e.durata.toFixed(2) : 'in piedi', 'errore', e.errore_rms_gradi.toFixed(6), 'W', (f.J / En.reduce((s, m) => s + m.dt, 0)).toFixed(1), 'fatica', Math.max(0, ...En.map(m => m.massima)).toFixed(3), e.tempo_reale.toFixed(2) + '×');
  } else {
    const [i, da, periodo, q, aff] = a.map(Number); if (aff) manda({ cmd: 'fisiologia', affatica: aff, recupera: 1 });
    p = aspetta('fine'); manda({ cmd: 'avvia', i, serie: { da, periodo, n: q } }); const f = await p, G = L.filter(m => m.giro);
    console.log(process.argv[3], f.esito.caduta ? 'CADE ' + f.esito.durata.toFixed(2) : 'in piedi', JSON.stringify(f.serie), 'J', f.J.toFixed(0), f.esito.tempo_reale.toFixed(2) + '×', 'hz', G.length && (G.reduce((s, m) => s + m.hz, 0) / G.length).toFixed(2), 'fatica', G.map(m => m.massima.toFixed(2)).join(' '), 'regioni', (G.length ? G[G.length - 1].fatica : []).map(x => x.toFixed(2)).join(' '));
  }
  process.exit(0);
})().catch(e => { console.log('ERRORE', e); process.exit(1); });
