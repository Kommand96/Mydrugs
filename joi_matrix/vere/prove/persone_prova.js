// Vicinanza fra domande nuove e banca di risposte: domande di sviluppo, StackExchange (validazione), conversazione. Serve a scegliere le due soglie. node persone_prova.js [mostra]
'use strict'; const fs = require('fs'), path = require('path'), vm = require('vm'), zlib = require('zlib'), S = require('../../sapere/prove/nodo.js'), { leggi } = require('./nodo.js'), V = '/home/user/vitae/';
vm.runInThisContext(fs.readFileSync(path.join(__dirname, '../js/persone658.js'), 'utf8')); const P = JoiPersone, td = new TextDecoder(), sv = require('../../sapere/prove/sviluppo.json'), ci = require('../../sapere/prove/cieche.json'), g = {};
for (const L of P.LINGUE) {
  S.apri(L); const u = leggi(`persone_${L}.bin.gz`), n = new DataView(u.buffer).getUint32(0, true); P._bancaDa(L, JSON.parse(td.decode(u.subarray(4, 4 + n))), new Int8Array(u.buffer, 4 + n));
  const R = L === 'en' ? JSON.parse(zlib.gunzipSync(fs.readFileSync(V + 'scambi_en.json.gz'))) : fs.readFileSync(V + `scambi_${L}.jsonl`, 'utf8').trim().split('\n').map(JSON.parse), G = { sviluppo: sv.map(d => d.q[L]).filter(Boolean), cieche657: ci.map(d => d.q[L]), stack: R.filter(d => d.p === 'val').map(d => d.q) };
  for (const k in G) for (const q of G[k]) { const b = P.cerca(q, L); (g[k] = g[k] || []).push([b ? b.s : 0, L, q, b ? P._banche[L].A[b.i][0] : '', b ? P._banche[L].A[b.i][1].slice(0, 110) : '']); }
}
for (const k in g) { g[k].sort((a, b) => b[0] - a[0]); console.log('==', k, g[k].length, [.9, .85, .8, .75, .7, .65, .6, .55].map(s => s + ':' + g[k].filter(x => x[0] >= s).length).join(' ')); for (let i = 0; i < g[k].length && g[k][i][0] > .55; i += k === 'stack' ? Math.max(1, Math.floor(g[k].filter(x => x[0] > .55).length / 25)) : 1) console.log(g[k][i][0].toFixed(2), g[k][i].slice(1).join(' | ')); }
