// Joi 6.5 — il sistema motorio di Joi in un Web Worker (GPL-3.0).
// Questo testo viene dopo joi_motore_pagina.js (MuJoCo 3.17 + maestro CMC + riflessi, WebAssembly) nello
// stesso Blob. Il ciclo è quello del test cieco: joi_passo = 10 ms di comando, cinque passi di fisica da 2 ms.
'use strict';
let W = null, nb = 0, corre = false, mus = null, actadr = null, episodio = -1, tReale0 = 0, tSim0 = 0;
// Joi 6.9.5: energia, fatica e ripetizioni. Il motore misura quanto spende ogni muscolo (Bhargava 2004) e quanto è stanco (3CC-r);
// qui si contano le ripetizioni, si manda l'energia a chi la deve pagare (il corpo fisiologico) e ci si ferma prima di cadere.
const PIEDI_CALCOLATI = 32.1, PIEDI_MISURATI = 10;   // stare in piedi: watt sopra il riposo nel modello e nelle persone (Saeidifard 2018); si toglie solo la differenza, i movimenti restano come sono
const TROPPO = 1.3, TROPPO_STANCO = 0.55;            // ripetizione che costa il 30% più della prima, o un muscolo stanco oltre il 55%: tarati sulle cadute con la fatica accelerata (prove/fatica695)
let serie = null, tEnergia = 0, tFermo = 0, recupera = 1, J = 0;
const REG = 7, num = (p, n) => Array.from(W.HEAPF64.subarray(p >> 3, (p >> 3) + n));
function energia(extra) {
  const e = num(W._jp_energia(), 32); if (!(e[0] > 0)) return null;
  const netto = Math.max(0, e[1] - (PIEDI_CALCOLATI - PIEDI_MISURATI)), m = { tipo: 'energia', dt: e[0], W: netto, J: netto * e[0], umberger: e[2], positivo: e[3], negativo: e[4], attivazione: e[6], hz: e[7],
    fatica: e.slice(8, 8 + REG), punta: e.slice(24, 24 + REG), regioni: e.slice(15, 15 + REG), massima: e[22], bacino: e[23] };
  J += m.J; if (serie) serie.J += m.J; postMessage(Object.assign(m, extra || {})); return m;
}
function giro(t) {        // una ripetizione è finita
  const s = serie, m = energia({ giro: s.fatte + 1 }); s.fatte++; s.prossimo += s.periodo;
  const w = (s.J - s.Jprima) / s.periodo; s.Jprima = s.J; if (s.fatte === 2 || s.fatte === 1) s.primo = s.primo ? Math.min(s.primo, w) : w; s.ultimo = w;
  const stanca = s.fatte >= 2 && (w > TROPPO * s.primo + 5 || (m && m.massima > TROPPO_STANCO));
  if (s.fatte < s.n && (stanca || s.smetti)) { s.motivo = stanca ? 'stanca' : s.smetti; s.finita = true; W._jp_smetti(t); }
}
setInterval(() => {      // da ferma i muscoli recuperano; lo si dice ogni due secondi finché serve
  if (!W || corre || episodio < 0 || !tFermo) return; const ora = performance.now(), s = (ora - tFermo) / 1000; tFermo = ora; W._jp_recupera(s, recupera);
  const p = W._jp_energia(); if (!p) return; const e = num(p, 32); if (e[22] > 0.01) postMessage({ tipo: 'riposo', fatica: e.slice(8, 8 + REG), punta: e.slice(24, 24 + REG), massima: e[22] });
}, 2000);
const canale = new MessageChannel();
canale.port1.onmessage = () => ciclo();
const prossimo = () => canale.port2.postMessage(0);

function posa(tipo) {
  const px = W._jp_xpos() >> 3, pq = W._jp_xquat() >> 3, pa = W._jp_act() >> 3;
  const xpos = Float32Array.from(W.HEAPF64.subarray(px, px + 3 * nb));
  const xquat = Float32Array.from(W.HEAPF64.subarray(pq, pq + 4 * nb));
  const act = new Float32Array(mus.length);
  for (let j = 0; j < mus.length; j++) act[j] = W.HEAPF64[pa + actadr[j]];
  const t = W._jp_tempo();
  postMessage({ tipo, t, episodio, xpos, xquat, act, reale: (performance.now() - tReale0) / 1000, sim: t - tSim0 },
              [xpos.buffer, xquat.buffer, act.buffer]);
}
function esito() {
  const p = W._jp_esito() >> 3, r = W.HEAPF64.subarray(p, p + 11);
  return { caduta: !!r[0], durata: r[1], errore_rms_gradi: r[2], ms_maestro: r[3], ms_riflessi: r[4], ms_fisica: r[5],
           ms_totale: r[6], tempo_reale: r[7], iterazioni_medie: r[8], scarto_max: r[9], passi: r[10] };
}
function ciclo() {
  if (!corre) return;
  const t0 = performance.now();
  let continua = 1;
  do {
    continua = W._jp_passo(); const t = W._jp_tempo();
    if (serie && !serie.finita && t >= serie.prossimo - 1e-6) giro(t); else if (t - tEnergia >= 0.5) energia(); else continue; tEnergia = t;
  } while (continua && performance.now() - t0 < 14);
  posa('posa');
  if (!continua) {
    corre = false; energia(); tFermo = performance.now(); const s = serie; serie = null;
    postMessage({ tipo: 'fine', episodio, esito: esito(), J, serie: s && { fatte: s.fatte, volute: s.n, motivo: s.motivo || null, primo: s.primo, ultimo: s.ultimo } }); return;
  }
  prossimo();
}
onmessage = async ev => {
  const m = ev.data;
  try {
    if (m.cmd === 'carica') {
      const t0 = performance.now();
      W = await JoiMotoreWasm();
      W.FS.mkdir('/dati');
      W.FS.writeFile('/dati/joi_cmc.mjb', new Uint8Array(m.mjb));
      W.FS.writeFile('/dati/parametri.bin', new Uint8Array(m.parametri));
      m.episodi.forEach((b, i) => W.FS.writeFile('/dati/episodio_' + String(i).padStart(2, '0') + '.bin', new Uint8Array(b)));
      nb = W._jp_carica();
      if (nb <= 0) throw new Error('corpo non caricato (' + nb + ')');
      W.FS.unlink('/dati/joi_cmc.mjb');
      const nm = W._jp_nmus(), pm = W._jp_muscoli() >> 2;
      mus = Array.from(W.HEAP32.subarray(pm, pm + nm));
      actadr = mus.map(a => W._jp_actadr(a));
      episodio = m.iniziale; W._jp_avvia(episodio); tSim0 = W._jp_tempo();
      const pi = W._jp_info() >> 3, inf = Array.from(W.HEAPF64.subarray(pi, pi + 12));
      const info = { corpi: inf[0], articolazioni: inf[1], attuatori: inf[2], muscoli: inf[3], mesh: inf[4], vertici_mesh: inf[5],
                     skin: inf[6], vertici_skin: inf[7], texture: inf[8], byte_texture: inf[9], tendini: inf[10], passo_s: inf[11],
                     byte_modello: m.mjb.byteLength };
      postMessage({ tipo: 'pronto', nb, muscoli: mus, ms: performance.now() - t0, durata: W._jp_durata(), info });
      posa('posa');
    } else if (m.cmd === 'avvia') {
      if (tFermo) W._jp_recupera((performance.now() - tFermo) / 1000, recupera); episodio = m.i;
      const g = m.serie; serie = g ? { n: g.n, da: g.da, periodo: g.periodo, prossimo: g.da + g.periodo, fatte: 0, J: 0, Jprima: 0, primo: 0, ultimo: 0 } : null;
      if (g) W._jp_avvia_giri(m.i, g.da, g.periodo, g.da + g.n * g.periodo + (g.coda || 0)); else W._jp_avvia(m.i);
      J = 0; tEnergia = 0;
      tReale0 = performance.now(); tSim0 = W._jp_tempo();
      corre = true; posa('posa'); prossimo();
    } else if (m.cmd === 'spinta') {
      W._jp_spinta(m.fx, m.fy, m.dur);
    } else if (m.cmd === 'smetti') {          // alla fine della ripetizione in corso
      if (serie) serie.smetti = m.motivo || 'fermata';
    } else if (m.cmd === 'fisiologia') {      // dal corpo fisiologico: quanto in fretta ci si stanca e si recupera
      recupera = m.recupera; if (W) W._jp_fisiologia(m.affatica, m.recupera);
    } else if (m.cmd === 'fatica') {          // la fatica rimasta dall'ultima volta, per regione
      const p = W._jp_posto_fatica() >> 3; m.regioni.forEach((x, i) => { W.HEAPF64[p + i] = x; }); W._jp_metti_fatica(); tFermo = performance.now();
    } else if (m.cmd === 'ferma') {
      corre = false;
    }
  } catch (e) { postMessage({ tipo: 'errore', messaggio: String(e && e.message || e) }); }
};
