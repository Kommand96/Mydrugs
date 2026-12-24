// Joi 6.5.3 — confronto onesto fra CTCS-HRRL addestrato, il caso e il riposo. GPL-3.0.
//
// Protocollo: 1) si addestra l'agente su un corpo (eps alto, apprendimento acceso);
//             2) si congelano le reti, l'allostasi e i pesi, e si provano le politiche
//                su corpi NUOVI, identici fra loro, misurando la stessa spinta media.
// Il corpo e' deterministico: fra i bracci cambia solo la politica.
//
// Uso: node prova_confronto.js <costruzione> <corpo> [ore_addestramento] [ore_prova] [decisione_s] [giornata]
// giornata = 1: il mondo si muove (giro del giorno sulla temperatura dell'aria, dieta di fondo al
// 20 per cento). Senza, il corpo e' gia' al suo equilibrio e la politica migliore e' non fare nulla.
'use strict';
const fs = require('fs'), path = require('path');
const COSTR = process.argv[2], CORPO = process.argv[3];
const ORE_ADD = parseFloat(process.argv[4] || '6');
const ORE_PROVA = parseFloat(process.argv[5] || '1');
const DEC = parseFloat(process.argv[6] || '10');
const GIORNATA = process.argv[7] === '1';
const R = '/home/user/mydrugs/joi_matrix/omeostasi/js/';
globalThis.self = globalThis;
require(R + 'corpo.js'); require(R + 'azioni.js'); require(R + 'ctcs_hrrl.js'); require(R + 'se_omeostatico.js');
const fattoria = require(path.join(COSTR, 'joicorpo.js'));
const mappa = JSON.parse(fs.readFileSync(path.join(CORPO, 'corpo_variabili.json'), 'utf8'));

// Caso riproducibile: lo stesso seme per tutti i bracci.
let _s = 12345;
function semina(s) { _s = s >>> 0; }
Math.random = function () { _s = (_s * 1664525 + 1013904223) >>> 0; return _s / 4294967296; };

function copia(M, da, a) { try { M.FS.mkdir(a); } catch (e) {} for (const f of fs.readdirSync(da)) { const p = path.join(da, f); if (fs.statSync(p).isDirectory()) copia(M, p, a + '/' + f); else M.FS.writeFile(a + '/' + f, fs.readFileSync(p)); } }

async function nuovoCorpo() {
  const M = await fattoria({ print: () => {}, printErr: () => {} });
  copia(M, path.join(CORPO, '556.fmutmp/resources'), '/risorse');
  copia(M, path.join(CORPO, 'io'), '/io');
  const corpo = new globalThis.JoiCorpoFisiologico(M, mappa).avvia();
  const agire = new globalThis.JoiAzioni.CorpoCheAgisce(corpo);
  const se = new globalThis.JoiSe.SeOmeostatico(corpo, { dBrain: 0, nAzioni: agire.nomi.length });
  for (let i = 0; i < 600; i++) corpo.passo(1);   // riscaldamento: dieci minuti a riposo
  se.azzeraRiferimenti();
  const ambiente = GIORNATA ? new globalThis.JoiAzioni.Ambiente(agire, { fase: 21600 }) : null;
  return { M, corpo, agire, se, ambiente };
}

function nuovoAgente(se, agire, eps) {
  return new globalThis.JoiCTCS.AgenteCTCS({
    variabili: se.variabili.map((v, i) => ({ nome: v.nome, setPoint: se.setPoint[i], scala: v.scala, peso: v.peso })),
    azioni: agire.nomi, dt: DEC, eps
  });
}

(async () => {
  // ---- 1. addestramento -------------------------------------------------
  semina(1);
  const A = await nuovoCorpo();
  const agente = nuovoAgente(A.se, A.agire, 0.30);
  const N = Math.round(ORE_ADD * 3600 / DEC);
  let zPrima = null, azPrima = 0, t0 = Date.now(), spinte = [];
  for (let k = 0; k < N; k++) {
    if (A.ambiente) A.ambiente.passo(A.corpo.tempo);
    const z = A.se.scarti(A.se.osserva({ sonno: A.agire.stanchezzaSonno }));
    A.se.impara(z);
    if (zPrima) agente.impara(zPrima, azPrima, z);
    const deriva = A.se.prevedi(null, z, A.agire.azione, A.agire.stanchezzaSonno);
    A.se.allostasi(deriva, z); A.se.aggiornaAgente(agente);
    const sc = agente.scegli(z);
    A.agire.fai(sc.azione);
    zPrima = z; azPrima = sc.azione; spinte.push(agente.spinta(z));
    let ok = true;
    for (let i = 0; i < DEC; i++) { A.se.passo(1); if (!A.agire.passo(1)) { ok = false; break; } }
    if (!ok) { console.log('ADDESTRAMENTO interrotto a t=' + A.corpo.tempo.toFixed(0) + ': ' + A.corpo.ultimoErrore); break; }
  }
  const met = (v) => v.reduce((a, b) => a + b, 0) / Math.max(1, v.length);
  console.log(`addestramento: ${spinte.length} decisioni su ${ORE_ADD} h  ` +
    `spinta primo quarto=${met(spinte.slice(0, spinte.length >> 2)).toFixed(4)}  ` +
    `ultimo quarto=${met(spinte.slice(-(spinte.length >> 2))).toFixed(4)}  ` +
    `[${((Date.now() - t0) / 1000).toFixed(0)} s]`);
  const pesiAddestrati = agente.stato();
  A.corpo.chiudi();

  // ---- 2. prova a reti congelate ----------------------------------------
  const bracci = [
    { nome: 'CTCS-HRRL addestrato', eps: 0, addestrato: true },
    { nome: 'CTCS-HRRL non addestrato', eps: 0, addestrato: false },
    { nome: 'caso', eps: 1, addestrato: false },
    { nome: 'sempre riposo', eps: 0, addestrato: false, fisso: 'riposare' }
  ];
  const M2 = Math.round(ORE_PROVA * 3600 / DEC);
  console.log('');
  console.log(`prova su corpi nuovi, ${ORE_PROVA} h, reti e set point congelati, ${M2} decisioni per braccio` +
    (GIORNATA ? '  [mondo in movimento]' : '  [mondo fermo]'));
  for (const b of bracci) {
    semina(777);                                  // stesso caso per tutti
    const B = await nuovoCorpo();
    const ag = nuovoAgente(B.se, B.agire, b.eps);
    if (b.addestrato) ag.carica(pesiAddestrati);
    const iFisso = b.fisso ? B.agire.nomi.indexOf(b.fisso) : -1;
    const conti = new Array(B.agire.nomi.length).fill(0);
    let somma = 0, n = 0, picco = 0, ok = true;
    for (let k = 0; k < M2; k++) {
      if (B.ambiente) B.ambiente.passo(B.corpo.tempo);
      const z = B.se.scarti(B.se.osserva({ sonno: B.agire.stanchezzaSonno }));
      const s = ag.spinta(z); somma += s; n++; if (s > picco) picco = s;
      const a = iFisso >= 0 ? iFisso : ag.scegli(z).azione;
      B.agire.fai(a); conti[a]++;
      for (let i = 0; i < DEC; i++) { B.se.passo(1); if (!B.agire.passo(1)) { ok = false; break; } }
      if (!ok) { console.log('  corpo fermo a t=' + B.corpo.tempo.toFixed(0) + ': ' + B.corpo.ultimoErrore); break; }
    }
    const zFin = B.se.scarti(B.se.osserva({ sonno: B.agire.stanchezzaSonno }));
    console.log(`  ${b.nome.padEnd(26)} spinta media=${(somma / n).toFixed(4)}  picco=${picco.toFixed(4)}  ` +
      `z finale=[${Array.from(zFin).map(x => x.toFixed(2)).join(' ')}]`);
    console.log(`  ${''.padEnd(26)} scelte: ` + B.agire.nomi.map((x, i) => conti[i] ? `${x}=${conti[i]}` : '').filter(Boolean).join(' '));
    B.corpo.chiudi();
  }
})();
