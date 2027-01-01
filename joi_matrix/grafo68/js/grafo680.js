/* Joi 6.8 — grafo680.js: la risposta letta direttamente nel grafo dei fatti. GPL-3.0.
 * Il modulo dei fatti della 6.5.8 conosce una quarantina di domande tipiche; il grafo di Wikidata che sta nella pagina ha oltre trecento relazioni. Qui una piccola rete legge la domanda e le righe delle schede delle cose
 * di cui si parla («composer: …», «record label: …») e sceglie la riga che risponde, o dice che nessuna risponde; una seconda rete sceglie, fra più valori, quello chiesto («il primo film»). Copia dal grafo, non inventa.
 * Per le domande di seguito («e il regista?») decide insieme di che cosa si parla e quale riga risponde (js/filo670.js dà le probabilità).
 * Addestrata (strumenti/righe_modello.py, valori_modello.py) su ConvMix (Christmann, Saha Roy, Weikum, CC BY 4.0, tradotto in locale con OPUS-MT, CC BY 4.0), Mintaka (Amazon, CC BY 4.0) e MKQA (Apple, CC BY-SA 3.0). Nella pagina ci sono solo i pesi. Fatti: Wikidata, CC0. */
(function (root) {
  'use strict';
  const J = () => root.JoiLettura; let R = null, V = null, prep = null; const CFG = { cose: 7, altri: .03, peso: 1, soglia: .5, taglio: 3, uno: .5, cosa: .1, certa: .3, tace: .2, sicura: .8, fiducia: null }, stato = { usi: 0, ultimo: null };
  const erf = x => { const t = 1 / (1 + .3275911 * Math.abs(x)), y = 1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - .284496736) * t + .254829592) * t * Math.exp(-x * x); return x < 0 ? -y : y; }, gelu = x => x * .5 * (1 + erf(x / Math.SQRT2));
  const lin = (W, b, x) => { const n = b.length, m = x.length, o = new Float64Array(n); for (let i = 0; i < n; i++) { let s = b[i]; for (let j = 0, k = i * m; j < m; j++) s += W[k + j] * x[j]; o[i] = s; } return o; };
  /** blocco j680_grafo: lunghezza dell'intestazione (4 byte), intestazione JSON, poi i pesi in int8 con una scala per riga (float32) */
  function daBlocco(u) {
    const n = new DataView(u.buffer, u.byteOffset, 4).getUint32(0, true), m = JSON.parse(new TextDecoder().decode(u.subarray(4, 4 + n))), b = u.slice(4 + n); let p = 0; const o = {};
    for (const [nome, righe, col] of m.forme) { const W = new Float32Array(righe * col), S = new Float32Array(b.slice(p, p + 4 * righe).buffer); p += 4 * righe; if (col === 1) { W.set(S); } else { const q = new Int8Array(b.buffer, p, righe * col); for (let i = 0; i < righe; i++) for (let j = 0; j < col; j++) W[i * col + j] = q[i * col + j] * S[i]; p += righe * col; } o[nome] = W; }
    const rete = k => { const r = {}; for (const x in o) if (x.startsWith(k + '.')) r[x.slice(k.length + 1)] = o[x]; return r; }; R = { ...m.r, w: Array.from({ length: m.r.copie || 1 }, (_, i) => rete('r' + i)) }; V = { ...m.v, w: rete('v') }; Object.assign(CFG, m.cfg || {}); return m;
  }
  const prepara = () => prep || (prep = (async () => { if (!R && root.JoiSFT) daBlocco(await root.JoiSFT.blocco('j680_grafo')); })().catch(e => { console.warn('grafo680', e); prep = null; }));
  /** la domanda come la vogliono le due reti */
  const entrata = (u, N) => { const x = new Float64Array(576); for (let i = 0; i < 192; i++) x[i] = u.v[i] * 14; for (let i = 0; i < 384; i++) x[192 + i] = (u.h[i] - N.mu[i]) / N.sd[i]; return x; };
  const TY = new Map(); function tipi(e) { let o = TY.get(e); if (o) return o; const G = J().G; o = []; for (const r of J().righe(e)) if (r.p === 31 || r.p === 106 || r.p === 21) for (const [, , f] of r.sp.slice(0, 6)) if (f >= 0 && (G.ko[f] & 3) === 0) o.push(r.p + ':' + G.qid[G.x[f]]); o = o.slice(0, 8).map(t => R.T[t]).filter(Boolean).slice(0, 6); if (TY.size > 5000) TY.clear(); TY.set(e, o); return o; }
  /** punteggio di ogni riga delle cose E: { righe: [{ e, k, R, i, p }], nessuna } con probabilità che sommano a 1; decidono più copie della rete, addestrate da semi diversi, e si fa la media */
  function punteggi(u, E, parole) {
    const Z = J().Z.ix, x = entrata(u, R), mx = Math.max(...E.map(y => y.s)), O = [], di = (v, p) => { const i = Z.get(p); return (i === undefined ? -9 : Math.max(-9, Math.min(0, v[i]))) / 4; }; let mA = -9, mE = -9, nessuna = 0;
    E.forEach((y, k) => {
      const q = y.dato ? [0, 0, y.n / 30, k / 7, 0, -1, 0, 0] : [y.s / 8, (y.s - mx) / 4, y.n / 30, k / 7, (y.j - y.i) / 5, y.i / Math.max(1, parole), y.r / 3, (y.j - y.i) / Math.max(1, parole)]; mE = Math.max(mE, q[0]);
      for (const r of J().righe(y.e)) { const f = [...q, di(u.A, r.p), di(u.H, r.p), di(u.B, r.p), Math.log1p(Math.min(255, r.sp.length)) / 3, r.sp.length === 1 ? 1 : 0]; mA = Math.max(mA, f[8]); O.push({ e: y.e, k, R: r, i: O.length, f, p: 0 }); }
    });
    for (const w of R.w) {
      const z = lin(w['b.weight'], w['b.bias'], lin(w['a.weight'], w['a.bias'], x).map(gelu)), T = E.map(y => { const t = new Float64Array(24); for (const i of tipi(y.e)) for (let j = 0; j < 24; j++) t[j] += w['t.weight'][i * 24 + j]; return t; }), l = new Float64Array(O.length);
      O.forEach((o, n) => { const pi = R.P[o.R.p] || 0, v = lin(w['r.weight'], w['r.bias'], [...w['p.weight'].subarray(pi * 48, pi * 48 + 48), ...T[o.k], ...o.f]).map(Math.tanh), m = v.map((a, i) => a * z[i]); let s = 0; for (const a of m) s += a; l[n] = s / 4 + lin(w['d.weight'], w['d.bias'], lin(w['c.weight'], w['c.bias'], [...m, ...v, ...o.f]).map(gelu))[0]; });
      const n0 = lin(w['n.weight'], w['n.bias'], [...z, mA, mE])[0]; let M = n0; for (const a of l) if (a > M) M = a; let S = Math.exp(n0 - M); for (const a of l) S += Math.exp(a - M); O.forEach((o, n) => { o.p += Math.exp(l[n] - M) / S / R.w.length; }); nessuna += Math.exp(n0 - M) / S / R.w.length;
    }
    return { righe: O.sort((a, b) => b.p - a.p), nessuna };
  }
  const nudo = w => w.normalize('NFD').replace(/\p{M}/gu, '');
  /** fra i valori di una riga quello che risponde: [{ f, p }] dal più probabile */
  function valori(u, r, domanda, l) {
    const G = J().G, S = root.JoiSFT, sp = r.sp.slice(0, 80), n = sp.length; if (n === 1) return [{ s: sp[0], p: 1 }]; const g = new Set(S.gettoni(domanda).map(nudo));
    const A = sp.map(([, z, f]) => { const m = r.t.slice(z).match(/^ \(([^)]*)\)/), co = m ? m[1] : '', e2 = f < 0 ? -1 : r.p < 0 ? G.sog[f] : (G.ko[f] & 3) === 0 ? G.x[f] : -1, an = (co.match(/-?\d{3,4}/) || [null])[0], w = S.gettoni(co + (e2 >= 0 ? ' ' + J().nome(e2, l) : '')).map(nudo).filter(y => y.length > 2); return [an === null ? (f >= 0 && r.p > 0 && (G.ko[f] & 3) === 2 ? G.dy[G.x[f]] : null) : +an, e2 >= 0 ? G.noto[e2] : -1, w.length ? w.filter(y => g.has(y)).length / w.length : 0]; });
    const an = A.map(a => a[0]).filter(a => a !== null).sort((a, b) => a - b), m = an.length, no = Math.max(...A.map(a => a[1])), w = V.w, q = [...lin(w['q.weight'], w['q.bias'], entrata(u, V)).map(Math.tanh), ...w['p.weight'].subarray((V.P[r.p] || 0) * 12, (V.P[r.p] || 0) * 12 + 12)], ww = lin(w['w.weight'], w['w.bias'], q);
    const z = A.map(([a, b, c], i) => { const X = new Float64Array(12); if (a !== null) { const lo = an.filter(y => y < a).length, hi = an.filter(y => y <= a).length; X[0] = lo / m; X[1] = lo === 0 ? 1 : 0; X[2] = hi === m ? 1 : 0; X[3] = Math.max(-3, Math.min(1.2, (a - 1960) / 60)); X[4] = 1; X[9] = lo === 1 ? 1 : 0; X[10] = hi === m - 1 ? 1 : 0; } X[5] = (no - b) / 30; X[6] = b / 60; X[7] = c; X[8] = i / 20; X[11] = /^ \([^)]*–\)/.test(r.t.slice(sp[i][1])) ? 1 : 0; let s = lin(w['b.weight'], w['b.bias'], lin(w['a.weight'], w['a.bias'], [...X, ...q]).map(gelu))[0]; for (let j = 0; j < 12; j++) s += ww[j] * X[j]; return s; });
    const M = Math.max(...z); let T = 0; for (const x of z) T += Math.exp(x - M); return sp.map((s, i) => ({ s, p: Math.exp(z[i] - M) / T })).sort((a, b) => b.p - a.p);
  }
  /** ciò che risponde, prima di metterlo in parole: { e, r, vv: [{ s, p }], p } dove p = probabilità che la riga scelta risponda.
   *  x: ciò che dice il filo del discorso (JoiFilo.leggi) se la domanda è di seguito: { sola, altri: [{ e, p }] }; null se si regge da sola */
  async function cerca(testo, l, x) {
    if (!R) return null; const u = await J().capisci(testo), G = J().G, S = root.JoiSFT, n = S.gettoni(testo).length, C = []; let nessuna = 0; const sola = x && x.altri ? x.sola : 1, tot = x && x.altri ? x.sola + x.altri.reduce((s, y) => s + y.p, 0) : 1;
    if (sola / tot >= CFG.altri) { const E = J().collega(testo, l).E.slice(0, CFG.cose); if (E.length) { const a = punteggi(u, E, n), w = sola / tot; for (const o of a.righe.slice(0, 6)) C.push({ ...o, p: o.p * w }); nessuna += a.nessuna * w; } }
    if (x && x.altri) for (const y of x.altri) { const w = Math.pow(y.p / tot, CFG.peso), a = punteggi(u, [{ e: y.e, s: 0, n: G.noto[y.e], r: 0, dato: true }], n); for (const o of a.righe.slice(0, 6)) C.push({ ...o, p: o.p * w, seguito: true }); nessuna += a.nessuna * w; }
    if (!C.length) return null; C.sort((a, b) => b.p - a.p); const b = C[0]; return { e: b.e, r: b.R, p: b.p, seguito: !!b.seguito, nessuna, vv: valori(u, b.R, testo, l), u, altre: C.slice(1, 4) };
  }
  /** domanda di seguito, x = JoiFilo.leggi: di che cosa si parla lo dice anche la riga che risponde («e la capitale?» non parla del pittore). Torna { x: con la cosa scelta davanti, c: la riga } */
  async function diSeguito(testo, l, x) {
    await prepara(); if (!R || !x || !x.altri || !x.altri.length) return { x, c: null }; const c = await cerca(testo, l, x), y = c && c.seguito && c.p >= CFG.cosa ? x.altri.find(z => z.e === c.e) : null; if (!y) return { x, c };
    return { x: { ...x, ...y, altri: c.p >= CFG.certa ? [y] : [y, ...x.altri.filter(z => z !== y)] }, c };
  }
  /** quanti valori dire: fino a tre tutti; se sono di più, il migliore da solo quando è chiaro, se no i tre più probabili */
  const detti = c => { const n = c.r.sp.length, v = c.vv; return n <= CFG.taglio ? v : v[0].p >= CFG.uno ? v.slice(0, 1) : v.slice(0, 3); };
  const LO = p => { const q = Math.max(.003, Math.min(.997, p)); return Math.log(q / (1 - q)); };
  /** probabilità che la riga c risponda, sapendo che cosa dicono la lettura (fl, ac) e i fatti (ff, af). Gli indizi sono quelli di strumenti/fiducia680.py, nello stesso ordine */
  function indizi(c, { fl, ff, ac, af, sa, co }) {
    const nv = c.r.sp.length, a = [...ac, 0, 0, 0], p2 = c.altre[0] ? c.altre[0].p : 0, b = x => x ? 1 : 0; return [LO(c.p), c.p, c.nessuna, b(c.seguito), nv > 1 ? Math.log(Math.max(c.vv[0].p, .01)) : 0, b(nv === 1), Math.log1p(Math.min(80, nv)), b(nv <= 3), Math.log((c.p + 1e-4) / (p2 + 1e-4)), b(fl), fl, b(a[0] === 1), fl * b(a[0] === 1), fl * b(a[0] === -1), b(a[0] !== 1 && (a[1] === 1 || a[2] === 1)), b(af === 1), ff * b(af === -1), sa, co, J().G.noto[c.e] / 57];
  }
  function fiducia(c, x) { const K = CFG.fiducia; if (!K) return c.p; let z = K.b + (K.rel[c.r.p] || 0); indizi(c, x).forEach((v, i) => { z += K.w[i] * v; }); return 1 / (1 + Math.exp(-z)); }
  const valoreDi = (c, s, l) => root.JoiRisposta.valore(s[2], c.r.p, l) || c.r.t.slice(s[0], s[1]), dette = (c, l) => detti(c).map(v => valoreDi(c, v.s, l));
  /** «chi è l'allenatore del Bayern?»: se la riga dice chi lo è ancora («Vincent Kompany (2024–)») la risposta è quella, non chi lo è stato. Le domande di addestramento sono di qualche anno fa e questo non lo possono insegnare: qui la risposta è giusta se lo è la riga (p), e la fiducia non è tarata su esempi */
  const IN_CORSO = /^ \([^)]*–\)/, attuale = c => { const a = c.vv.filter(v => IN_CORSO.test(c.r.t.slice(v.s[1]))); if (!a.length || a.length > 2 || a.length === c.vv.length) return c; const b = a.map(v => ({ ...v, p: .9 / a.length })), z = c.vv.filter(v => !a.includes(v)); return { ...c, ora: true, vv: [...b, ...z.map(v => ({ ...v, p: .1 / z.length }))] }; };
  /** chiamata da cerca659 quando fatti (ff) e lettura (a) hanno già detto la loro: { t, f, e, lista } se la riga del grafo è più credibile di tutti e due, altrimenti null */
  async function giudica({ testo, l, a, g, fatti, ff, sa, carica }) {
    const t0 = performance.now(); try {
      await prepara(); if (!R || !root.JoiRisposta) return null; const F = root.JoiFilo, u = F && F.CFG.ultimo, c0 = u && u.dopo === testo && u.grafo ? u.grafo : await cerca(testo, l, null), c = c0 && carica ? attuale(c0) : c0; if (!c) return null;
      const Sc = root.JoiScelta, d = dette(c, l), t = d.join(', '), falso = { testo: 'x, y: ' + t }, fl = a ? a.f : 0, x = { fl, ff: fatti ? ff : 0, ac: (g || []).slice(0, 3).map(y => Sc.accordo(falso, y.t)), af: fatti ? Sc.accordo(fatti, d[0]) : 0, sa, co: c.u.co || 0 }, f = c.ora ? Math.max(fiducia(c, x), .9 * c.p) : fiducia(c, x); stato.ultimo = { t, f, p: c.p }; stato.ms = performance.now() - t0;
      if (!t || f < CFG.tace || f <= Math.max(fl, fatti ? ff : 0) || fatti && x.af === 1) return null; stato.usi++; return { t, f, e: c.e, p: c.r.p, lista: d.length > 1 };      // se il fatto dice la stessa cosa, la sua frase è più completa
    } catch (e) { console.warn('grafo680', e); return null; }
  }
  const linea = () => !R ? 'si carica alla prima domanda' : `${stato.usi} risposte` + (stato.ultimo ? ` · ultima riga: «${stato.ultimo.t}» (${stato.ultimo.f.toFixed(2)})` : '');
  root.JoiGrafo = { indizi, fiducia, dette, giudica, linea, daBlocco, cerca, diSeguito, detti, prepara, punteggi, valori, CFG, stato, pronto: () => !!R };
})(typeof window !== 'undefined' ? window : globalThis);
