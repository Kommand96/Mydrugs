// Addestramento da zero della rete a level crossing con m neuroni per level crossing (GPL-3.0).
// Parametri, alberi e regole della 6.1.2 (quelli della pagina, LCN61_DATA.P e morphHead); il codice è quello della pagina
// (lcn_pop.js). Le frasi del corpus di addestramento della pagina, in ordine, UNA ALLA VOLTA come nel browser (la 6.1.2 usava
// gruppi di 256 frasi in PyTorch, con gli aggiornamenti sommati). La 6.1.2 ha misurato che da 6.144 a 20.480 frasi la previsione
// non migliora: qui 20.480 frasi per ogni m, con stati intermedi per la curva d'apprendimento.
// Uso: node addestra.js m frasi cartella_uscita [punti di controllo separati da virgole]
const { carica, rete } = require('./lcn_pop.js'); const fs = require('fs');
const [m_, N_, OUT, CK_] = process.argv.slice(2);
const m = +m_, N = +N_ || 20480, CK = (CK_ || '5120,10240,20480').split(',').map(Number);
const D = JSON.parse(fs.readFileSync('/home/user/joi65/lcn/lcn61_data_pagina.json'));
const C = JSON.parse(fs.readFileSync('/home/user/joi65/lcn/corpus_lcn.json'));
fs.mkdirSync(OUT, { recursive: true });
const L = carica(m); const { net, compartimenti, msMorph } = rete(L, D, {});
console.log(JSON.stringify({ m, neuroni: L.LCN_NS, compartimenti, msMorph }));
const r6 = x => Math.round(x * 1e6) / 1e6;
const salva = k => {
  const G = {}; for (const g in net.G) G[g] = Array.from(net.G[g]);
  const st = { m, frasi: k, W: Array.from(net.W, r6), alive: Array.from(net.alive), Iteach: Array.from(net.Iteach), G, Pn: Array.from(net.Pn), n: net.n, stats: net.stats,
    ml: new Array(L.LCN_NS).fill(0), lamL: null, mu: null, lam0: null, mu0: null };
  fs.writeFileSync(`${OUT}/stato_m${m}_${k}.json`, JSON.stringify(st));
};
const t0 = Date.now();
for (let k = 0; k < N; k++) {
  net.observe(C.train[k], true);
  if (CK.includes(k + 1)) salva(k + 1);
  if ((k + 1) % 1024 === 0) {
    let syn = 0, wmax = 0; for (const w of net.W) { if (w > 0.01) syn++; if (w > wmax) wmax = w; }
    console.log(JSON.stringify({ frasi: k + 1, s: Math.round((Date.now() - t0) / 1000), neuroni: net.alive.reduce((a, b) => a + b, 0), sinapsi: syn, wmax: r6(wmax), stats: net.stats }));
  }
}
