/* Joi 6.9.6 — decisione696.js: le scelte di Joi in chat con RL-ARD (rlard.hpp, WebAssembly, blocco j696_wasm). GPL-3.0.
 *   Miletić e altri 2021, eLife 10:e63055: ogni alternativa corre verso una soglia; la spingono l'urgenza, il vantaggio sulle altre e la somma dei valori. Vince la prima, e il tempo della gara è il tempo della decisione.
 *   1. iniziativa: rispondere e basta, fare una domanda, raccontare un pensiero. I valori li prevede l'agente CTCS-HRRL della 6.9.3; RL-ARD corregge con ciò che impara di questa persona.
 *   2. quale risposta fra quelle quasi pari trovate nella banca: prima era una lotteria soft-max; impara dai pollici da quali fonti piacciono di più.
 *   3. la pausa prima di parlare è il tempo della decisione, se il calcolo è già finito.
 * Mai per crisi, salute, minorenni, promemoria e risposte fisse. Tutto resta in questo browser; «dimentica quello che ti ho raccontato» cancella anche questo. Misure e limiti: decisione696/LEGGIMI.md. */
(function (root) {
  'use strict';
  const FONTI = ['persona_chat', 'soda', 'chronicles', 'personalita'], CFG = { attivo: true, K: .3, soglia: 3.5, kappa: 2, pausaMax: 2500, fretta: [1.59 / 1.83, 2.92 / 2.52] };      // fretta: quanto cambiano soglia e urgenza da accuratezza a velocità (tabella 1, esperimento 2)
  const S = { gare: 0, ultima: null, fretta: false, quando: [], di: new Map(), pollici: 0, t0: 0 }; let M = null, inCorso = null, salvato = null, errore = null, kI = -1, kR = -1, kF = -1, prima = null;
  const leggi = (p, n) => { p >>= 3; return M.HEAPF64.subarray(p, p + n); };
  function carica() {
    if (M) return Promise.resolve(M); if (!inCorso) inCorso = (async () => {
      const m = await root.JoiDecisione696({ wasmBinary: await root.JoiSFT.blocco('j696_wasm') }); m._d_seme(root.seme696 || crypto.getRandomValues(new Uint32Array(1))[0]);
      kI = m._d_nuova(3, 1, .13, CFG.soglia, .11, 2.46, 2.25, .36, 0); kR = m._d_nuova(8, 1, .13, 2.14, .11, 2.46, 2.25, .36, 0); kF = m._d_nuova(FONTI.length, 1, .13, 2.14, .11, 2.46, 2.25, .36, 0); M = m; rimetti(salvato); return M;      // tabella 1, esperimento 1; soglia dell'iniziativa, K e κ tarati
    })().catch(e => { errore = String(e && e.message || e); inCorso = null; throw e; }); return inCorso;
  }
  function rimetti(s) {
    for (const k of [kI, kR, kF]) M._d_azzera(k); prima = null; if (!s) return;
    for (const [k, q, n] of [[kI, s.i, 3], [kF, s.f, FONTI.length]]) if (Array.isArray(q) && q.length === n && q.every(Number.isFinite)) leggi(M._d_Q(k), n).set(q.map(x => Math.max(-4, Math.min(4, x)))); if (Array.isArray(s.n) && s.n.length === FONTI.length) M.HEAP32.set(s.n.map(x => x | 0), M._d_prove(kF) >> 2);
  }
  const serializza = () => M ? { v: 1, i: Array.from(leggi(M._d_Q(kI), 3)), f: Array.from(leggi(M._d_Q(kF), FONTI.length)), n: Array.from(M.HEAP32.subarray(M._d_prove(kF) >> 2, (M._d_prove(kF) >> 2) + FONTI.length)), g: S.gare } : salvato;
  function avvia(s) { salvato = s && s.v === 1 ? s : null; if (salvato) S.gare = salvato.g | 0; if (M) rimetti(salvato); }
  function dimentica() { salvato = null; Object.assign(S, { gare: 0, ultima: null, fretta: false, quando: [], di: new Map(), pollici: 0 }); if (M) rimetti(null); }
  /** chi scrive poche parole, una frase dietro l'altra, ha fretta: decisioni più veloci e meno accurate, come nell'esperimento 2 */
  function ritmo(testo) { const t = S.t0 = Date.now(), w = String(testo).trim().split(/\s+/).length; S.quando.push([t, w]); if (S.quando.length > 3) S.quando.shift(); const q = S.quando; S.fretta = q.length === 3 && q.every(x => x[1] <= 4) && q[2][0] - q[0][0] < 16000; }
  function corri(k, valori, ammesse, che, nomi) {
    leggi(M._d_valori(), valori.length).set(valori); const a = M._d_scegli(k, 0, ammesse, S.fretta ? CFG.fretta[0] : 1, S.fretta ? CFG.fretta[1] : 1), t = M._d_tempo(), n = valori.map((_, i) => i).filter(i => ammesse >> i & 1); S.gare++;
    if (n.length > 1) { const T = M._d_attese(k), p = Array.from(leggi(M._d_prob(), n.length)); S.ultima = { che, scelta: nomi[a], tempo: t, atteso: T, prob: n.map((i, j) => [nomi[i], p[j]]), fretta: S.fretta }; } return { scelta: a, tempo: t };
  }
  // ---------- 1. iniziativa ----------
  /** dopo ogni messaggio della persona. punti: punteggi dell'agente (più basso = meglio); d: spinta di adesso; J: futuro atteso. Prima impara com'è andata la scelta precedente (Eq. 1), poi corre */
  function iniziativa(punti, ammesse, d, J) {
    if (!M || !CFG.attivo) return null; if (prima) M._d_impara(kI, 0, prima.a, .5 + (prima.d - (d + J - prima.J)) / CFG.K - prima.att);
    const val = punti.map(x => .5 + (d - x) / CFG.K), r = corri(kI, val, ammesse, 'iniziativa', ['rispondere e basta', 'una domanda', 'un pensiero']); prima = { a: r.scelta, d, J, att: val[r.scelta] }; return r;
  }
  const salta = () => { prima = null; };      // turno di crisi, di salute o di gioco: non conta come risposta all'iniziativa
  // ---------- 2. fra le risposte quasi pari ----------
  /** vicine: [{testo, fonte}], u: logaritmo dei pesi della vecchia lotteria. Se fra le vicine c'è una presa di distanza da una frase offensiva (Prosocial), i gusti imparati non contano */
  function risposta(vicine, u) {
    if (!M || !CFG.attivo || !vicine.length || vicine.length > 8) return null; const m = Math.max(...u), Q = leggi(M._d_Q(kF), FONTI.length), gusti = !vicine.some(v => v.fonte === 'prosocial');
    const val = vicine.map((v, i) => { const f = FONTI.indexOf(v.fonte); return .5 + (u[i] - m) / CFG.kappa + (gusti && f >= 0 ? Q[f] : 0); }), r = corri(kR, val, (1 << vicine.length) - 1, 'risposta', vicine.map(v => v.testo.slice(0, 40))); return r;
  }
  function usata(ris) { if (!ris || !ris.testo) return; S.di.delete(ris.testo); S.di.set(ris.testo, [ris.fonte, ris.tempo || 0]); if (S.di.size > 60) S.di.delete(S.di.keys().next().value); }
  function giudica(testo, valore) { const f = FONTI.indexOf((S.di.get(testo) || [])[0]); if (!M || f < 0 || !valore) return; M._d_impara(kF, 0, f, valore > 0 ? 1 : -1); S.pollici++; }
  // ---------- 3. la pausa ----------
  const tempoDi = testo => (S.di.get(testo) || [0, 0])[1];
  /** aspetta che passino i secondi della decisione, contati da t0 (di norma da quando la persona ha premuto invio); se il calcolo ha preso di più non aspetta */
  const pausa = (secondi, t0 = S.t0) => new Promise(r => { const m = Math.min(CFG.pausaMax, 1000 * (secondi || 0)) - (Date.now() - t0); m > 0 ? setTimeout(r, m) : r(); });
  // ---------- diagnostica ----------
  function linee() {
    if (!M) return [['scelte, RL-ARD (6.9.6)', errore ? 'errore: ' + errore : 'si carica…']]; const u = S.ultima, i = leggi(M._d_Q(kI), 3), f = leggi(M._d_Q(kF), FONTI.length), v = x => (x >= 0 ? '+' : '−') + Math.abs(x).toFixed(2);
    return [['scelte, RL-ARD (6.9.6)', 'gare ' + S.gare + (u ? ' · ultima (' + u.che + '): «' + u.scelta + '» in ' + u.tempo.toFixed(2) + ' s, attesi ' + u.atteso.toFixed(2) + ' · ' + u.prob.map(([n, p]) => (u.che === 'risposta' ? '«' + n + '»' : n) + ' ' + Math.round(100 * p) + '%').join(', ') + (u.fretta ? ' · di fretta' : '') : '')],
      ['che cosa ha imparato di te (6.9.6)', 'domande ' + v(i[1]) + ' · pensieri ' + v(i[2]) + ' · solo risposta ' + v(i[0]) + ' · dai pollici (' + S.pollici + '): ' + FONTI.map((n, k) => n + ' ' + v(f[k])).join(', ')]];
  }
  root.JoiDecide = { carica, avvia, serializza, dimentica, ritmo, iniziativa, salta, risposta, usata, giudica, pausa, tempoDi, linee, CFG, S, FONTI, pronta: () => !!M, _M: () => M };
})(typeof window !== 'undefined' ? window : globalThis);
