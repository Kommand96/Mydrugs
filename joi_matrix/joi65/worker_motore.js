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
  if (!W || corre || VITA.attiva || episodio < 0 || !tFermo) return; const ora = performance.now(), s = (ora - tFermo) / 1000; tFermo = ora; W._jp_recupera(s, recupera);
  const p = W._jp_energia(); if (!p) return; const e = num(p, 32); if (e[22] > 0.01) postMessage({ tipo: 'riposo', fatica: e.slice(8, 8 + REG), punta: e.slice(24, 24 + REG), massima: e[22] });
}, 2000);
// ---------------------------------------------------------------- Joi 6.9.7: il corpo che vive da solo
// Fra un movimento chiesto e l'altro il corpo non sta più fermo in una posa registrata: lo guida il PMC (la pianificazione, con la sua rete neurale) e i muscoli li risolve sempre il maestro CMC.
// Il bisogno di muoversi cresce regione per regione stando fermi e cala col lavoro fatto dai muscoli; quanto in fretta cresce lo dice il sé (movimento, sonno, attivazione).
// Il tempo è quello vero: cento passi da 10 ms al secondo. Se il computer non ce la fa il corpo rallenta, non salta.
const VITA = { aiutanti: [], ha: false, attiva: false, pausa: false, b: [0.25, 0.25, 0.25, 0.3, 0.3, 0.2, 0.2], voglia: 0.3, vigore: 0.5, prudenza: 1.6, sveglia: 1, da: 0, debito: 0, passi: 0, dal: 0, hz: 0, ms: 0, posa: 0, luogo: [0, 0, 0], mete: [], strada: null, terra: 0, storia: { fatti: 0, cadute: 0 } };
const FERMA_W = [6, 6, 5, 12, 2, 0.5, 0.2], TAU = 100, SAZIO = 160;      // watt per regione stando in piedi; secondi perché il bisogno salga; joule che lo dimezzano circa (scelti a mano: LEGGIMI di movimento697)
const metti = v => { const p = W._jv_posto() >> 3; for (let i = 0; i < v.length; i++) W.HEAPF64[p + i] = v[i]; };
function vivi(luogo) {      // in piedi, qui; da adesso guida il PMC
  if (!VITA.ha || !W._jv_avvia(luogo[0], luogo[1], luogo[2])) return false; VITA.attiva = true; VITA.luogo = luogo; VITA.da = performance.now(); VITA.debito = 0; VITA.strada = null; VITA.medita = null; VITA.partita = false; VITA.terra = 0; episodio = -2; tSim0 = 0; tEnergia = 0; J = 0; W._jp_fisiologia(affatica, recupera); batti(0); return true;
}
let batte = false, affatica = 1;
// quanto dura ogni ciclo di comando (PMC, maestro, riflessi, fisica): gli ultimi 20000, per dire con onestà se regge i 100 Hz
const TEMPI = { v: new Float32Array(20000), n: 0 }, cronometra = f => { const t = performance.now(), r = f(); TEMPI.v[TEMPI.n++ % 20000] = performance.now() - t; return r; };
function tempi(azzera) { const n = Math.min(TEMPI.n, 20000), a = Float32Array.from(TEMPI.v.subarray(0, n)).sort(), q = x => n ? a[Math.floor(x * (n - 1))] : 0; let s = 0; for (const x of a) s += x; if (azzera) TEMPI.n = 0; return { n, media: n ? s / n : 0, minimo: q(0), mediana: q(0.5), p90: q(0.9), p99: q(0.99), massimo: q(1) }; }
// in ritardo si riparte subito con un messaggio: setTimeout(0) ripetuto dura almeno 4 ms, e a ogni giro si perderebbe mezzo ciclo
const subito = new MessageChannel(); subito.port1.onmessage = () => { batte = false; cicloVita(); };
function batti(ms) { if (batte) return; batte = true; if (ms < 1) subito.port2.postMessage(0); else setTimeout(() => { batte = false; cicloVita(); }, ms); }
function cicloVita() {
  if (!VITA.attiva || corre) return; const t0 = performance.now(); let passati = Math.min(120, t0 - VITA.da); VITA.da = t0; if (VITA.pausa) { batti(200); return; }
  if (VITA.terra === 2) { ripensa(t0); return; }
  if (VITA.medita) { medita(t0); return; }
  VITA.debito = Math.min(60, VITA.debito + passati); let n = 0;
  while (VITA.debito >= 10 && n < 6) {
    const r = cronometra(W._jv_passo); VITA.debito -= 10; VITA.passi++; n++; const t = W._jp_tempo(); if (t - tEnergia >= 0.5) { tEnergia = t; if (VITA.terra) energiaVita(); else bisogno(); }
    if (r === 2) finito(); if (r === 0) { cade(); break; } if (r === 4) { pensa(); break; } if (r === 5) rialzata(); if (r === 6) { VITA.medita = { da: performance.now(), detto: 0 }; posaVita(); batti(0); return; } if (VITA.strada && VITA.passi % 20 === 0) prosegui();
  }
  const t1 = performance.now(); if (n) VITA.ms += (((t1 - t0) / n) - VITA.ms) * 0.05; if (t1 - VITA.dal > 2000) { VITA.hz = VITA.passi / (t1 - VITA.dal) * 1000; VITA.passi = 0; VITA.dal = t1; }
  if (n && t1 - VITA.posa > (VITA.debito >= 20 ? 40 : 15)) {      // in affanno lo schermo si aggiorna meno spesso, il corpo no
    VITA.posa = t1; posaVita(); }
  if (VITA.terra !== 2 && VITA.attiva) batti(Math.max(0, 10 - VITA.debito - (performance.now() - t1)));
}
function posaVita() { posa('posa', { stanca: VITA.stanca, riposa: !!VITA.riposa, vita: num(W._jv_stato(), 72), hz: VITA.hz, ms: VITA.ms, bisogno: VITA.b.slice() }); }
function energiaVita() {
  const e = num(W._jv_energia(), 32); if (!(e[0] > 0)) return null; const netto = Math.max(0, e[1] - (PIEDI_CALCOLATI - PIEDI_MISURATI));
  const m = { tipo: 'energia', vita: true, dt: e[0], W: netto, J: netto * e[0], umberger: e[2], positivo: e[3], negativo: e[4], attivazione: e[6], hz: e[7], fatica: e.slice(8, 8 + REG), punta: e.slice(24, 24 + REG), regioni: e.slice(15, 15 + REG), massima: e[22], bacino: e[23] }; postMessage(m); return m;
}
function bisogno() {
  const m = energiaVita(); if (!m) return; const s = num(W._jv_stato(), 72), muove = !!s[16];
  if (muove && VITA.scelta && s[18] && s[51] && !VITA.strada) { const q = VITA.mete.find(z => Math.hypot(z.x - s[52], z.y - s[53]) < 0.01); if (q && q.via) { if (VITA.suolo) { if (!VITA.partita) { VITA.partita = true; incammina(q.via); } } else { VITA.strada = q.via.slice(); W._jv_prosegui(VITA.strada[0][0], VITA.strada[0][1]); } } }
  for (let i = 0; i < REG; i++) { const w = Math.max(0, m.regioni[i] - FERMA_W[i]) * m.dt; VITA.b[i] += (1 - VITA.b[i]) * VITA.sveglia * (0.25 + 1.5 * VITA.voglia) * m.dt / TAU; VITA.b[i] *= Math.exp(-w * [1, 1, 1, 0.8, 2.5, 6, 25][i] / SAZIO); }
  if (!muove && !s[17] && !((VITA.giri = (VITA.giri || 0) + 1) % 8)) VITA.stanca = W._jv_rischio(1.8, 0.8) > 0.15;      // la direbbe stanca anche per una camminata normale?
  if (muove || s[17] || VITA.chiesto) return;
  if (VITA.riposa) { const q = VITA.poi; if (!q) VITA.riposa = 0; else if (rischio(q, s) < 0.08 || performance.now() - VITA.riposa > 240000) { VITA.poi = null; VITA.riposa = 0; onmessage({ data: { ...q, comunque: true } }); } return; }      // aspetta che le gambe si riposino, poi va
  if (VITA.scelta) { VITA.scelta = false; VITA.aspetta = performance.now() + 3000; }      // ci ha pensato e nessun movimento conveniva: ci riprova fra tre secondi, quando il bisogno è cresciuto
  if (!s[64]) { metti(VITA.b); W._jv_decidi(VITA.vigore, VITA.prudenza, 1, 48); VITA.scelta = true; return; }      // dopo una posa si torna dritta; la rete sceglie quanto in fretta
  if (performance.now() < (VITA.aspetta || 0) && !VITA.passeggia) return; VITA.strada = null; let max = Math.max(...VITA.b); if (VITA.passeggia && VITA.sveglia > 0.15) max = 1;      // il sé ha scelto di camminare: si va, finché non sceglie altro
  // si muove quando il bisogno passa la soglia; stanca o assonnata, la soglia sale
  if (max > 0.42 + 0.5 * Math.max(0, m.massima - 0.25) + 0.4 * (1 - VITA.sveglia) && VITA.sveglia > 0.15) { 
    if (VITA.passeggia && VITA.mete.length) { const q = VITA.mete.map(z => [z.interesse + 0.15 * Math.random(), z]).sort((x, y) => y[0] - x[0])[0][1]; rischio({ strada: q.via }, s); if (incammina(q.via)) { VITA.scelta = true; VITA.verso = q.nome; return; } }
    metti(VITA.b); W._jv_decidi(VITA.vigore, VITA.prudenza, 1, 192); VITA.scelta = true;
    for (const q of VITA.mete) W._jv_meta(q.x, q.y, q.strada, q.giro, 0.22, 0.2, q.interesse); }
}
// probabilità di cadere andando dove le si chiede, con la stanchezza che ha adesso (la dice la rete)
function rischio(m, s) {
  let x = s[3], y = s[4], a = s[5], strada = 0, giro = 0; if (m.cmd === 'cammina') { strada = m.n * m.L; giro = m.n * Math.abs(m.g || 0); }
  else for (const [u, v] of m.strada) { const b = Math.atan2(u - x, y - v); giro += Math.abs(Math.atan2(Math.sin(b - a), Math.cos(b - a))); strada += Math.hypot(u - x, v - y); a = b; x = u; y = v; }
  return W._jv_rischio(strada, giro);
}
function finito() {
  const s = num(W._jv_stato(), 72); VITA.storia.fatti++; const v = VITA.scelta ? VITA.mete.find(q => Math.hypot(q.x - s[52], q.y - s[53]) < 0.01) : null; postMessage({ tipo: 'vita', che: 'finito', movimento: s.slice(18, 23), previsto: s.slice(23, 36), vero: s.slice(36, 49), sorpresa: s[49], valore: s[50], meta: s[51] && s[18] ? { x: s[52], y: s[53], nome: v && v.nome } : null, sua: !!VITA.scelta, correzione: num(W._jv_correzione(), 28), storia: VITA.storia }); VITA.scelta = VITA.partita = false; VITA.chiesto = false; VITA.strada = null;
  if (VITA.poi && !VITA.riposa) { const q = VITA.poi; VITA.poi = null; onmessage({ data: q }); }
}
// Joi 6.9.8: caduta, il corpo si lascia andare finché è fermo (terra 1); poi pensa come rialzarsi, provando nella mente la sua stessa fisica mentre il corpo vero sta fermo (2);
// quando una prova riesce la esegue (3) e torna a guidare il PMC. Se non trova la strada resta giù, riposa un po' e ci ripensa; non viene rimessa in piedi di nascosto.
const PENSA_S = 900;      // secondi di movimento che prova al massimo prima di riposare
function cade() {
  posaVita(); const di_nuovo = VITA.terra === 3; VITA.storia.cadute++; VITA.chiesto = VITA.scelta = false; VITA.riposa = 0; VITA.strada = null; if (!VITA.terra) VITA.poi = null; if (!VITA.terra) { VITA.rinunce = 0; VITA.caduta = performance.now(); }
  postMessage({ tipo: 'vita', che: 'caduta', sua: !!VITA.scelta, di_nuovo }); if (!W._jv_a_terra()) { VITA.terra = 0; vivi(VITA.luogo); return; } VITA.terra = 1; VITA.debito = 0; tEnergia = W._jp_tempo(); batti(10);
}
function pensa() {
  if (performance.now() < (VITA.riprova || 0)) return;      // sta riposando
  posaVita(); VITA.terra = 2; VITA.semi = (VITA.semi || 0) + 1; VITA.pensaDa = VITA.detto = performance.now(); W._jv_pensa(VITA.semi, PENSA_S); chiediAiuto(); postMessage({ tipo: 'vita', che: 'pensa', provati: 0, prove: 0, aiutanti: VITA.aiutanti.length }); batti(0);
}
function ripensa(t0) {
  let r = VITA.mio || 0; while (!r && performance.now() - t0 < 30) r = W._jv_pensa_giro(4); VITA.mio = r; const c = num(W._jv_pensa_conti(), 8), t = performance.now(), A = VITA.aiutanti, altri = A.filter(a => a.pensa), tutte = A.reduce((z, a) => z + (a.prove || 0), 0);
  let piano = r > 0 ? 0 : null; if (piano === null) { const a = A.find(a => a.piano); if (a) { const n = a.piano.length, p = W._jv_piano(n); W.HEAPF64.set(a.piano, p >> 3); piano = a; } }
  if (piano === null && (!r || altri.length)) { if (t - VITA.detto > 700) { VITA.detto = t; const m = Math.max(c[2], ...A.map(a => a.dove || 0)); postMessage({ tipo: 'vita', che: 'pensa', provati: c[0] + A.reduce((z, a) => z + (a.provati || 0), 0), prove: c[1] + tutte, aiutanti: A.length, fase: Math.floor(m / 100), da: (t - VITA.pensaDa) / 1000 }); } batti(r ? 50 : 0); return; }
  fermaAiuto(); VITA.mio = 0; VITA.da = t; VITA.debito = 0;
  if (piano !== null && (piano === 0 ? W._jv_esegui() : W._jv_esegui_piano())) { VITA.terra = 3; tEnergia = W._jp_tempo(); postMessage({ tipo: 'vita', che: 'ha_pensato', provati: c[0], prove: c[1] + tutte, durata: piano ? piano.durata : c[3], da: (t - VITA.pensaDa) / 1000, aiutante: !!piano }); for (const a of A) a.piano = null; batti(0); return; }
  W._jv_resta(); VITA.terra = 1; VITA.rinunce = (VITA.rinunce || 0) + 1; VITA.riprova = t + 20000; tEnergia = W._jp_tempo(); postMessage({ tipo: 'vita', che: 'non_riesce', volte: VITA.rinunce, prove: c[1] + tutte, fase: Math.floor(c[2] / 100) }); batti(0);
}
// gli aiutanti: li crea la pagina (un Web Worker ciascuno, con questo stesso programma) la prima volta che servono, e li chiude quando Joi è in piedi
function chiediAiuto() {
  VITA.mio = 0; if (!VITA.aiutanti.length) postMessage({ tipo: 'vita', che: 'serve_aiuto' }); for (const a of VITA.aiutanti) dai(a); }
function fermaAiuto() { for (const a of VITA.aiutanti) { a.porta.postMessage({ cmd: 'aiuto_basta' }); a.pensa = false; } }
function dai(a) { const p = W._jv_blocco() >> 3, b = W.HEAPF64.slice(p, p + W.HEAPF64[p]); a.pensa = true; a.piano = null; a.prove = a.provati = a.dove = 0; a.porta.postMessage({ cmd: 'aiuto_pensa', b, seme: VITA.semi * 100 + 1 + VITA.aiutanti.indexOf(a), secondi: PENSA_S, suolo: VITA.ultimoSuolo }); }
function aiutante(porta) { const a = { porta, pensa: false }; VITA.aiutanti.push(a); porta.onmessage = e => { const m = e.data; Object.assign(a, { prove: m.prove, provati: m.provati, dove: m.dove }); if (m.fine && a.pensa) { a.pensa = false; if (m.piano) { a.piano = m.piano; a.durata = m.durata; } } }; if (VITA.terra === 2) dai(a); }
// dalla parte dell'aiutante: pensa a pezzi, così sente quando può smettere
const AIUTO = { porta: null, giro: 0 };
function aiuta_(m) {
  if (m.cmd === 'aiuto_basta') { AIUTO.giro++; return; } if (m.cmd !== 'aiuto_pensa') return; const g = ++AIUTO.giro, P_ = AIUTO.porta; if (m.suolo) posaSuolo(m.suolo); else W._jv_terreno(0, 0, 0, 0);
  const p = W._jv_blocco() >> 3; if (m.b.length !== W.HEAPF64[p] || !W._jv_avvia(0, 0, 0)) { P_.postMessage({ fine: true }); return; } W.HEAPF64.set(m.b, W._jv_blocco() >> 3); if (!W._jv_pensa_blocco(m.seme, m.secondi)) { P_.postMessage({ fine: true }); return; }
  const canale_ = new MessageChannel(), giro = () => { if (g !== AIUTO.giro) return; const t0 = performance.now(); let r = 0; while (!r && performance.now() - t0 < 200) r = W._jv_pensa_giro(4); const c = num(W._jv_pensa_conti(), 8), o = { prove: c[1], provati: c[0], dove: c[2] }; if (!r) { P_.postMessage(o); canale_.port2.postMessage(0); return; }
    o.fine = true; if (r > 0) { const q = W._jv_piano(0) >> 3; o.piano = W.HEAPF64.slice(q, q + W._jv_piano_n()); o.durata = c[3]; } P_.postMessage(o); }; canale_.port1.onmessage = giro; giro(); }
function posaSuolo(m) {
  for (const k in m.attriti || {}) W._jv_materiale(+k, m.attriti[k][0], m.attriti[k][1] || 0.02);
  if (m.tipo === 'griglia') { const g = m.g, n = g.nx * g.ny, q = W._malloc(4 * n), t = g.materiali ? W._malloc(n) : 0; W.HEAPU8.set(new Uint8Array(g.quote.buffer, g.quote.byteOffset, 4 * n), q); if (t) W.HEAPU8.set(g.materiali, t); W._jv_griglia(g.nx, g.ny, g.x0, g.y0, g.cella, q, t); W._free(q); if (t) W._free(t); }
  else W._jv_terreno(m.tipo === 'pendio' ? 1 : 0, (m.gradi || 0) * Math.PI / 180, m.verso || 0, m.materiale || 0); }
function rialzata() { VITA.terra = 0; VITA.riprova = 0; VITA.storia.rialzate = (VITA.storia.rialzate || 0) + 1; tEnergia = W._jp_tempo(); postMessage({ tipo: 'vita', che: 'rialzata', da: (performance.now() - (VITA.caduta || 0)) / 1000 }); if (VITA.poi) { const q = VITA.poi; VITA.poi = null; onmessage({ data: q }); } }
function aiuta() { if (!VITA.terra) return; const p = W._jp_xpos() >> 3; fermaAiuto(); if (VITA.terra === 2) W._jv_resta(); vivi([W.HEAPF64[p + 3], W.HEAPF64[p + 4], VITA.luogo[2]]); postMessage({ tipo: 'vita', che: 'rialzata', aiutata: true }); posaVita(); }      // la rimette in piedi chi parla con lei, e lo si dice
// Joi 6.9.8: in piano si parte e basta; su un terreno la strada si studia a tratti, da ferma, provando nella mente i prossimi passi (motore_c/joi_strada.h)
function incammina(via) {
  if (!VITA.suolo) { VITA.strada = null; if (!W._jv_vai(via[0][0], via[0][1], 0, 0)) return 0; VITA.strada = via.slice(); return 1; }
  const p = W._jv_strada_punti() >> 3, n = Math.min(64, via.length); for (let i = 0; i < n; i++) { W.HEAPF64[p + 2 * i] = via[i][0]; W.HEAPF64[p + 2 * i + 1] = via[i][1]; } VITA.strada = null; VITA.partita = true; return W._jv_strada(n, VITA.passo = (VITA.passo || 0) + 1);
}
function medita(t0) {
  let r = 0; while (!r && performance.now() - t0 < 30) r = W._jv_strada_giro(4); const t = performance.now(), M = VITA.medita;
  if (!r) { if (t - M.detto > 700) { M.detto = t; const c = num(W._jv_strada_conti(), 8); postMessage({ tipo: 'vita', che: 'studia', provati: c[5], prove: c[6], tratto: c[3] + 1, da: (t - M.da) / 1000 }); } batti(0); return; }
  VITA.medita = null; VITA.da = t; VITA.debito = 0; if (r < 0) { VITA.scelta = VITA.chiesto = VITA.partita = false; VITA.aspetta = t + 5000; postMessage({ tipo: 'vita', che: 'non_passa', da: (t - M.da) / 1000 }); } else { const c = num(W._jv_strada_conti(), 8); postMessage({ tipo: 'vita', che: 'studiato', prove: c[2], cambiati: c[4], tratto: c[3] }); } batti(0);
}
function smettiDiMeditare() { if (!VITA.medita) return; W._jv_strada_annulla(); VITA.medita = null; VITA.scelta = VITA.chiesto = VITA.partita = false; VITA.da = performance.now(); VITA.debito = 0; batti(0); }
// la strada ha più punti (si gira attorno ai mobili): arrivata vicino a uno, si prosegue verso il prossimo senza fermarsi
function prosegui() { const s = W._jv_stato() >> 3, x = W.HEAPF64[s + 3], y = W.HEAPF64[s + 4], q = VITA.strada[0]; if (VITA.strada.length > 1 && Math.hypot(q[0] - x, q[1] - y) < 0.38) { VITA.strada.shift(); W._jv_prosegui(VITA.strada[0][0], VITA.strada[0][1]); } }
const canale = new MessageChannel();
canale.port1.onmessage = () => ciclo();
const prossimo = () => canale.port2.postMessage(0);

// un movimento registrato si fa dove si trova Joi: lo stesso movimento, spostato e girato (il pavimento è piano, la fisica non cambia)
function sposta(xpos, xquat) {
  const [x, y, a] = VITA.luogo; if (!x && !y && !a) return; const c = Math.cos(a), s = Math.sin(a), h = Math.cos(a / 2), k = Math.sin(a / 2);
  for (let b = 1; b < nb; b++) { const i = 3 * b, j = 4 * b, X = xpos[i], Y = xpos[i + 1]; xpos[i] = c * X - s * Y + x; xpos[i + 1] = s * X + c * Y + y; const w = xquat[j], u = xquat[j + 1], v = xquat[j + 2], z = xquat[j + 3]; xquat[j] = h * w - k * z; xquat[j + 1] = h * u - k * v; xquat[j + 2] = h * v + k * u; xquat[j + 3] = h * z + k * w; }
}
function posa(tipo, altro) {
  const px = W._jp_xpos() >> 3, pq = W._jp_xquat() >> 3, pa = W._jp_act() >> 3;
  const xpos = Float32Array.from(W.HEAPF64.subarray(px, px + 3 * nb));
  const xquat = Float32Array.from(W.HEAPF64.subarray(pq, pq + 4 * nb));
  if (!VITA.attiva) sposta(xpos, xquat);
  const act = new Float32Array(mus.length);
  for (let j = 0; j < mus.length; j++) act[j] = W.HEAPF64[pa + actadr[j]];
  const t = W._jp_tempo();
  postMessage({ tipo, t, episodio, xpos, xquat, act, reale: (performance.now() - tReale0) / 1000, sim: t - tSim0, ...(altro || {}) },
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
    continua = cronometra(W._jp_passo); const t = W._jp_tempo();
    if (serie && !serie.finita && t >= serie.prossimo - 1e-6) giro(t); else if (t - tEnergia >= 0.5) energia(); else continue; tEnergia = t;
  } while (continua && performance.now() - t0 < 14);
  posa('posa');
  if (!continua) {
    corre = false; energia(); tFermo = performance.now(); const s = serie; serie = null;
    postMessage({ tipo: 'fine', episodio, esito: esito(), J, serie: s && { fatte: s.fatte, volute: s.n, motivo: s.motivo || null, primo: s.primo, ultimo: s.ultimo } }); torna(!!W.HEAPF64[W._jp_esito() >> 3]); return;
  }
  prossimo();
}
// alla fine di un movimento registrato si resta lì in piedi, e torna a guidare il PMC
function torna(caduta) { if (!VITA.ha) return; if (caduta) { VITA.attiva = true; episodio = -2; VITA.da = performance.now(); VITA.terra = 0; cade(); } else vivi(VITA.luogo); }
onmessage = async ev => {
  const m = ev.data;
  if (VITA.medita && ['terreno', 'vivi', 'vai', 'cammina', 'raggiungi', 'posa', 'basta', 'aiuta', 'avvia', 'spinta', 'fatica', 'carica'].includes(m.cmd)) smettiDiMeditare();      // le si chiede altro mentre studia la strada: il corpo è ancora com'era, e fa quello. Il resto (i ritmi dal corpo fisiologico, ogni secondo) non la distrae
  try {
    if (m.cmd === 'aiutante') { aiutante(m.porta); return; } if (m.cmd === 'aiutanti_via') { VITA.aiutanti = []; return; }
    if (m.cmd === 'aiuto') {      // questo Worker è un aiutante: solo il corpo e la fisica
      W = await JoiMotoreWasm(); W.FS.mkdir('/dati'); W.FS.writeFile('/dati/joi_cmc.mjb', new Uint8Array(m.mjb)); W.FS.writeFile('/dati/parametri.bin', new Uint8Array(m.parametri)); if (W._jp_carica() <= 0) throw new Error('aiutante: corpo non caricato'); W.FS.unlink('/dati/joi_cmc.mjb');
      AIUTO.porta = m.porta; m.porta.onmessage = e => aiuta_(e.data); m.porta.postMessage({ pronto: true }); return; }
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
    } else if (m.cmd === 'vivi') {              // la rete del PMC arriva una volta sola
      if (m.pesi) { const q = new Uint8Array(m.pesi), p = W._malloc(q.length); W.HEAPU8.set(q, p); VITA.ha = !!W._jv_pesi(p, q.length, m.seme || 1); W._free(p); if (!VITA.ha) throw new Error('la rete del PMC non si legge'); if (m.correzione && m.correzione.length === 28) { metti(m.correzione); W._jv_rimetti(); } }
      if (!corre) vivi(m.luogo || VITA.luogo);
    } else if (m.cmd === 'pausa') { VITA.pausa = m.si; if (!m.si) { VITA.da = performance.now(); VITA.debito = 0; VITA.dal = VITA.da; VITA.passi = 0; }
    } else if (m.cmd === 'voglia') {            // dal sé: quanto ha bisogno di muoversi, con quale vigore, quanto è sveglia
      Object.assign(VITA, m.v);
    } else if (m.cmd === 'tempi') { postMessage({ tipo: 'vita', che: 'tempi', t: tempi(m.azzera) });
    } else if (m.cmd === 'terreno') {          // il suolo cambia: la fisica prende la griglia (o il pendio) e Joi si rimette in piedi dov'è la partenza
      if (corre) return; fermaAiuto(); if (VITA.terra === 2) W._jv_resta(); VITA.suolo = m.tipo !== 'piano'; VITA.partita = false; posaSuolo(m); VITA.ultimoSuolo = m.tipo === 'piano' ? null : m;
      VITA.poi = null; VITA.mete = []; VITA.riposa = 0; VITA.riprova = 0; VITA.chiesto = VITA.scelta = false; vivi(m.luogo || [0, 0, 0]); posaVita();
    } else if (m.cmd === 'mete') { VITA.mete = m.mete;
    } else if (m.cmd === 'vai' || m.cmd === 'cammina' || m.cmd === 'raggiungi' || m.cmd === 'posa') {      // chiesto da chi parla con lei: viene prima della sua scelta
      if (!VITA.attiva) return; if (VITA.terra) { if (m.cmd === 'vai' || m.cmd === 'cammina') { VITA.poi = m; postMessage({ tipo: 'vita', che: 'comando', cmd: m.cmd, r: 1, terra: true }); } return; }      // a terra: prima si rialza, poi fa ciò che le è stato chiesto
      VITA.chiesto = true; VITA.scelta = false; let r = 1;
      VITA.riposa = 0; if (m.cmd === 'vai' || m.cmd === 'cammina') { const s = num(W._jv_stato(), 72), p = rischio(m, s); if (p > 0.15 && !m.comunque) {      // la rete sceglie anche il passo
        VITA.poi = m; VITA.riposa = performance.now(); VITA.chiesto = false; postMessage({ tipo: 'vita', che: 'comando', cmd: m.cmd, r, stanca: true }); return; } }
      if (m.cmd === 'vai' || m.cmd === 'cammina') { const s = num(W._jv_stato(), 72); if (!s[64]) { VITA.poi = m; if (!s[16]) { metti(new Array(14).fill(0)); W._jv_posa(1.4); } postMessage({ tipo: 'vita', che: 'comando', cmd: m.cmd, r }); return; } }      // prima si raddrizza, poi cammina
      if (m.cmd === 'vai') { r = incammina(m.strada); if (!r) VITA.chiesto = false; }
      else if (m.cmd === 'cammina' && VITA.suolo) { const s = num(W._jv_stato(), 72), d = m.n * (m.L || 0.2), a = s[5] + 0.5 * m.n * (m.g || 0); r = incammina([[s[3] + d * Math.sin(a), s[4] - d * Math.cos(a)]]); if (!r) VITA.chiesto = false; }
      else if (m.cmd === 'cammina') W._jv_cammina(m.n, 0, m.g || 0);
      else if (m.cmd === 'posa') { metti(m.meta); W._jv_posa(m.T || 1.2); }
      else { metti(m.punto); r = W._jv_raggiungi(m.lato, m.T || 1.2, m.max || 0.05); if (!(r >= 0 && r <= (m.max || 0.05))) VITA.chiesto = false; }
      postMessage({ tipo: 'vita', che: 'comando', cmd: m.cmd, r });
    } else if (m.cmd === 'aiuta') { if (VITA.attiva) aiuta();
    } else if (m.cmd === 'basta') { if (VITA.attiva) { VITA.riposa = 0; VITA.poi = VITA.strada = null; W._jv_basta(); }
    } else if (m.cmd === 'avvia') {
      if (VITA.attiva) { const s = num(W._jv_stato(), 72); VITA.luogo = [s[55], s[56], s[5]]; VITA.attiva = false; tFermo = 0; }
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
      recupera = m.recupera; affatica = m.affatica; if (W) W._jp_fisiologia(m.affatica, m.recupera);
    } else if (m.cmd === 'fatica') {          // la fatica rimasta dall'ultima volta, per regione
      const p = W._jp_posto_fatica() >> 3; m.regioni.forEach((x, i) => { W.HEAPF64[p + i] = x; }); W._jp_metti_fatica(); tFermo = performance.now();
    } else if (m.cmd === 'ferma') {
      corre = false;
    }
  } catch (e) { postMessage({ tipo: 'errore', messaggio: String(e && e.message || e) }); }
};
