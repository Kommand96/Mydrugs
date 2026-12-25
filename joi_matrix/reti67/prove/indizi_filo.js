/* Joi 6.7 — aggiunge a ogni domanda di seguito: quali candidati sono legati nel grafo alla risposta vera (per capire a chi si riferiva) e quanto il nome di ognuno è ancora
 * nei 3072 neuroni di memoria del Brain, passo per passo. GPL-3.0. Uso: node indizi_filo.js brano670.js estratti.jsonl uscita.jsonl */
'use strict'; const fs = require('fs'), { J, carica } = require('../../lettore/prove/nodo659.js'), [, , B, IN, OUT] = process.argv; carica(['en'], { solo: 'grafo' }); const G = J.G, byQ = new Map(); for (let e = 0; e < G.qid.length; e++) byQ.set('Q' + G.qid[e], e);
globalThis.window = globalThis; const E = new Function(fs.readFileSync(B, 'utf8') + '\nreturn { Nucleo670, BRAIN670, textEmbed };')(), N = new E.Nucleo670(1024, 1024, 20261225, .9), media = v => v.reduce((a, b) => a + b, 0) / v.length;
const legati = new Map(), vicini = e => { if (!legati.has(e)) { const s = new Set(); for (const R of J.righe(e)) for (const [, , f] of R.sp) if (f >= 0 && (G.ko[f] & 3) === 0) { s.add(G.x[f]); } legati.set(e, s); } return legati.get(e); };
const out = fs.createWriteStream(OUT); for (const l of fs.readFileSync(IN, 'utf8').trim().split('\n')) { const r = JSON.parse(l); let m = new Float32Array(E.BRAIN670.mem); const O = [];
  r.T.forEach((t, i) => { const v = E.textEmbed(t.t, 1024); m = N.memoria(m, v, media(v), 1); const C = new Map(); for (const h of r.T.slice(0, i)) for (const x of [...h.dom, ...h.rsp]) if (!C.has(x.e)) C.set(x.e, x.lab);
    const ris = t.ris.map(q => byQ.get(q)).filter(x => x !== undefined), W = {}; for (const [e, lab] of C) W[e] = { v: ris.some(x => vicini(e).has(x) || vicini(x).has(e)) ? 1 : 0, b: Array.from(N.presenza(m, lab)).slice(0, 14).map(x => +x.toFixed(3)) }; O.push(W);
    const a = E.textEmbed(t.rt, 1024); m = N.memoria(m, a, media(a), 1); });
  out.write(JSON.stringify({ conv: r.conv, C: O }) + '\n'); } out.end();
