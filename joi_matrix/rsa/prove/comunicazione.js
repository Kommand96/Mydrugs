// Joi 6.5.4: quanto serve ragionare sull'altro? Successo comunicativo su giochi di riferimento casuali.
//
// PROTOCOLLO, scritto prima di far girare la prova (20/12/2026) e non cambiato dopo:
//  * 20 000 giochi per configurazione, seme 2026. |R| ∈ {2, 3, 4} stati, |M| ∈ {2, 3, 4, 5} messaggi, scelti a caso.
//    Lessico: ogni casella vera con probabilità 1/2, ripescato finché ogni stato ha almeno un messaggio vero, ogni
//    messaggio almeno uno stato vero, e due stati non hanno la stessa colonna (altrimenti nessuno li distingue).
//  * Prior piatto, costi 0; α = 1 (il caso del handout) e α = 4.
//  * Il bersaglio è uniforme. Il successo è calcolato esatto, non campionato:
//      Σ_r P(r) Σ_m S(m|r) · Pr[l'ascoltatore sceglie r | m], con la scelta = argmax e i pareggi divisi in parti uguali.
//  * Parlanti: S0 letterale (uniforme sui messaggi veri) e S1 pragmatico (equazione 3). Ascoltatori: L0 (eq. 2), L1 (eq. 4).
//  * Ipotesi dichiarate prima: (H1) con il parlante S1, L1 riesce più di L0 in media. (H2) con il parlante letterale S0
//    non si sa: L1 presuppone un parlante S1 e può sbagliare chi parla alla lettera; si riporta quello che esce.
//  * Si riportano media, errore standard e quota di giochi in cui L1 fa meglio / peggio / uguale a L0.
'use strict';
const R = require('../js/rsa.js');
function casuale(seme) { let a = seme >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function giocoCasuale(rnd, alfa) {
  let nR, nM;
  // correzione di fattibilità, fatta prima di vedere qualunque risultato: con nM messaggi esistono solo 2^nM − 1
  // colonne non vuote e diverse, quindi (4 stati, 2 messaggi) è impossibile e il ripescaggio non finiva mai
  do { nR = 2 + Math.floor(rnd() * 3); nM = 2 + Math.floor(rnd() * 4); } while (Math.pow(2, nM) - 1 < nR);
  for (;;) {
    const lex = Array.from({ length: nM }, () => Array.from({ length: nR }, () => (rnd() < 0.5 ? 1 : 0)));
    if (lex.some((r) => !r.some(Boolean))) continue;
    if ([...Array(nR).keys()].some((j) => !lex.some((r) => r[j]))) continue;
    const col = [...Array(nR).keys()].map((j) => lex.map((r) => r[j]).join(''));
    if (new Set(col).size < nR) continue;
    return R.gioco({ stati: col.map((_, i) => 'r' + i), messaggi: lex.map((_, i) => 'm' + i), lessico: lex, alfa });
  }
}
function sceltaProb(L) {   // per ogni messaggio, la probabilità di scegliere ciascuno stato (argmax, pareggi divisi)
  return L.map((r) => { const mx = Math.max(...r); if (mx <= 0) return r.map(() => 0); const b = r.map((x) => (Math.abs(x - mx) < 1e-12 ? 1 : 0)); const n = b.reduce((a, x) => a + x, 0); return b.map((x) => x / n); });
}
function successo(g, S, L) {
  const C = sceltaProb(L); let s = 0;
  g.stati.forEach((_, r) => g.messaggi.forEach((_, m) => { s += g.prior[r] * S[r][m] * C[m][r]; }));
  return s;
}
const N = 20000, out = [];
for (const alfa of [1, 4]) {
  const rnd = casuale(2026);
  const acc = { S0L0: [], S0L1: [], S1L0: [], S1L1: [] };
  let amb = 0;
  for (let i = 0; i < N; i++) {
    const g = giocoCasuale(rnd, alfa), x = R.rsa(g);
    const S0 = g.stati.map((_, r) => { const v = g.lessico.map((row) => row[r]); const z = v.reduce((a, b) => a + b, 0); return v.map((b) => b / z); });
    acc.S0L0.push(successo(g, S0, x.L0)); acc.S0L1.push(successo(g, S0, x.L1));
    acc.S1L0.push(successo(g, x.S1, x.L0)); acc.S1L1.push(successo(g, x.S1, x.L1));
    if (x.L0.some((r) => r.filter((v) => v > 0).length > 1)) amb++;
  }
  const media = (v) => v.reduce((a, b) => a + b, 0) / v.length;
  const es = (v) => { const m = media(v); return Math.sqrt(v.reduce((a, b) => a + (b - m) ** 2, 0) / (v.length - 1) / v.length); };
  const conf = (a, b) => { let m = 0, p = 0, u = 0; a.forEach((x, i) => { const d = b[i] - x; if (d > 1e-12) m++; else if (d < -1e-12) p++; else u++; }); return { L1meglio: m / a.length, L1peggio: p / a.length, uguale: u / a.length }; };
  const diff = (a, b) => b.map((x, i) => x - a[i]);
  const r = {
    alfa, giochi: N, giochiConAmbiguita: amb,
    'parlante S1': { L0: media(acc.S1L0), L1: media(acc.S1L1), differenza: media(diff(acc.S1L0, acc.S1L1)), es: es(diff(acc.S1L0, acc.S1L1)), ...conf(acc.S1L0, acc.S1L1) },
    'parlante S0 letterale': { L0: media(acc.S0L0), L1: media(acc.S0L1), differenza: media(diff(acc.S0L0, acc.S0L1)), es: es(diff(acc.S0L0, acc.S0L1)), ...conf(acc.S0L0, acc.S0L1) },
  };
  out.push(r);
}
const f = (x) => (typeof x === 'number' ? +x.toFixed(4) : x);
console.log(JSON.stringify(out, (k, v) => f(v), 2));
