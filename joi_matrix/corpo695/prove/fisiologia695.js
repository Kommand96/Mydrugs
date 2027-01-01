// Joi 6.9.5 — il corpo fisiologico con lo sforzo che arriva dal corpo fisico, senza pagina. GPL-3.0.
// uso: node fisiologia695.js <cartella del corpo> <scenario>      scenari: riposo:<ore>, comportamento:<nome>:<minuti>, sforzo:<watt>:<minuti>, scatti:<watt>:<minuti>
'use strict';
const fs = require('fs'), path = require('path'), J = path.join(__dirname, '../../omeostasi/js'), D = path.resolve(process.argv[2]), [che, a, b] = process.argv[3].split(':');
const { Corpo, installaRisorse } = require(J + '/corpo.js'); const A = require(J + '/azioni.js');
(async () => {
  const M = await require(D + '/joicorpo_pagina.js')({ print: () => {}, printErr: () => {} });
  const r = fs.readFileSync(D + '/risorse_corpo.js', 'utf8'); await installaRisorse(M, r.match(/["'`]([A-Za-z0-9+/=]{1000,})["'`]/)[1]);
  const m = JSON.parse(fs.readFileSync(D + '/corpo_variabili.json')); const c = new Corpo(M, m).avvia({ risorse: '/risorse', tolleranza: 1e-5 }), g = new A.CorpoCheAgisce(c);
  const B = 'busConnector.', V = { FC: [B + 'HeartVentricleRate', 60], PA: [B + 'SystemicArtys_Pressure', 1 / 133.322], GC: [B + 'CardiacOutput', 6e4], VE: [B + 'BreathingTotalVentilation', 6e4], FR: [B + 'RespiratoryCenter_RespRate', 60], pCO2: [B + 'CO2Artys_pCO2', 1 / 133.322], sO2: [B + 'O2Artys_sO2', 1], sO2m: [B + 'skeletalMuscle_sO2', 1], lat: [B + 'skeletalMuscle_cLactate', 1], pH: [B + 'BloodPh_ArtysPh', 1], gl: [B + 'Glucose', 1], osm: [B + 'ECFVOsmolarity', 1], T: [B + 'rightHeart_T', 1, -273.15], Tm: [B + 'skeletalMuscle_T', 1, -273.15], pelle: [B + 'skin_BloodFlow', 6e4], sud: [B + 'SweatGland_H2ORate', 1] };
  const riga = () => Object.entries(V).filter(([k, v]) => c.mappa[v[0]]).map(([k, v]) => k + ' ' + (c.leggi(v[0]) * v[1] + (v[2] || 0)).toPrecision(4)).join(' ');
  for (let i = 0; i < 600; i++) { g.respiro.passo(1); if (!c.passo(1)) { console.log(process.argv[3], 'fermo nel riscaldamento', i); return; } }
  g.fai(0); for (let i = 0; i < 300; i++) g.passo(1); console.log(process.argv[3], 't0', riga());
  const T = che === 'riposo' ? a * 3600 : che === 'comportamento' ? b * 60 : b * 60; if (che === 'comportamento') g.fai(g.nomi.indexOf(a));
  let vivo = true, t0 = Date.now(); const dire = Math.max(300, T / 6);
  for (let i = 0; i < T + (che === 'riposo' ? 0 : 1200) && vivo; i++) {
    if (i === T && che === 'comportamento') g.fai(0);
    if (i < T && che === 'sforzo') g.muovi({ J: +a, hz: .5, gambe: +a, postura: 1 });
    if (i < T && che === 'scatti' && i % 60 < 20) g.muovi({ J: 3 * a, hz: .5, gambe: 3 * a, postura: 1 });      // venti secondi sì e quaranta no: stessa media
    vivo = g.passo(1); if ((i + 1) % dire === 0 || i === T - 1) console.log(process.argv[3], ((i + 1) / 60).toFixed(0) + '′', 'W', g.comandi.ora.wattMoto.toFixed(1), riga());
  }
  console.log(process.argv[3], vivo ? 'fine' : 'SOLUTORE FERMO a ' + c.tempo + ' ' + c.ultimoErrore, 'falliti', c.passiFalliti, 'J entrati', g.sforzo.entrati.toFixed(0), 'pagati', g.sforzo.pagati.toFixed(0), 'riserva', g.sforzo.riserva.toFixed(1), ((Date.now() - t0) / 1000).toFixed(0) + ' s');
})();
