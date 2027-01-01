// Joi 6.5.3 — prova dell'anello intero (Node): corpo + comportamenti + CTCS-HRRL + se'. GPL-3.0.
// Uso: node prova_omeostasi.js <costruzione> <corpo> [ore] [decisione_s] [eps]
'use strict';
const fs = require('fs'), path = require('path');
const COSTR = process.argv[2], CORPO = process.argv[3];
const ORE = parseFloat(process.argv[4] || '2'), DEC = parseFloat(process.argv[5] || '10');
const EPS = process.argv[6] === undefined ? 0.30 : parseFloat(process.argv[6]);
const R = '/home/user/mydrugs/joi_matrix/omeostasi/js/';
globalThis.self = globalThis;
require(R + 'corpo.js'); require(R + 'azioni.js'); require(R + 'ctcs_hrrl.js'); require(R + 'se_omeostatico.js');
const fattoria = require(path.join(COSTR, 'joicorpo.js'));
const mappa = JSON.parse(fs.readFileSync(path.join(CORPO, 'corpo_variabili.json'), 'utf8'));
function copia(M, da, a) { try { M.FS.mkdir(a); } catch (e) {} for (const f of fs.readdirSync(da)) { const p = path.join(da, f); if (fs.statSync(p).isDirectory()) copia(M, p, a + '/' + f); else M.FS.writeFile(a + '/' + f, fs.readFileSync(p)); } }

(async () => {
  const M = await fattoria({ print: () => {}, printErr: () => {} });
  copia(M, path.join(CORPO, '556.fmutmp/resources'), '/risorse');
  copia(M, path.join(CORPO, 'io'), '/io');
  const corpo = new globalThis.JoiCorpoFisiologico(M, mappa).avvia();
  const agire = new globalThis.JoiAzioni.CorpoCheAgisce(corpo);
  const se = new globalThis.JoiSe.SeOmeostatico(corpo, { dBrain: 0, nAzioni: agire.nomi.length });
  const agente = new globalThis.JoiCTCS.AgenteCTCS({
    variabili: se.variabili.map((v, i) => ({ nome: v.nome, setPoint: se.setPoint[i], scala: v.scala, peso: v.peso })),
    azioni: agire.nomi, dt: DEC, eps: EPS
  });
  console.error('variabili interocettive: ' + se.variabili.map(v => v.nome).join(', '));
  if (se.mancanti.length) console.error('NON esposte dal corpo: ' + se.mancanti.join(', '));
  console.error('regolazioni del se\': ' + se.regolazioni.join(', '));
  console.error('comportamenti: ' + agire.nomi.join(', '));

  for (let i = 0; i < 600; i++) corpo.passo(1);     // dieci minuti a riposo
  se.azzeraRiferimenti();                           // i riferimenti sono quelli del corpo a regime
  se.variabili.forEach((v, i) => { agente.setPoint[i] = se.setPoint[i]; });

  const conti = new Array(agire.nomi.length).fill(0);
  let zPrima = null, azPrima = 0, spintaTot = 0, nDec = 0, errF = 0, errJ = 0;
  const N = Math.round(ORE * 3600 / DEC);
  const t0 = Date.now();
  let ok = true;
  for (let k = 0; k < N; k++) {
    const grezzi = se.osserva({ sonno: agire.stanchezzaSonno });
    const z = se.scarti(grezzi);
    se.impara(z);
    if (zPrima) { const a = agente.impara(zPrima, azPrima, z); errF += a.perditaF; errJ += a.residuoJ; }
    const deriva = se.prevedi(null, z, agire.azione, agire.stanchezzaSonno);
    se.allostasi(deriva, z); se.aggiornaAgente(agente);
    const scelta = agente.scegli(z);
    agire.fai(scelta.azione); conti[scelta.azione]++;
    zPrima = z; azPrima = scelta.azione;
    spintaTot += agente.spinta(z); nDec++;
    for (let i = 0; i < DEC; i++) { se.passo(1); if (!agire.passo(1)) { ok = false; break; } }
    if (!ok) { console.error('corpo fermo a t=' + corpo.tempo.toFixed(0) + ': ' + corpo.ultimoErrore); break; }
    if (k % Math.max(1, Math.round(N / 12)) === 0) {
      console.error(`t=${(corpo.tempo / 60).toFixed(1)} min  azione=${agire.nomi[scelta.azione].padEnd(20)} ` +
        `spinta=${agente.spinta(z).toFixed(4)} J=${agente.J.avanti(z).toFixed(4)} ` +
        `z=[${Array.from(z).map(x => x.toFixed(2)).join(' ')}]`);
    }
  }
  console.error('');
  console.error(`decisioni=${nDec}  spinta media=${(spintaTot / nDec).toFixed(4)}  ` +
    `perdita f=${(errF / Math.max(1, nDec)).toExponential(3)}  residuo J=${(errJ / Math.max(1, nDec)).toExponential(3)}`);
  console.error('scelte: ' + agire.nomi.map((n, i) => `${n}=${conti[i]}`).join(' '));
  console.error('errore medio del se\' per variabile:');
  const r = se.rapporto();
  for (const n in r.variabili) console.error(`  ${n.padEnd(12)} errore=${r.variabili[n].errore.toFixed(4)} setPoint=${r.variabili[n].setPoint.toPrecision(8)} peso=${r.variabili[n].peso.toFixed(3)}`);
  console.error(`[${((Date.now() - t0) / 1000).toFixed(1)} s di processore per ${ORE} ore di fisiologia]`);
})();
