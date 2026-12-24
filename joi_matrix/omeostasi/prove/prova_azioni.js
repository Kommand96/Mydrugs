// Joi 6.5.3 — prova dei comportamenti sul corpo vero (Node). GPL-3.0.
// Ogni comportamento parte da un corpo nuovo, riscaldato dieci minuti a riposo, e viene tenuto per
// la durata chiesta. Cosi' le righe sono confrontabili fra loro e con la riga «riposare».
// Uso: node prova_azioni.js <cartella della costruzione> <cartella del corpo> [secondi]
'use strict';
const fs = require('fs'), path = require('path');
const COSTR = process.argv[2], CORPO = process.argv[3], DURATA = parseFloat(process.argv[4] || '1800');
const RADICE = '/home/user/mydrugs/joi_matrix/omeostasi/js/';
globalThis.self = globalThis;
require(RADICE + 'corpo.js');
require(RADICE + 'azioni.js');
const fattoria = require(path.join(COSTR, 'joicorpo.js'));
const mappa = JSON.parse(fs.readFileSync(path.join(CORPO, 'corpo_variabili.json'), 'utf8'));

function copia(M, da, a) {
  try { M.FS.mkdir(a); } catch (e) {}
  for (const f of fs.readdirSync(da)) {
    const p = path.join(da, f);
    if (fs.statSync(p).isDirectory()) copia(M, p, a + '/' + f);
    else M.FS.writeFile(a + '/' + f, fs.readFileSync(p));
  }
}

const SPIA = {
  T: 'busConnector.rightHeart_T', pH: 'busConnector.BloodPh_ArtysPh',
  glu: 'busConnector.Glucose', osm: 'busConnector.ECFVOsmolarity',
  FC: 'busConnector.HeartVentricleRate', PA: 'busConnector.SystemicArtys_Pressure',
  sudore: 'busConnector.SweatGland_H2ORate', brividi: 'busConnector.HypothalamusShivering_NerveActivity',
  pelle: 'busConnector.Skin_BloodFlow', vescica: 'busConnector.BladderVolume_Mass',
  O2: 'busConnector.O2Artys_sO2', resp: 'busConnector.RespiratoryCenter_RespRate',
  GI: 'busConnector.GILumenVolume_Mass', gluAss: 'busConnector.Glucose_GILumenAbsorption',
  lattato: 'busConnector.skeletalMuscle_cLactate', calMusc: 'busConnector.MetabolismCaloriesUsed_SkeletalMuscleHeat'
};

async function nuovoCorpo() {
  const silenzio = process.env.JOI_VERBOSO ? {} : { print: () => {}, printErr: () => {} };
  const M = await fattoria(silenzio);
  copia(M, path.join(CORPO, '556.fmutmp/resources'), '/risorse');
  copia(M, path.join(CORPO, 'io'), '/io');
  const corpo = new globalThis.JoiCorpoFisiologico(M, mappa).avvia();
  return corpo;
}

(async () => {
  const leggi = (c) => { const r = {}; for (const k in SPIA) r[k] = c.mappa[SPIA[k]] ? c.leggi(SPIA[k]) : NaN; return r; };
  const riga = (e, r) => e.padEnd(21) + ' ' + Object.keys(SPIA).map(k => k + '=' + (isNaN(r[k]) ? '--' : r[k].toPrecision(6))).join(' ');

  const primo = await nuovoCorpo();
  const nomi = new globalThis.JoiAzioni.CorpoCheAgisce(primo).nomi;
  console.error('comportamenti: ' + nomi.join(', '));
  primo.chiudi();

  for (let a = 0; a < nomi.length; a++) {
    const corpo = await nuovoCorpo();
    const agire = new globalThis.JoiAzioni.CorpoCheAgisce(corpo);
    agire.stanchezzaSonno = 0.5;
    for (let i = 0; i < 600; i++) corpo.passo(1);     // dieci minuti a riposo
    if (a === 0) console.error('## ' + riga('(riposo a t=600)', leggi(corpo)));
    agire.fai(a);
    let ok = true, t = 0;
    const t0 = Date.now();
    for (; t < DURATA; t++) if (!agire.passo(1)) { ok = false; break; }
    console.error('## ' + riga(nomi[a] + (ok ? '' : ' KO@' + t), leggi(corpo)) +
      `  [${((Date.now() - t0) / 1000).toFixed(1)} s, sonno=${agire.stanchezzaSonno.toFixed(4)}]`);
    corpo.chiudi();
  }
})();
