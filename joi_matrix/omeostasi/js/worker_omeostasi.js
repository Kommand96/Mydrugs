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
const MOTO697 = { peso: 0.8, scala: 0.5 };      // 6.9.7: quanto conta il bisogno di muoversi nella spinta (tarato sulla partenza delle 6:00)
let mossoFinoA = -1, disturbato = false;   // 6.9.5: movimento del corpo fisico
const canale = new MessageChannel();
canale.port1.onmessage = () => ciclo();
const prossimo = () => canale.port2.postMessage(0);

// 6.9.5: i segni vitali che il corpo fisico fa vedere e che regolano la fatica dei muscoli
const VITALI = {
  battito: ['busConnector.HeartVentricleRate', 60], gittata: ['busConnector.CardiacOutput', 6e4], pressione: ['busConnector.SystemicArtys_Pressure', 1 / 133.322],
  ventilazione: ['busConnector.BreathingTotalVentilation', 6e4], respiri: ['busConnector.RespiratoryCenter_RespRate', 60],
  temperatura: ['busConnector.rightHeart_T', 1, -273.15], tMuscolo: ['busConnector.skeletalMuscle_T', 1, -273.15], tPelle: ['busConnector.skin_T', 1, -273.15],
  lattato: ['busConnector.skeletalMuscle_cLactate', 1], sO2: ['busConnector.O2Artys_sO2', 1], sO2muscolo: ['busConnector.skeletalMuscle_sO2', 1],
  pCO2: ['busConnector.CO2Artys_pCO2', 1 / 133.322], glicemia: ['busConnector.Glucose', 1], pelle: ['busConnector.skin_BloodFlow', 6e4], sudore: ['busConnector.SweatGland_H2ORate', 1]
};
let vrVitali = null, vitaliRiposo = null;
function vitali() {
  if (!corpo) return null;
  const n = Object.keys(VITALI).filter(k => corpo.mappa[VITALI[k][0]]);
  if (!vrVitali) vrVitali = n.map(k => corpo.vr(VITALI[k][0]));
  const x = corpo.leggiBlocco(vrVitali), o = {};
  n.forEach((k, i) => { o[k] = x[i] * VITALI[k][1] + (VITALI[k][2] || 0); });
  return o;
}

function rapporto(tipo, extra) {
  const grezzi = se ? se.osserva({ sonno: agire.stanchezzaSonno }) : null;
  const z = grezzi ? se.scarti(grezzi) : null;
  postMessage(Object.assign({
    tipo,
    t: corpo ? corpo.tempo : 0,
    reale: (performance.now() - tReale0) / 1000,
    azione: agire ? agire.nomi[agire.azione] : null,
    indiceAzione: agire ? agire.azione : -1,
    sonno: agire ? agire.stanchezzaSonno : 0, movimento: agire ? agire.movimento : 0,
    grezzi: grezzi ? Array.from(grezzi) : null,
    z: z ? Array.from(z) : null,
    spinta: z && agente ? agente.spinta(z) : null,
    J: z && agente ? agente.J.avanti(z) : null,
    passiFalliti: corpo ? corpo.passiFalliti : 0,
    vitali: vitali(), vitaliRiposo,
    sforzo: agire ? { watt: agire.comandi.ora.wattMoto, riserva: agire.sforzo.riserva, mosso: agire.mosso } : null
  }, extra || {}));
}

function unPasso() {
  const ok = agire.passo(PASSO);
  se.passo(PASSO);
  if (!ok) { corre = false; rapporto('errore', { messaggio: corpo.ultimoErrore }); return false; }
  if (corpo.tempo >= prossimaDecisione) { decidi(); prossimaDecisione = corpo.tempo + DECISIONE; ultimoBattito = corpo.tempo; }
  // Fra una decisione e l'altra passano dieci minuti: un battito ogni BATTITO secondi tiene viva
  // la pagina senza costare niente (e' solo una lettura di dieci variabili).
  // Sotto sforzo, e nei cinque minuti dopo, il battito e' ogni 2 s: il cuore e il respiro si vedono.
  if (agire.mosso) mossoFinoA = corpo.tempo + 300;
  const ogni = corpo.tempo < mossoFinoA ? Math.min(2, BATTITO) : BATTITO;
  if (BATTITO && corpo.tempo - ultimoBattito >= ogni) { ultimoBattito = corpo.tempo; rapporto('battito'); }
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
  // 6.9.5: se nel frattempo il corpo fisico si e' mosso su richiesta, la transizione non e' merito dell'azione
  if (zPrima && !disturbato) appreso = agente.impara(zPrima, azionePrima, z);
  disturbato = false;
  // 3. allostasi: il se' prevede il prossimo z e sposta set point e pesi
  const deriva = se.prevedi(statoBrain, z, agire.azione, agire.stanchezzaSonno);
  se.allostasi(deriva, z);
  se.aggiornaAgente(agente);
  // 4. l'agente sceglie il comportamento successivo
  if ('moto' in agente) agente.moto = { valore: agire.movimento, peso: MOTO697.peso, scala: MOTO697.scala, dopo: agire.dopoMoto(DECISIONE) };   // 6.9.7: il bisogno di muoversi
  const scelta = agente.scegli(z);
  agire.esegue = false;            // lo ridira' la pagina, se il corpo fisico fa anche questo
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
      for (let i = 0; i < riscaldamento; i++) { agire.respiro.passo(1); if (!corpo.passo(1)) break; }   // 6.9.5: con l'anello del respiro
      vitaliRiposo = vitali();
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
    } else if (m.tipo === 'sforzo') {              // 6.9.5: joule misurati sul corpo fisico
      if (agire) { if (!agire.esegue && !m.vita) disturbato = true; agire.muovi(m); }      // m.vita: si e' mossa di sua iniziativa, fa parte della sua vita di sempre
    } else if (m.tipo === 'esegue') {              // 6.9.5: il comportamento scelto lo fa il corpo fisico
      if (agire) { agire.esegue = !!m.si; if (m.si) agire.mosso = true; }
    } else if (m.tipo === 'stato') {
      rapporto('stato', { agente: m.pesi ? agente.stato() : null, se: se.rapporto() });
    }
  } catch (err) {
    postMessage({ tipo: 'errore', messaggio: String(err && err.stack || err) });
  }
};
