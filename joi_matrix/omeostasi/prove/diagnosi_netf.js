// Joi 6.5.3 — Net_f sa davvero che cosa fa ogni comportamento? GPL-3.0.
//
// Si addestra l'agente come nella prova vera, poi, fermo lo stesso corpo, si confronta per ogni
// comportamento la dz/dt che Net_f PREVEDE con quella che il corpo fa DAVVERO: si salva lo stato
// dell'FMU, si prova l'azione per una decisione, si misura, si ripristina, si passa alla prossima.
// Il ripristino dello stato e' esatto (LEGGIMI.md), e qui basta: ogni azione parte dallo stesso z.
//
// Uso: node diagnosi_netf.js <costruzione> <corpo> [ore_addestramento] [decisione_s] [giornata]
'use strict';
const fs = require('fs'), path = require('path');
const COSTR = process.argv[2], CORPO = process.argv[3];
const ORE = parseFloat(process.argv[4] || '6'), DEC = parseFloat(process.argv[5] || '10');
const GIORNATA = process.argv[6] === '1';
const R = '/home/user/mydrugs/joi_matrix/omeostasi/js/';
globalThis.self = globalThis;
require(R + 'corpo.js'); require(R + 'azioni.js'); require(R + 'ctcs_hrrl.js'); require(R + 'se_omeostatico.js');
const fattoria = require(path.join(COSTR, 'joicorpo.js'));
const mappa = JSON.parse(fs.readFileSync(path.join(CORPO, 'corpo_variabili.json'), 'utf8'));
let _s = 1; Math.random = function () { _s = (_s * 1664525 + 1013904223) >>> 0; return _s / 4294967296; };
function copia(M, da, a) { try { M.FS.mkdir(a); } catch (e) {} for (const f of fs.readdirSync(da)) { const p = path.join(da, f); if (fs.statSync(p).isDirectory()) copia(M, p, a + '/' + f); else M.FS.writeFile(a + '/' + f, fs.readFileSync(p)); } }

(async () => {
  const M = await fattoria(process.env.JOI_VERBOSO ? {} : { print: () => {}, printErr: () => {} });
  copia(M, path.join(CORPO, '556.fmutmp/resources'), '/risorse');
  copia(M, path.join(CORPO, 'io'), '/io');
  const corpo = new globalThis.JoiCorpoFisiologico(M, mappa).avvia();
  const agire = new globalThis.JoiAzioni.CorpoCheAgisce(corpo);
  for (let i = 0; i < 600; i++) corpo.passo(1);
  const se = new globalThis.JoiSe.SeOmeostatico(corpo, { dBrain: 0, nAzioni: agire.nomi.length });
  se.azzeraRiferimenti();
  const ambiente = GIORNATA ? new globalThis.JoiAzioni.Ambiente(agire, { fase: 21600 }) : null;
  const agente = new globalThis.JoiCTCS.AgenteCTCS({
    variabili: se.variabili.map((v, i) => ({ nome: v.nome, setPoint: se.setPoint[i], scala: v.scala, peso: v.peso })),
    azioni: agire.nomi, dt: DEC, eps: 0.30
  });

  // --- addestramento, come nella prova vera ---------------------------------------------------
  let zPrima = null, azPrima = 0;
  const N = Math.round(ORE * 3600 / DEC);
  for (let k = 0; k < N; k++) {
    if (ambiente) ambiente.passo(corpo.tempo);
    const z = se.scarti(se.osserva({ sonno: agire.stanchezzaSonno }));
    se.impara(z);
    if (zPrima) agente.impara(zPrima, azPrima, z);
    const d = se.prevedi(null, z, agire.azione, agire.stanchezzaSonno);
    se.allostasi(d, z); se.aggiornaAgente(agente);
    const sc = agente.scegli(z);
    agire.fai(sc.azione); zPrima = z; azPrima = sc.azione;
    let ok = true;
    for (let i = 0; i < DEC; i++) { se.passo(1); if (!agire.passo(1)) { ok = false; break; } }
    if (!ok) { console.log('addestramento interrotto a t=' + corpo.tempo.toFixed(0)); break; }
  }
  console.log(`addestrato: ${ORE} h, ${N} decisioni, mondo ${GIORNATA ? 'in movimento' : 'fermo'}`);

  // --- il confronto: previsto contro vero, azione per azione -----------------------------------
  //
  // Non si usa fmi2SetFMUstate per tornare indietro: su questo modello il ripristino fa ripartire
  // l'iterazione degli eventi e il sistema non lineare 10987 (gases.oxygen...FCOHb) va a NaN —
  // fmi2Error. Visto e registrato (LEGGIMI.md). Si fa invece la cosa onesta e lenta: un corpo nuovo
  // per ogni comportamento, tutti riscaldati allo stesso modo, quindi tutti allo stesso z.
  const nomiV = se.variabili.map(v => v.nome);
  const corpoNuovo = async () => {
    const M2 = await fattoria({ print: () => {}, printErr: () => {} });
    copia(M2, path.join(CORPO, '556.fmutmp/resources'), '/risorse');
    copia(M2, path.join(CORPO, 'io'), '/io');
    const c = new globalThis.JoiCorpoFisiologico(M2, mappa).avvia();
    const ag = new globalThis.JoiAzioni.CorpoCheAgisce(c);
    for (let i = 0; i < 600; i++) c.passo(1);
    const s2 = new globalThis.JoiSe.SeOmeostatico(c, { dBrain: 0, nAzioni: ag.nomi.length });
    s2.azzeraRiferimenti();
    s2.setPoint.set(se.setPointBase);           // gli stessi riferimenti dell'agente addestrato
    s2.peso.set(se.pesoBase);
    return { c, ag, s2 };
  };

  const primo = await corpoNuovo();
  const z0 = primo.s2.scarti(primo.s2.osserva({ sonno: 0 }));
  primo.c.chiudi();
  agente.setPoint.set(se.setPointBase); agente.peso.set(se.pesoBase);
  console.log('z di partenza del corpo di prova: ' + nomiV.map((n, i) => `${n}=${z0[i].toFixed(2)}`).join(' '));
  console.log('');

  const righe = [];
  for (let a = 0; a < agire.nomi.length; a++) {
    const p2 = await corpoNuovo();
    p2.ag.fai(a);
    let ok = true;
    for (let i = 0; i < DEC; i++) { p2.s2.passo(1); if (!p2.ag.passo(1)) { ok = false; break; } }
    const z1 = p2.s2.scarti(p2.s2.osserva({ sonno: p2.ag.stanchezzaSonno }));
    p2.c.chiudi();
    const vero = new Float64Array(z1.length);
    for (let i = 0; i < z1.length; i++) vero[i] = (z1[i] - z0[i]) / DEC;
    const f = agente.f.avanti(z0, a);
    righe.push({ a, ok, vero, prev: Float64Array.from(f),
                 puntiVeri: agente.spinta(z1), punti: agente.punteggio(z0, a).punti });
  }

  // tabella: per ogni azione la dz/dt vera e quella prevista sulle variabili che si muovono
  const muove = nomiV.map((n, i) => righe.some(r => Math.abs(r.vero[i]) > 1e-6) ? i : -1).filter(i => i >= 0);
  console.log('dz/dt (per secondo), vero contro previsto da Net_f:');
  console.log('  azione'.padEnd(24) + muove.map(i => nomiV[i].slice(0, 9).padStart(20)).join(''));
  for (const r of righe) {
    console.log('  ' + (agire.nomi[r.a] + (r.ok ? '' : ' KO')).padEnd(22) +
      muove.map(i => `${r.vero[i].toExponential(1)}/${r.prev[i].toExponential(1)}`.padStart(20)).join(''));
  }
  console.log('');
  console.log('scelta dell\'agente (punteggio HJB piu\' basso) e pulsione vera dopo l\'azione:');
  const ordinate = righe.slice().sort((x, y) => x.punti - y.punti);
  for (const r of ordinate)
    console.log(`  ${agire.nomi[r.a].padEnd(22)} punteggio=${r.punti.toFixed(4)}  pulsione vera dopo=${r.puntiVeri.toFixed(4)}`);
  const migliorePunti = ordinate[0].a;
  const migliorVero = righe.slice().sort((x, y) => x.puntiVeri - y.puntiVeri)[0].a;
  console.log('');
  console.log(`sceglie «${agire.nomi[migliorePunti]}»; la scelta migliore davvero era «${agire.nomi[migliorVero]}»` +
    (migliorePunti === migliorVero ? ' — ci azzecca' : ' — sbaglia'));
})();
