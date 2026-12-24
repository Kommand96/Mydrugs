/* Joi 6.5.9 — lettura659.js: dalla domanda ai brani da leggere, e dal lettore alla risposta. GPL-3.0.
 * 1) entità nominate (nomi di Wikidata, CC0, in sette lingue); 2) righe di scheda dal grafo dei fatti, in uno o due passi; 3) brani di Wikipedia inglese (CC BY-SA 4.0) trovati per significato;
 * 4) il lettore (Multilingual-MiniLM, MIT, addestrato in lettore/strumenti) sceglie le parole che rispondono: copia, non inventa; 5) la risposta torna nella lingua della domanda. */
(function (root) {
  'use strict';
  const LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'], td = new TextDecoder(), S = () => root.JoiSFT, NIENTE = -32768;
  const P = { ent: 7, ent2: 3, righe: 30, lungo: 600, schede: 8, totale: 40, pesoEnt: .25, pesoEnt2: .35, passo2: 1, sopraEnt: .06, giuEnt: .012, libero: 40, minusc: 1.5, maiusc: .8, servizio: 1, lung: 1.6, rango: .2, rel: .3, dentro: 2, notor: 1.3 };
  let G = null, T = null, V = null, Z = null, M = null; const N = {};
  function testa(u8) { const n = new DataView(u8.buffer, u8.byteOffset, 4).getUint32(0, true); return [JSON.parse(td.decode(u8.subarray(4, 4 + n))), (4 + n + 7) & ~7]; }
  function lettore(u8, o) { const f = (C, n) => { const a = new C(n), b = n * C.BYTES_PER_ELEMENT; new Uint8Array(a.buffer).set(u8.subarray(o, o + b)); o = (o + b + 7) & ~7; f.fine = o; return a; }; f.fine = o; return f; }
  // righe di testo tenute come byte: si leggono una alla volta, senza creare milioni di stringhe
  function Elenco(b) { let n = 1; for (let i = 0; i < b.length; i++) if (b[i] === 10) n++; const o = new Uint32Array(n + 1); let k = 1; for (let i = 0; i < b.length; i++) if (b[i] === 10) o[k++] = i + 1; o[n] = b.length + 1; return i => i < n ? td.decode(b.subarray(o[i], o[i + 1] - 1)) : ''; }
  function usaGrafo(u8) {
    const [m, o] = testa(u8), r = lettore(u8, o); G = { ...m, off: r(Uint32Array, m.N + 1), x: r(Uint32Array, m.F), qv: r(Float64Array, m.Q), qid: r(Uint32Array, m.M), dy: r(Int32Array, m.D), ni: r(Uint32Array, m.G), nn: r(Uint32Array, m.G), dm: r(Uint16Array, m.D), qu: r(Uint16Array, m.Q), a: r(Int16Array, m.F), b: r(Int16Array, m.F), p: r(Uint8Array, m.F), ko: r(Uint8Array, m.F), dp: r(Uint8Array, m.D), noto: r(Uint8Array, m.M) };
    G.st = Elenco(u8.slice(r.fine, r.fine + m.S)); const c = new Uint32Array(m.M + 1); for (let f = 0; f < m.F; f++) if ((G.ko[f] & 3) === 0) c[G.x[f] + 1]++; for (let i = 0; i < m.M; i++) c[i + 1] += c[i];
    const ri = new Uint32Array(c[m.M]), q = c.slice(); G.sog = new Uint32Array(m.F); for (let s = 0; s < m.N; s++) for (let f = G.off[s]; f < G.off[s + 1]; f++) { G.sog[f] = s; if ((G.ko[f] & 3) === 0) ri[q[G.x[f]]++] = f; } G.roff = c; G.ri = ri;
    G.anno = new Int16Array(m.N).fill(NIENTE); const pr = new Map(m.dataDi.map((p, i) => [m.rel.indexOf(p), i])), fa = new Uint8Array(m.N).fill(99); for (let f = 0; f < m.F; f++) { const k = pr.get(G.p[f]); if (k !== undefined && (G.ko[f] & 3) === 2 && k < fa[G.sog[f]]) { fa[G.sog[f]] = k; G.anno[G.sog[f]] = Math.max(-32000, Math.min(32000, G.dy[G.x[f]])); } }
    G.serv = new Uint8Array(m.M); G.qid.forEach((q, e) => { if (q === 4167410 || q === 4167836 || q === 11266439 || q === 13406463) for (let i = c[e]; i < c[e + 1]; i++) if (m.rel[G.p[ri[i]]] === 31) G.serv[G.sog[ri[i]]] = 1; });      // pagine di servizio: disambiguazioni, categorie, modelli, elenchi
    G.fu = new Set(m.fuori); G.righe = new Map(); G.byQ = null; return G;
  }
  function usaNomi(l, u8) { const [m, o] = testa(u8), r = lettore(u8, o), n = { ...m, h: r(Uint32Array, m.n), e: r(Uint32Array, m.n), c: r(Uint16Array, m.n) }; n.lab = Elenco(u8.slice(r.fine, r.fine + m.testo)); n.vu = new Set(m.vuote); N[l] = n; }
  const nfkc = s => s.normalize('NFKC'), en = i => nfkc(N.en.lab(i)), nome = (i, l) => (l !== 'en' && N[l] && N[l].lab(i)) || N.en.lab(i);
  function daQid(q) { if (!G.byQ) { G.byQ = new Map(); G.qid.forEach((x, i) => G.byQ.set(x, i)); } return G.byQ.get(q); }
  function cercaNome(t, k, h, c, dai) { let a = 0, b = t.n; while (a < b) { const m = (a + b) >> 1; if (t.h[m] < h) a = m + 1; else b = m; } for (; a < t.n && t.h[a] === h; a++) if (t.c[a] === c) dai(t.e[a] & 0x7fffffff, t.e[a] >>> 31); }
  function trovaNome(k, l, dai) {   // rango: 0 nome nella lingua, 1 altro nome, 2 nome inglese, 3 altro nome inglese
    const h = S().fnv(k) >>> 0, c = S().fnv('z|' + k) & 0xffff; if (l !== 'en') cercaNome(N[l], k, h, c, dai); cercaNome(N.en, k, h, c, (e, r) => dai(e, l === 'en' ? r : r ? 3 : N[l].lab(e) ? 2 : 0));
  }
  const apo = w => { const i = w.indexOf("'"); return i > 0 && i < 6 && i < w.length - 2 ? w.slice(i + 1) : w; }, gen = w => w.replace(/'s?$/, '');
  /** entità nominate: [{ e, i, j, r (rango), n (notorietà) }], le più plausibili prima */
  function collega(testo, l, massimo = 16) {
    const g = S().gettoni(testo).slice(0, 40), vu = N[l].vu, C = []; let mai = (testo.replace(/[’‘`´]/g, "'").match(/[\p{L}\p{N}\p{M}]+(?:'[\p{L}\p{N}\p{M}]+)*/gu) || []).slice(0, 40).map(w => /^(?:\p{L}{1,5}')?\p{Lu}/u.test(w)); if (mai.length !== g.length || !mai.some((x, i) => x && i)) mai = null;      // chi scrive qualche maiuscola le usa per i nomi: «nato» non è la NATO
    for (let n = Math.min(9, g.length); n > 0; n--) for (let i = 0; i + n <= g.length; i++) {
      const o = g.slice(i, i + n); if (o.every(w => vu.has(apo(w)) || vu.has(w)) || n === 1 && /^\d{1,3}$/.test(o[0])) continue;
      const vv = new Set([o.join(' '), [apo(o[0]), ...o.slice(1)].join(' '), [...o.slice(0, -1), gen(o[n - 1])].join(' ')]); if (n === 1) vv.add(gen(apo(o[0]))); const E = new Map(); for (const k of vv) if (k.length > 1) trovaNome(k, l, (e, r) => { if (P.servizio && G.serv[e]) return; const x = E.get(e); if (x === undefined || r < x) E.set(e, r); }); if (E.size) C.push([i, i + n, E]);
    }
    const o = new Map(); for (const [i, j, E] of C) { let m = 0; for (const e of E.keys()) m = Math.max(m, G.noto[e]); for (const [e, r] of E) { const s = P.lung * (j - i) - P.rango * r + P.notor * Math.log1p(G.noto[e]) - P.rel * Math.log1p(m), v = o.get(e); if (!v || s > v.s) o.set(e, { s, e, i, j, r, n: G.noto[e] }); } }
    const L = [...o.values()]; if (mai) for (const x of L) { const k = mai.slice(x.i, x.j).some(Boolean); if (k) { if (x.i) x.s += P.maiusc; } else if (/^\p{Lu}/u.test(nome(x.e, l))) x.s -= P.minusc; } for (const x of L) if (C.some(([a, b]) => a <= x.i && x.j <= b && b - a > x.j - x.i)) x.s -= P.dentro; L.sort((a, b) => b.s - a.s || a.e - b.e); const c = new Map(), f = []; for (const x of L) { const k = x.i * 64 + x.j, n = c.get(k) || 0; if (n < 4) { c.set(k, n + 1); f.push(x); if (f.length >= massimo) break; } } return { g, E: f };
  }
  // ---------- schede: i fatti di un'entità in brevi righe inglesi ----------
  const MESI = 'January February March April May June July August September October November December'.split(' '), noteDi = f => { let a = 0, b = G.ni.length; while (a < b) { const m = (a + b) >> 1; if (G.ni[m] < f) a = m + 1; else b = m; } return G.nn[a]; }, numEn = x => Math.abs(x) >= 1000 || Number.isInteger(x) ? Math.round(x).toLocaleString('en-US') : String(+x.toPrecision(6));
  function dataEn(i) { let y = G.dy[i]; const m = Math.floor(G.dm[i] / 100), g = G.dm[i] % 100, p = G.dp[i], bc = y < 0 ? ' BC' : ''; y = Math.abs(y); if (p >= 11 && g && m) return `${g} ${MESI[m - 1]} ${y}${bc}`; if (p === 10 && m) return `${MESI[m - 1]} ${y}${bc}`; if (p === 7) return `${Math.ceil(y / 100)}th century${bc}`; if (p === 8) return `${Math.floor(y / 10) * 10}s${bc}`; return y + bc; }
  const UNI = { '@giorni': 'days', '@anni': 'years', '@ore': 'hours', '@minuti': 'minutes', '@mesi': 'months', '@settimane': 'weeks', '@anni luce': 'light years', '@UA': 'astronomical units' }, unita = u => UNI[u] || u.replace(/^§/, '');
  function valoreEn(f) { const k = G.ko[f] & 3, x = G.x[f]; if (k === 0) return en(x); if (k === 3) return nfkc(G.st(x)); if (k === 2) return dataEn(x); const u = unita(G.unita[G.qu[x]]); return numEn(G.qv[x]) + (u ? ' ' + u : ''); }
  function coda(f) {
    const o = G.ko[f] >> 2, a = G.a[f], b = G.b[f], c = []; if (o) { const n = noteDi(f), t = o === 1 || o === 3 || o === 5 ? en(n) : nfkc(G.st(n)); if (t) c.push([, 'as ', 'as ', 'for ', 'no. ', 'of '][o] + t); }
    if (a > NIENTE || b > NIENTE) c.push(a === b ? String(a) : `${a > NIENTE ? a : ''}–${b > NIENTE ? b : ''}`); return c.length ? ' (' + c.join(', ') + ')' : '';
  }
  const CON_CODA = new Set([161, 39, 54, 166, 1411, 6, 35]), SENZA_ANNO = new Set([131, 17, 31, 47]);
  /** righe della scheda: [{ p, t, sp: [[inizio, fine, fatto]] }]; p negativo = relazione letta al contrario; fatto negativo = età calcolata */
  function righe(e) {
    let o = G.righe.get(e); if (o) return o; o = []; const per = new Map(); if (e < G.N) for (let f = G.off[e]; f < G.off[e + 1]; f++) { const p = G.rel[G.p[f]]; if (!G.fu.has(p)) { if (!per.has(p)) per.set(p, []); per.get(p).push(f); } }
    for (const [p, ff] of per) { let t = G.nomi[p] + ': '; const sp = []; for (const f of ff) { const v = valoreEn(f); if (!v) continue; if (sp.length) t += ', '; const a = t.length; t += v; sp.push([a, t.length, f]); t += coda(f); if (t.length > 480) break; } if (sp.length) o.push({ p, t, sp }); }
    if (per.has(569)) {
      const g = p => { const f = (per.get(p) || []).find(f => (G.ko[f] & 3) === 2); return f === undefined ? null : [G.dy[G.x[f]], G.dm[G.x[f]]]; }, n = g(569), m = g(570), h = new Date();
      if (n && (m || n[0] > 1905)) { const f = m || [h.getFullYear(), (h.getMonth() + 1) * 100 + h.getDate()], a = f[0] - n[0] - (f[1] < n[1] ? 1 : 0), t = m ? 'age at death: ' : 'age: '; if (a >= 0 && a < 125) o.push({ p: 9569, t: t + a, sp: [[t.length, t.length + String(a).length, -a - 1]] }); }
    }
    const r = new Map(), fine = Math.min(G.roff[e + 1], G.roff[e] + 60000); for (let i = G.roff[e]; i < fine; i++) { const f = G.ri[i], p = G.rel[G.p[f]]; if (!r.has(p)) r.set(p, []); r.get(p).push(f); }
    for (const p of [...r.keys()].sort((a, b) => a - b)) {
      if (G.fu.has(p) && p !== 131 || (p === 26 || p === 3373 || p === 451) && per.has(p) || (p === 22 || p === 25) && per.has(40) || p === 40 && (per.has(22) || per.has(25))) continue;
      let ff = r.get(p); const tot = ff.length, an = f => { const y = G.anno[G.sog[f]]; return y > NIENTE ? y : 9999; }; ff = ff.sort((a, b) => G.noto[G.sog[b]] - G.noto[G.sog[a]] || a - b).slice(0, G.lunghi[p] || 14).sort((a, b) => an(a) - an(b));
      const no = G.inv[p] || G.nomi[p] + ' of', vis = new Set(); let t = no + ': ', sp = []; const chiudi = () => { if (sp.length) o.push({ p: -p, t: t + (tot > ff.length ? ` … (${tot} in all)` : ''), sp }); };
      for (const f of ff) { const s = G.sog[f]; if (vis.has(s)) continue; const v = en(s); if (!v) continue; vis.add(s); if (t.length > 540) { chiudi(); t = no + ' (continued): '; sp = []; } if (sp.length) t += ', '; const a = t.length; t += v; sp.push([a, t.length, f]); t += (CON_CODA.has(p) ? coda(f) : '') || (G.anno[s] > NIENTE && !SENZA_ANNO.has(p) ? ` (${G.anno[s]})` : ''); } chiudi();
    }
    if (G.righe.size > 3000) G.righe.clear(); G.righe.set(e, o); return o;
  }
  const NO_PASSO = new Set([31, 17, -31, 27, 495, 106, 30, 641, 136, 407, 364, 21]);
  function schede(E, Q) {
    const z = []; let k = 0; const di = (v, p) => { const i = Z.ix.get(p); return i === undefined ? -9 : v[i]; };
    E.slice(0, P.ent).forEach((x, r) => { const t = en(x.e); if (t) for (const R of righe(x.e)) z.push({ s: di(Q.A, R.p) - P.pesoEnt * r, k: k++, c: x.e + '', t, R, e: x.e }); });
    E.slice(0, P.ent2).forEach((x, r) => {
      const t = en(x.e), vis = new Set(); if (!t) return;
      for (const R of righe(x.e).slice().sort((a, b) => di(Q.H, b.p) - di(Q.H, a.p)).slice(0, 5)) {
        const h = di(Q.H, R.p); if (R.sp.length > 3 || NO_PASSO.has(R.p) || h < -4.5) continue;
        for (const [, , f] of R.sp) { if (f < 0 || R.p > 0 && (G.ko[f] & 3) !== 0) continue; const e2 = R.p < 0 ? G.sog[f] : G.x[f]; if (e2 === x.e || vis.has(e2)) continue; vis.add(e2); const t2 = en(e2); if (!t2) continue; const ti = `${t2} (${R.t.slice(0, R.t.indexOf(':'))}, ${t})`; for (const R2 of righe(e2)) z.push({ s: h + di(Q.B, R2.p) - P.pesoEnt2 * r - P.passo2, k: k++, c: x.e + '>' + e2, t: ti, R: R2, e: e2, da: x.e }); }
      }
    });
    z.sort((a, b) => b.s - a.s || a.k - b.k); const o = new Map(), f = [];
    for (const x of z.slice(0, P.righe)) { let g = o.get(x.c); if (!g || g.b.length + x.R.t.length + 2 > P.lungo) { if (f.length >= P.schede) continue; g = { tipo: 'scheda', t: x.t, b: '', sp: [], s: x.s, e: x.e, da: x.da }; o.set(x.c, g); f.push(g); } const a = g.b.length + (g.b ? 2 : 0); g.b += (g.b ? '. ' : '') + x.R.t; for (const [i, j, y] of x.R.sp) g.sp.push([a + i, a + j, y, x.R.p]); }
    return f;
  }
  // ---------- brani di Wikipedia: vettori compressi (PQ) e testi in blocchi ----------
  function usaVettori(u8) { const [m, o] = testa(u8), r = lettore(u8, o); V = { ...m, C: r(Float32Array, m.K * m.dim), ini: r(Uint32Array, m.A + 1), ent: r(Uint32Array, m.A), blo: r(Uint32Array, m.B + 1), pos: r(Float64Array, m.B + 1), cod: r(Uint8Array, m.n * m.S) }; V.voce = new Map(); V.ent.forEach((e, i) => V.voce.set(e, i)); V.art = new Uint32Array(m.n); for (let i = 0; i < m.A; i++) V.art.fill(i, V.ini[i], V.ini[i + 1]); V.mem = new Map(); return V; }
  function tavola(q) { const s = V.dim / V.S, t = new Float32Array(V.S * V.K); for (let j = 0; j < V.S; j++) for (let k = 0; k < V.K; k++) { let x = 0; for (let d = 0; d < s; d++) x += q[j * s + d] * V.C[k * V.dim + j * s + d]; t[j * V.K + k] = x; } return t; }
  function brani(qv, E) {
    const t = tavola(qv), n = V.S, K = V.K, c = V.cod, pu = i => { let x = 0; for (let j = 0, o = i * n; j < n; j++) x += t[j * K + c[o + j]]; return x; }, o = new Map();
    E.forEach((x, r) => { const a = V.voce.get(x.e); if (a !== undefined) for (let i = V.ini[a]; i < V.ini[a + 1]; i++) if (!o.has(i)) { const s = pu(i); o.set(i, { i, s: s + P.sopraEnt - P.giuEnt * Math.min(r, 8), c: s, r }); } });
    if (P.libero) {   // i migliori fra tutti
      const m = P.libero, hs = new Float32Array(m).fill(-9), hi = new Int32Array(m); let min = -9; for (let i = 0, p = 0; i < V.n; i++, p += n) { let x = 0; for (let j = 0; j < n; j += 4) x += t[j * K + c[p + j]] + t[(j + 1) * K + c[p + j + 1]] + t[(j + 2) * K + c[p + j + 2]] + t[(j + 3) * K + c[p + j + 3]]; if (x > min) { let k = m - 1; while (k > 0 && hs[k - 1] < x) { hs[k] = hs[k - 1]; hi[k] = hi[k - 1]; k--; } hs[k] = x; hi[k] = i; min = hs[m - 1]; } }
      for (let k = 0; k < m; k++) if (hs[k] > -9 && !o.has(hi[k])) o.set(hi[k], { i: hi[k], s: hs[k], c: hs[k], r: -1 });
    }
    return [...o.values()].sort((a, b) => b.s - a.s || a.i - b.i);
  }
  /** testo di un brano: { t: titolo, b: brano } */
  async function testo(i) {
    const a = V.art[i]; let x = 0, y = V.B; while (x < y) { const m = (x + y + 1) >> 1; if (V.blo[m] <= a) x = m; else y = m - 1; }
    if (!V.mem.has(x)) { if (V.mem.size > 60) V.mem.delete(V.mem.keys().next().value); V.mem.set(x, T.leggi(V.pos[x], V.pos[x + 1]).then(u => new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text()).then(s => s.split('\u0001'))); }
    const r = (await V.mem.get(x))[a - V.blo[x]].split('\n'); return { t: r[0], b: r[1 + i - V.ini[a]] };
  }
  // ---------- teste delle relazioni ----------
  function usaTeste(u8) { const [m, o] = testa(u8), r = lettore(u8, o); Z = { ...m, mu: r(Float32Array, m.d), sd: r(Float32Array, m.d), w1: r(Float32Array, m.h * m.d), b1: r(Float32Array, m.h), w2: r(Float32Array, 3 * m.n * m.h), b2: r(Float32Array, 3 * m.n) }; Z.ix = new Map(m.rel.map((p, i) => [p, i])); }
  const erf = x => { const a = Math.abs(x), t = 1 / (1 + .3275911 * a); return Math.sign(x) * (1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - .284496736) * t + .254829592) * t * Math.exp(-a * a)); };
  function relazioni(h) {
    const x = new Float32Array(Z.d), y = new Float32Array(Z.h), n = Z.n, o = []; for (let i = 0; i < Z.d; i++) x[i] = (h[i] - Z.mu[i]) / Z.sd[i]; for (let j = 0; j < Z.h; j++) { let s = Z.b1[j]; for (let i = 0; i < Z.d; i++) s += Z.w1[j * Z.d + i] * x[i]; y[j] = s * .5 * (1 + erf(s / Math.SQRT2)); }
    for (let t = 0; t < 3; t++) { const v = new Float32Array(n); let m = -1e9; for (let k = 0; k < n; k++) { let s = Z.b2[t * n + k]; for (let j = 0, w = (t * n + k) * Z.h; j < Z.h; j++) s += Z.w2[w + j] * y[j]; v[k] = s; if (s > m) m = s; } let q = 0; for (let k = 0; k < n; k++) q += Math.exp(v[k] - m); q = Math.log(q) + m; for (let k = 0; k < n; k++) v[k] -= q; o.push(v); } return { A: o[0], H: o[1], B: o[2] };
  }
  /** probabilità che sia una domanda di conoscenza e non una chiacchiera (strumenti/cancello.py), e che voglia una spiegazione e non un fatto corto (strumenti/spiegazione.py) */
  let CA = null, SP = null, CO = null; const riga = (c, h, senza) => { if (!c) return senza; let z = c.b; for (let i = 0; i < c.w.length; i++) z += c.w[i] * h[i]; return 1 / (1 + Math.exp(-z)); };
  /** domanda -> vettore di ricerca, relazioni probabili, probabilità che chieda una conoscenza (sa), una spiegazione (sp), una cosa che richiede due passaggi (co: strumenti/composta.py) */
  async function capisci(testo) {
    const ids = [0, ...root.JoiGettoni.dividi(nfkc(testo), 40).ids, 2], [r] = await M.corri('trovatore', [ids], true), v = r.slice(0, V.dim), h = r.subarray(r.length - Z.d); let n = 0; for (const x of v) n += x * x; n = Math.sqrt(n); for (let i = 0; i < v.length; i++) v[i] /= n; return { v, h: h.slice(), sa: riga(CA, h, 1), sp: riga(SP, h, 0), co: riga(CO, h, 0), ...relazioni(h) };
  }
  /** tutto ciò che il lettore leggerà */
  async function prepara(domanda, l) {
    const { g, E } = collega(domanda, l), Q = await capisci(domanda), f = schede(E, Q), b = brani(Q.v, E).slice(0, P.totale - f.length); await Promise.all(b.map(async x => { const a = V.art[x.i]; Object.assign(x, await testo(x.i), { tipo: 'brano', e: V.ent[a] }); })); return { g, E, Q, pp: [...f, ...b] };
  }
  const usa = { grafo: usaGrafo, nomi: usaNomi, vettori: usaVettori, teste: usaTeste, testi: t => { T = t; }, motore: m => { M = m; }, cancello: c => { CA = c; }, spiegazione: c => { SP = c; }, composta: c => { CO = c; } };
  /** è una carica («capo di gabinetto della Casa Bianca»), cioè qualcosa che le persone ricoprono? */
  const carica = e => righe(e).some(R => R.p === 1308 || R.p === -39);
  root.JoiLettura = { carica, P, usa, testa, lettore, collega, righe, schede, brani, testo, capisci, prepara, relazioni, nome, en, daQid, trovaNome, nfkc, dataEn, get G() { return G; }, get V() { return V; }, get Z() { return Z; }, get M() { return M; }, N, LINGUE };
})(typeof window !== 'undefined' ? window : globalThis);
