// Quante volte i fatti scattano dove non devono: domande di StackExchange (validazione), conversazione, domande di sviluppo e domande cieche della 6.5.7 (già consumate). node fatti_falsi.js
'use strict'; const fs = require('fs'), zlib = require('zlib'), { J } = require('./nodo.js'), LL = J.LINGUE, V = '/home/user/vitae/', leggi = p => fs.readFileSync(p, 'utf8');
(async () => {
  const tot = {}, sv = require('../../sapere/prove/sviluppo.json'), ci = require('../../sapere/prove/cieche.json'); const conv = leggi('/home/user/hannah/sft/conversazioni.jsonl').split('\n', 60000).filter(Boolean).map(JSON.parse).filter(d => d.split !== 'train').flatMap(d => d.turni.filter(t => t[0] === 'u' && /\?\s*$/.test(t[1])).map(t => t[1]));
  for (const L of LL) {
    await J.prepara(L); const R = L === 'en' ? JSON.parse(zlib.gunzipSync(fs.readFileSync(V + 'scambi_en.json.gz'))) : leggi(V + `scambi_${L}.jsonl`).trim().split('\n').map(JSON.parse); let tr = null; if (L !== 'en') { tr = {}; for (const l of leggi(`/home/user/hannah/sft/traduzioni_${L}.jsonl`).split('\n')) if (l) { const d = JSON.parse(l); tr[d.en] = d.t; } }
    const g = { stack: R.filter(d => d.p === 'val').map(d => d.q), conversazione: conv.map(t => tr ? tr[t] : t).filter(Boolean).slice(0, 1500), sviluppo: sv.map(d => d.q ? d.q[L] : d[L]).filter(Boolean), cieche657: ci.map(d => d.q[L]) };
    for (const k in g) { const c = []; for (const q of g[k]) { const r = await J.rispondi(q, L); if (r) c.push(q + ' => ' + r.testo.slice(0, 130)); } tot[k] = tot[k] || {}; tot[k][L] = c.length + '/' + g[k].length; const n = k === 'conversazione' ? 5 : k === 'stack' ? 3 : 9; for (const x of c.slice(0, n)) console.log(k, L, '|', x); }
  }
  console.log(JSON.stringify(tot));
})();
