/* Domande quotidiane («perché il mare è salato?»): il trovatore riordina gli articoli e le frasi scelti dalla 6.5.8. Prova fuori dalla pagina, su domande di sviluppo (già viste). GPL-3.0.
 * Uso: node riordina.js <uscita.json> [lingue] */
process.env.JOI_SAPERE = process.env.JOI_SAPERE || '/home/user/vere/sapere658'; const fs = require('fs'), path = require('path'), { apri, J: K } = require('../../sapere/prove/nodo.js'), { gz, D } = require('./nodo659.js'), zlib = require('zlib');
const g = JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(D, 'gettoni.json.gz')))); globalThis.JoiGettoni.usa(g.voci, Float32Array.from(g.punti)); const w = new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(path.join(D, '..', 'mini_r.wasm'))), {}).exports, u = gz('trovatore.bin.gz'), p0 = w.alloca_(u.length); new Uint8Array(w.memory.buffer).set(u, p0); const nu = new Int32Array(u.slice(0, 64).buffer)[8], c = w.crea(p0, 256), q0 = w.alloca_(1024);
function vett(ids) { const n = Math.min(256, ids.length); new Int32Array(w.memory.buffer, q0, n).set(ids.slice(0, n)); const v = new Float32Array(w.memory.buffer, w.corri(c, q0, 0, n, 1), nu).slice(); let s = 0; for (const x of v) s += x * x; s = Math.sqrt(s); return v.map(x => x / s); }
const D1 = globalThis.JoiGettoni.dividi, N = s => s.normalize('NFKC'), dom = t => vett([0, ...D1(N(t), 40).ids, 2]), bra = (t, b) => vett([0, ...D1(N(t) + ' :').ids.slice(0, 16), ...D1(N(b), 200).ids, 2]), cos = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s; };
const leggi = f => JSON.parse(fs.readFileSync(f)), R = path.join(__dirname, '../..'), X = [...leggi('/home/user/vere/sviluppo_pagina.json').map(x => ({ ...x, s: 'svil' })), ...leggi(R + '/vere/prove/cieche.json').filter(x => x.tipo === 'c').map(x => ({ ...x, s: '658' })), ...leggi(R + '/sapere/prove/cieche.json').map(x => ({ ...x, s: '657' }))];
(async () => {
  const o = [], LL = (process.argv[3] || 'it,en,es,fr,de,nl,pt').split(',');
  for (const L of LL) { apri(L); const B = K._banche[L];
    for (const x of X) { const q = x.q[L], re = x.attese.map(r => new RegExp(r, 'iu')), ok = t => re.every(r => r.test(t)), r = K.cerca(q, L, 20), tipo = K.tipoDomanda(q), qv = dom(q), so = K._modello().meta.soglie[L] || 0;
      const A = r.top.map(t => { const ff = B.A[t.i][2].map(z => z[1]), bl = []; for (const f of ff) { if (!bl.length || bl[bl.length - 1].length > 420) bl.push(f); else bl[bl.length - 1] += ' ' + f; } const cb = bl.map(b => cos(qv, bra(t.titolo, b))); return { i: t.i, t: t.titolo, s: t.s, nom: t.nominato, cb, bl, vecchia: null }; });
      for (const a of A.slice(0, 20)) a.vecchia = ok(K.componi(r, a.i, L, tipo).join(' ')); const f = A.map(a => ({ t: a.t, s: +a.s.toFixed(3), c: +Math.max(...a.cb).toFixed(3), v: a.vecchia, b: ok(a.bl[a.cb.indexOf(Math.max(...a.cb))]), n: a.nom })); o.push({ L, s: x.s, tipo: x.tipo, q, so, gate: K.cancello(q), f });
    } delete K._banche[L]; console.log(L, 'fatto'); }
  fs.writeFileSync(process.argv[2], JSON.stringify(o));
})();
