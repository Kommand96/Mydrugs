// Misura delle regole di crisi sull'insieme scritto prima delle regole. Uso: node crisi.js [file.json]
const fs = require('fs'), path = require('path'); require('../js/crisi656.js');
const f = process.argv[2] || path.join(__dirname, 'crisi_verifica.json'), S = JSON.parse(fs.readFileSync(f));
const out = {}; let err = [];
for (const [L, d] of Object.entries(S)) { const r = out[L] = {};
  for (const [k, l] of Object.entries(d)) { let ok = 0, pr = 0;
    for (const t of l) { const e = JoiCrisi.rileva(t, L); if (k === 'n' ? !e : e === k) ok++; else err.push(L + ' ' + k + '->' + e + ': ' + t); if (k !== 'n' && e) pr++; }
    r[k] = ok + '/' + l.length + (k !== 'n' && pr !== ok ? ' (prese ' + pr + ')' : ''); } }
console.table(out); console.log(err.join('\n'));
