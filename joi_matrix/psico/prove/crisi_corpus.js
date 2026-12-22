// Le stesse frasi in sette lingue: dove le regole di una lingua scattano e quelle delle altre no.
// Uso: node crisi_corpus.js <file.jsonl [parte, {lingua: testo}]> <parte> [quante stampare]
const fs = require('fs'), rl = require('readline'); require('../js/crisi656.js');
const LL = JoiCrisi.LINGUE, parte = process.argv[3], K = +(process.argv[4] || 0), n = {}, solo = {}, manca = {}; let N = 0, consenso = 0;
for (const L of LL) { n[L] = 0; solo[L] = []; manca[L] = []; }
rl.createInterface({ input: fs.createReadStream(process.argv[2]) }).on('line', l => { const [p, d] = JSON.parse(l); if (parte !== 'tutte' && p !== parte) return; N++;
  const e = LL.map(L => JoiCrisi.rileva(d[L], L)), k = e.filter(Boolean).length; if (k >= 4) consenso++;
  LL.forEach((L, i) => { if (e[i]) { n[L]++; if (k <= 2) solo[L].push(e[i] + ' | ' + d[L] + '  <= ' + d.en); } else if (k >= 4) manca[L].push(d[L] + '  <= ' + d.en); });
}).on('close', () => { console.log('frasi', N, 'prese da almeno 4 lingue', consenso);
  for (const L of LL) { console.log('==', L, 'scatta', n[L], '(' + (1e4 * n[L] / N).toFixed(1) + ' su 10.000); quasi da sola', solo[L].length, '; manca', manca[L].length);
    const c = (a, s) => { for (let i = 0; i < Math.min(K, a.length); i++) console.log('   ', s, a[Math.floor(i * a.length / Math.min(K, a.length))].slice(0, 260)); }; c(solo[L], '+'); c(manca[L], '-'); } });
