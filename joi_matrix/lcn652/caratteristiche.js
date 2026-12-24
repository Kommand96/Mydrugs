// Caratteristiche di lettura (sviluppo e test) di una rete: node caratteristiche.js m stato.json|pagina uscita.json [da a]
// "pagina": lo stato della rete della pagina (LCN61_DATA); altrimenti uno stato salvato da addestra.js (stessa forma).
const { carica, rete, caratteristiche } = require('./lcn_pop.js'); const fs = require('fs');
const [m, S, OUT] = process.argv.slice(2);
const D = JSON.parse(fs.readFileSync('/home/user/joi65/lcn/lcn61_data_pagina.json'));
const C = JSON.parse(fs.readFileSync('/home/user/joi65/lcn/corpus_lcn.json'));
const st = S === 'pagina' ? D : (s => { for (const k of ['lamL', 'mu', 'lam0', 'mu0']) if (s[k] === null) delete s[k]; return Object.assign({}, D, s, { counts: D.counts }); })(JSON.parse(fs.readFileSync(S)));
const L = carica(+m); const { net } = rete(L, st, { stato: true });
const t0 = Date.now();
const R = { m: +m, stato: S, dev: caratteristiche(net, C.dev), test: caratteristiche(net, C.test), counts: D.counts, ms: 0 };
R.ms = Date.now() - t0; fs.writeFileSync(OUT, JSON.stringify(R)); console.log('fatto', OUT, R.dev.length, R.test.length, R.ms);
