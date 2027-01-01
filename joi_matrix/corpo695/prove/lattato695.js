// Joi 6.9.5 — quanto ci mette il lattato a dimezzarsi dopo uno sforzo intenso, da ferma e muovendosi piano. GPL-3.0.
// uso: node lattato695.js <cartella del corpo> <watt nel recupero>
'use strict';
const fs = require('fs'), path = require('path'), J = path.join(__dirname, '../../omeostasi/js'), D = path.resolve(process.argv[2]), W = +process.argv[3];
const { Corpo, installaRisorse } = require(J + '/corpo.js'), A = require(J + '/azioni.js');
(async () => {
  const M = await require(D + '/joicorpo_pagina.js')({ print() {}, printErr() {} }); await installaRisorse(M, fs.readFileSync(D + '/risorse_corpo.js', 'utf8').match(/"([A-Za-z0-9+/=]{1000,})"/)[1]);
  const c = new Corpo(M, JSON.parse(fs.readFileSync(D + '/corpo_variabili.json'))).avvia({ risorse: '/risorse', tolleranza: 1e-5 }), g = new A.CorpoCheAgisce(c), L = () => c.leggi('busConnector.lactate');
  for (let i = 0; i < 700; i++) { g.respiro.passo(1); c.passo(1); } g.fai(0); const L0 = L();
  for (let i = 0; i < 240; i++) { g.muovi({ J: 260, hz: .2, gambe: 60, postura: 1 }); if (!g.passo(1)) return console.log('fermo', i); }      // sforzo con poco sangue ai muscoli: il lattato sale
  let Lp = L(), p = 0; const r = [];
  for (let i = 0; i < 40 * 60; i++) { if (W) g.muovi({ J: W, hz: 1, gambe: 60, postura: 1 }); if (!g.passo(1)) return console.log('fermo nel recupero', i); if (L() > Lp && i < 600) { Lp = L(); p = i; } if (i % 300 === 0) r.push(L().toFixed(2)); r.t = i; r.push; if (!r.meta && i > p && L() - L0 < (Lp - L0) / 2) r.meta = (i - p) / 60; }
  console.log('recupero a', W, 'W: riposo', L0.toFixed(2), 'picco', Lp.toFixed(2), 'mmol/l, dimezzamento', r.meta ? r.meta.toFixed(1) + ' min' : '> 40 min', r.join(' '));
})();
