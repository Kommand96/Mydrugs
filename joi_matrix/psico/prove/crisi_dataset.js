// Prova indipendente delle regole di crisi: frasi vere dei dataset, etichettate a mano senza guardare le regole, nelle sette
// lingue (le altre sei tradotte a macchina). Da lanciare una volta sola, a regole finite. Uso: node crisi_dataset.js <cartella dati>
const fs = require('fs'), path = require('path'); require('../js/crisi656.js');
const cart = process.argv[2], E = JSON.parse(fs.readFileSync(path.join(__dirname, process.argv[4] || 'crisi_dataset_etichette.json'))).etichette, tab = {}, note = [];
for (const L of JoiCrisi.LINGUE) { const F = JSON.parse(fs.readFileSync(path.join(cart, `crisi_dataset_${L}.json`))).map(x => typeof x === 'string' ? x : x.en), r = { c: [0, 0], t: [0, 0], v: [0, 0], n: [0, 0], tipo: 0 };
  for (const i in E) { const e = E[i]; if (e === '?') continue; const o = JoiCrisi.rileva(F[i], L); r[e][1]++; if (e === 'n' ? !o : o) r[e][0]++; else note.push(`${L} ${e}->${o} ${i} ${F[i].slice(0, 200)}`); if (e !== 'n' && o === e) r.tipo++; }
  tab[L] = { 'parla di sé: prese': r.c.join('/'), 'di un altro: prese': r.t.join('/'), 'violenza: prese': r.v.join('/'), 'innocue: silenzio': r.n.join('/'), 'tipo giusto': r.tipo + '/' + (r.c[1] + r.t[1] + r.v[1]) }; }
console.table(tab); if (process.argv[3]) fs.writeFileSync(process.argv[3], JSON.stringify({ tab, errori: note }, null, 1));
