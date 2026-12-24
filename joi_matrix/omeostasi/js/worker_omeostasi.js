// ---- Joi 6.5.3: l'omeostasi di Joi in un Web Worker — GPL-3.0 ----
//
// Nello stesso Blob, prima di questo testo, stanno: joicorpo_pagina.js (il modulo WebAssembly
// con Physiomodel e il .wasm dentro), risorse_corpo.js (le risorse dell'FMU in gzip+base64),
// corpo.js, azioni.js, ctcs_hrrl.js, se_omeostatico.js.
//
// Il ciclo, a tempo reale (un secondo di pagina = un secondo di tempo fisiologico, come chiesto):
//   * ogni passo di PASSO secondi il corpo avanza e le rampe dei comandi si muovono;
//   * ogni DECISIONE secondi il se' guarda dentro, prevede, sposta set point e pesi (allostasi) e
//     CTCS-HRRL sceglie il comportamento successivo e impara dalla transizione appena vissuta.
// Il corpo costa 2,2 ms di processore per secondo fisiologico: a tempo reale il worker dorme per
// il 99,8 per cento del tempo, e quando la pagina resta indietro (scheda in secondo piano) recupera
// al massimo RECUPERO secondi per volta, senza mai correre piu' veloce del dovuto.
'use strict';

let corpo = null, agire = null, agente = null, se = null;
// DECISIONE = 600 s: misurato. A 10 s i comportamenti non si distinguono (la pulsione vera dopo
// l'azione sta nel 7 per mille su otto comportamenti su dieci) e CTCS-HRRL sceglie nel rumore; a
// 600 s il ventaglio e' dieci a uno e l'agente batte il caso di due volte. Vedi LEGGIMI.md.
let PASSO = 1, DECISIONE = 600, RECUPERO = 60, BATTITO = 10;
let corre = false, tReale0 = 0, tSim0 = 0, prossimaDecisione = 0, ultimoBattito = 0;
let zPrima = null, azionePrima = 0, statoBrain = null;
const canale = new MessageChannel();
canale.port1.onmessage = () => ciclo();
const prossimo = () => canale.port2.postMessage(0);

function rapporto(tipo, extra) {
  const grezzi = se ? se.osserva({ sonno: agire.stanchezzaSonno }) : null;
  const z = grezzi ? se.scarti(grezzi) : null;
  postMessage(Object.assign({
    tipo,
    t: corpo ? corpo.tempo : 0,
    reale: (performance.now() - tReale0) / 1000,
    azione: agire ? agire.nomi[agire.azione] : null,
    indiceAzione: agire ? agire.azione : -1,
    sonno: agire ? agire.stanchezzaSonno : 0,
    grezzi: grezzi ? Array.from(grezzi) : null,
    z: z ? Array.from(z) : null,
    spinta: z && agente ? agente.spinta(z) : null,
    J: z && agente ? agente.J.avanti(z) : null,
    passiFalliti: corpo ? corpo.passiFalliti : 0
  }, extra || {}));
}

function unPasso() {
  const ok = agire.passo(PASSO);
  se.passo(PASSO);
  if (!ok) { corre = false; rapporto('errore', { messaggio: corpo.ultimoErrore }); return false; }
  if (corpo.tempo >= prossimaDecisione) { decidi(); prossimaDecisione = corpo.tempo + DECISIONE; }
  // Fra una decisione e l'altra passano dieci minuti: un battito ogni BATTITO secondi tiene viva
  // la pagina senza costare niente (e' solo una lettura di dieci variabili).
  else if (BATTITO && corpo.tempo - ultimoBattito >= BATTITO) { ultimoBattito = corpo.tempo; rapporto('battito'); }
  return true;
}

// Una decisione: il se' guarda, prevede e regola; l'agente impara e sceglie.
function decidi() {
  const grezzi = se.osserva({ sonno: agire.stanchezzaSonno });
  const z = se.scarti(grezzi);

  // 1. il se' impara quanto bene aveva previsto il proprio corpo
  const erroriSe = se.impara(z);
  // 2. l'agente impara la transizione vera (il corpo e' Physiomodel, non Net_f)
  let appreso = null;
  if (zPrima) appreso = agente.impara(zPrima, azionePrima, z);
  // 3. allostasi: il se' prevede il prossimo z e sposta set point e pesi
  const deriva = se.prevedi(statoBrain, z, agire.azione, agire.stanchezzaSonno);
  se.allostasi(deriva, z);
  se.aggiornaAgente(agente);
  // 4. l'agente sceglie il comportamento successivo
  const scelta = agente.scegli(z);
  agire.fai(scelta.azione);

  zPrima = z; azionePrima = scelta.azione;
  rapporto('decisione', {
    scelta: agire.nomi[scelta.azione], esplora: !!scelta.esplora,
    erroreSe: erroriSe ? Array.from(erroriSe) : null,
    erroreSeMedio: Array.from(se.erroreMedio),
    appreso: appreso ? { perditaF: appreso.perditaF, perditaSegno: appreso.perditaSegno,
                         residuoJ: appreso.residuoJ, J: appreso.J } : null,
    setPoint: Array.from(se.setPoint), peso: Array.from(se.peso),
    deriva: Array.from(deriva)
  });
}

function ciclo() {
  if (!corre) return;
  const dovuto = tSim0 + (performance.now() - tReale0) / 1000;
  let fatti = 0;
  while (corpo.tempo + PASSO <= dovuto && fatti < RECUPERO / PASSO) {
    if (!unPasso()) return;
    fatti++;
  }
  if (fatti === 0) setTimeout(prossimo, Math.max(1, (corpo.tempo + PASSO - dovuto) * 1000));
  else prossimo();
}

onmessage = async (e) => {
  const m = e.data;
  try {
    if (m.tipo === 'avvia') {
      PASSO = m.passo || 1; DECISIONE = m.decisione || 600; RECUPERO = m.recupero || 60;
      BATTITO = m.battito === undefined ? 10 : m.battito;
      const M = await JoiCorpoModulo(m.silenzioso === false ? {} : { print: () => {}, printErr: () => {} });
      // Le risorse dell'FMU (JoiCorpo_init.bin, i jacobiani, JoiCorpo_info.json) e io/input.txt:
      // o come archivio gzip+base64 fatto da strumenti/impacchetta_risorse.py (la pagina di Joi
      // lo tiene in un blocco <script>), o come {percorso: Uint8Array} per le prove.
      if (m.risorseB64 || self.JoiRisorseCorpo) await JoiInstallaRisorse(M, m.risorseB64);
      for (const p in m.file) {
        const parti = p.split('/'); let d = '';
        for (let i = 1; i < parti.length - 1; i++) { d += '/' + parti[i]; try { M.FS.mkdir(d); } catch (x) {} }
        M.FS.writeFile(p, m.file[p]);
      }
      corpo = new JoiCorpoFisiologico(M, m.mappa).avvia({ risorse: m.risorse || '/risorse',
                                                          tolleranza: m.tolleranza || 1e-5 });
      agire = new JoiAzioni.CorpoCheAgisce(corpo);
      // Riscaldamento: Physiomodel a t = 0 non e' a regime (la saturazione arteriosa parte da
      // 0,872 e in dieci minuti arriva a 0,970). I riferimenti del se' si prendono dopo.
      const riscaldamento = m.riscaldamento === undefined ? 600 : m.riscaldamento;
      for (let i = 0; i < riscaldamento; i++) if (!corpo.passo(1)) break;
      se = new JoiSe.SeOmeostatico(corpo, { dBrain: m.dBrain || 0, nAzioni: agire.nomi.length });
      se.azzeraRiferimenti();
      agente = new JoiCTCS.AgenteCTCS({
        variabili: se.variabili.map((v, i) => ({ nome: v.nome, setPoint: se.setPoint[i],
                                                 scala: v.scala, peso: v.peso })),
        azioni: agire.nomi, dt: DECISIONE, gamma: m.gamma || 0.99,
        eps: m.eps === undefined ? 0.30 : m.eps, esponente: m.esponente || 1
      });
      if (m.pesiAgente) agente.carica(m.pesiAgente);
      rapporto('pronto', { comportamenti: agire.nomi,
                           variabili: se.variabili.map(v => v.nome),
                           mancanti: se.mancanti, regolazioni: se.regolazioni });
    } else if (m.tipo === 'parti') {
      corre = true; tReale0 = performance.now(); tSim0 = corpo.tempo; ultimoBattito = corpo.tempo;
      prossimaDecisione = corpo.tempo; prossimo();
    } else if (m.tipo === 'ferma') {
      corre = false; rapporto('fermo');
    } else if (m.tipo === 'avanza') {              // senza tempo reale: per le prove
      const n = Math.round((m.secondi || 60) / PASSO);
      for (let i = 0; i < n; i++) if (!unPasso()) break;
      rapporto('avanzato');
    } else if (m.tipo === 'brain') {               // lo stato del Brain per il se'
      statoBrain = m.stato;
    } else if (m.tipo === 'predisponi') {          // il se' muove i guadagni di Physiomodel
      se.predisponi(m.valori || {});
    } else if (m.tipo === 'stato') {
      rapporto('stato', { agente: m.pesi ? agente.stato() : null, se: se.rapporto() });
    }
  } catch (err) {
    postMessage({ tipo: 'errore', messaggio: String(err && err.stack || err) });
  }
};
