/* Joi 6.5.9 — confronti659.js: «chi è nato prima, A o B?». Le due cose si cercano nel grafo dei fatti (Wikidata, CC0); quale grandezza guardare, e in che verso,
 * lo sceglie un classificatore lineare imparato dalle domande umane di Mintaka (CC BY 4.0), parte di addestramento. GPL-3.0. */
(function (root) {
  'use strict';
  const J = root.JoiLettura, S = () => root.JoiSFT, NIENTE = -32768;
  const O = { it: ['o', 'oppure', 'od'], en: ['or'], es: ['o', 'u'], fr: ['ou'], de: ['oder'], nl: ['of'], pt: ['ou'] };
  const DATE = [569, 570, 577, 571, 580, 582, 585, 1619, 576, 575], NUM = [1082, 2046, 2044, 2048, 2043, 4511, 2049, 2142, 2130, 1113, 2437, 2067, 1128, 2250], CONTA = [40, 26, 166, 1411, 54, 527], INV = [161, 175, 57, 50, 179, 166, 54, 1346];
  let M = null;
  function usa(u8) {
    const n = new DataView(u8.buffer, u8.byteOffset, 4).getUint32(0, true), m = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + n))); let o = (4 + n + 7) & ~7; const f = k => { const a = new Float32Array(k); new Uint8Array(a.buffer).set(u8.subarray(o, o + 4 * k)); o = (o + 4 * k + 7) & ~7; return a; };
    M = { ...m, n: m.C.length, B: f(m.C.length), sc: f(m.C.length) }; M.W = new Int8Array(u8.slice(o, o + m.D * M.n).buffer); return M;
  }
  /** { nome: numero } di ciò che si può confrontare */
  function quantita(e) {
    const G = J.G, F = {}, per = new Map(); if (e < G.N) for (let f = G.off[e]; f < G.off[e + 1]; f++) { const p = G.rel[G.p[f]]; if (!per.has(p)) per.set(p, []); per.get(p).push(f); }
    const primo = (p, k) => (per.get(p) || []).find(f => (G.ko[f] & 3) === k); for (const p of DATE) { const f = primo(p, 2); if (f !== undefined) { const x = G.x[f], m = Math.floor(G.dm[x] / 100), g = G.dm[x] % 100; F['t' + p] = G.dy[x] * 372 + (m || 6) * 31 + (g || 15); } }
    for (const k of ['t577', 't571', 't580', 't585', 't569', 't1619', 't575']) if (k in F) { F.inizio = F[k]; break; } const a = F.t580 ?? F.t571, b = F.t582 ?? F.t576; if (a !== undefined && b !== undefined && b >= a) F.durata = b - a; if ('t569' in F && 't570' in F) F.vita = F.t570 - F.t569;
    for (const p of NUM) { const f = primo(p, 1); if (f !== undefined) F['q' + p] = G.qv[G.x[f]]; } for (const p of CONTA) if (per.has(p)) F['n' + p] = per.get(p).length;
    const an = new Date().getFullYear(), c = (per.get(39) || []).filter(f => G.a[f] > NIENTE); if (c.length) { F.mandato = Math.max(...c.map(f => (G.b[f] > NIENTE ? G.b[f] : an) - G.a[f])); F.primomandato = Math.min(...c.map(f => G.a[f])); }
    const q = new Map(), z = Math.min(G.roff[e + 1], G.roff[e] + 200000); for (let i = G.roff[e]; i < z; i++) { const p = G.rel[G.p[G.ri[i]]]; q.set(p, (q.get(p) || 0) + 1); } for (const p of INV) F['i' + p] = q.get(p) || 0; F.noto = G.noto[e]; for (const k of ['t580', 't585', 't576', 't1619', 't575']) delete F[k]; return F;
  }
  const tipi = e => { const G = J.G, o = new Set(); if (e < G.N) for (let f = G.off[e]; f < G.off[e + 1]; f++) { const p = G.rel[G.p[f]]; if ((p === 31 || p === 106) && (G.ko[f] & 3) === 0) o.add(p * 1e8 + G.x[f]); } return o; };
  /** le due cose ai lati di «o» e la domanda senza i loro nomi; null se non è un confronto */
  function estrai(testo, l) {
    const { g, E } = J.collega(testo, l, 40), o = O[l]; let A, B;
    for (let k = g.length - 1; k > 0; k--) if (o.includes(g[k])) { const a = E.filter(x => x.i <= k && k - x.j >= 0 && k - x.j <= 2), b = E.filter(x => x.i > k && x.i - k <= 3); if (a.length && b.length) { A = a; B = b; break; } } if (!A) return null;
    const T = new Map(), t = e => { if (!T.has(e)) T.set(e, tipi(e)); return T.get(e); }; let m = null;
    for (const x of A.slice(0, 6)) for (const y of B.slice(0, 6)) { if (x.e === y.e) continue; const ty = t(y.e), s = 3 * [...t(x.e)].some(z => ty.has(z)) + .5 * (x.j - x.i + y.j - y.i) + .4 * Math.log1p(x.n) + .4 * Math.log1p(y.n) - .5 * (x.r + y.r); if (!m || s > m.s) m = { s, x, y }; } if (!m) return null;
    const { x, y } = m, w = []; g.forEach((v, i) => { if (i >= x.i && i < x.j || i >= y.i && i < y.j) { if (i === x.i || i === y.i) w.push('xentx'); } else w.push(v); }); const a = quantita(x.e), b = quantita(y.e), d = {}; for (const k in a) if (k in b && a[k] !== b[k]) d[k] = Math.sign(a[k] - b[k]); return { x: x.e, y: y.e, g: w.join(' '), d, a, b };
  }
  /** { v: la cosa scelta, altra, s: quanto è netta (0–1), c: [grandezza, verso] } */
  function confronta(testo, l) {
    if (!M) return null; const r = estrai(testo, l); if (!r) return null; const f = new Set(S().caratteristiche(r.g).map(i => (i >>> 0) % M.D)), n = M.n, z = new Float64Array(n); for (const i of f) for (let k = 0, o = i * n; k < n; k++) z[k] += M.W[o + k];
    let m = -1e9; for (let k = 0; k < n; k++) { z[k] = z[k] * M.sc[k] / Math.sqrt(f.size) + M.B[k]; if (z[k] > m) m = z[k]; } let q = 0; for (let k = 0; k < n; k++) q += z[k] = Math.exp(z[k] - m); let s = 0, u = .05, c = -1; M.C.forEach(([k, v], i) => { const p = z[i] / q; if (k in r.d) { s += p * r.d[k] * v; u += p; if (c < 0 || z[i] > z[c]) c = i; } }); if (c < 0) return null; s /= u; return { v: s > 0 ? r.x : r.y, altra: s > 0 ? r.y : r.x, s: Math.abs(s), c: M.C[c], u, ...r };
  }
  root.JoiConfronti = { usa, estrai, quantita, confronta, get M() { return M; } };
})(typeof window !== 'undefined' ? window : globalThis);
