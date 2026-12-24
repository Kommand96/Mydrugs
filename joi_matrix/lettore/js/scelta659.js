/* Joi 6.5.9 — scelta659.js: fra le risposte possibili trovate dal lettore sceglie la più credibile e dice quanto è probabile che sia giusta. GPL-3.0.
 * Indizi: ciò che il lettore ha letto, il tipo di cosa chiesta dalla domanda (persona, città, film, anno…), i legami nel grafo dei fatti fra la risposta e le cose nominate, i confronti calcolati.
 * Una piccola rete (addestrata in strumenti/scelta.py su domande di validazione) li pesa. */
(function (root) {
  'use strict';
  const J = root.JoiLettura, R = root.JoiRisposta, S = () => root.JoiSFT; let Y = null, W = null; const QUANTE = 10, VAL = { '@numero': -1, '@data': -2, '@quantità': -3, '@frase': -4 };
  function usaTipi(u8) { const [m, o] = J.testa(u8), r = J.lettore(u8, o); Y = { ...m, mu: r(Float32Array, m.d), sd: r(Float32Array, m.d), w1: r(Float32Array, m.h * m.d), b1: r(Float32Array, m.h), w2: r(Float32Array, m.n * m.h), b2: r(Float32Array, m.n) }; Y.ix = new Map(m.rel.map((p, i) => [p, i])); }
  const erf = x => { const a = Math.abs(x), t = 1 / (1 + .3275911 * a); return Math.sign(x) * (1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - .284496736) * t + .254829592) * t * Math.exp(-a * a)); }, gelu = s => s * .5 * (1 + erf(s / Math.SQRT2));
  /** domanda -> quanto è plausibile ogni tipo di risposta */
  function tipi(h) { const y = new Float32Array(Y.h), v = new Float32Array(Y.n); for (let j = 0; j < Y.h; j++) { let s = Y.b1[j]; for (let i = 0; i < Y.d; i++) s += Y.w1[j * Y.d + i] * (h[i] - Y.mu[i]) / Y.sd[i]; y[j] = gelu(s); } for (let k = 0; k < Y.n; k++) { let s = Y.b2[k]; for (let j = 0; j < Y.h; j++) s += Y.w2[k * Y.h + j] * y[j]; v[k] = s; } return v; }
  const nk = v => 'n' + +v.toPrecision(4), MOLTI = 4000;
  /** legami diretti: cosa -> quanto la relazione che la unisce a un'entità della domanda è quella chiesta */
  function diretti(E, Q) {
    const G = J.G, Z = J.Z, o = new Map(), di = p => { const i = Z.ix.get(p); return i === undefined ? -9 : Math.max(-9, Q.A[i]); }, mai = (k, s) => { const x = o.get(k); if (x === undefined || s > x) o.set(k, s); };
    E.slice(0, 7).forEach(({ e }, r) => {
      const giu = .15 * r; if (e < G.N) for (let f = G.off[e]; f < G.off[e + 1]; f++) { const s = di(G.rel[G.p[f]]) - giu, k = G.ko[f] & 3, x = G.x[f]; if (k === 0) mai('e' + x, s); else if (k === 1) mai(nk(G.qv[x]), s); else if (k === 2) { mai('n' + G.dy[x], s); mai('a' + G.dy[x], s); } }
      for (let i = G.roff[e], z = Math.min(G.roff[e + 1], i + MOLTI * 10); i < z; i++) { const f = G.ri[i]; mai('e' + G.sog[f], di(-G.rel[G.p[f]]) - giu); }
    }); return o;
  }
  /** legami in due passi: entità della domanda -> qualcosa -> risposta */
  function vicinato(E, Q) {
    const G = J.G, Z = J.Z, o = new Map(), di = p => { const i = Z.ix.get(p); return i === undefined ? -9 : Q.H[i]; }; E.slice(0, 3).forEach(({ e }, r) => { const mai = (k, s) => { if (s < -5) return; const x = o.get(k); if (x === undefined || s > x) o.set(k, s); }; if (e < G.N) for (let f = G.off[e]; f < G.off[e + 1]; f++) if ((G.ko[f] & 3) === 0) mai(G.x[f], di(G.rel[G.p[f]]) - .2 * r); for (let i = G.roff[e], z = Math.min(G.roff[e + 1], i + MOLTI); i < z; i++) { const f = G.ri[i]; mai(G.sog[f], di(-G.rel[G.p[f]]) - .2 * r); } }); return o;
  }
  function due(e, vic, Q) {
    const G = J.G, Z = J.Z, di = p => { const i = Z.ix.get(p); return i === undefined ? -9 : Q.B[i]; }; let m = -12; if (!vic.size) return m;
    if (e < G.N) for (let f = G.off[e]; f < G.off[e + 1]; f++) if ((G.ko[f] & 3) === 0) { const v = vic.get(G.x[f]); if (v !== undefined) m = Math.max(m, v + di(-G.rel[G.p[f]])); } for (let i = G.roff[e], z = Math.min(G.roff[e + 1], i + MOLTI); i < z; i++) { const f = G.ri[i], v = vic.get(G.sog[f]); if (v !== undefined) m = Math.max(m, v + di(G.rel[G.p[f]])); } return m;
  }
  function tipoDi(e) { const G = J.G, o = []; if (e < G.N) for (let f = G.off[e]; f < G.off[e + 1]; f++) if ((G.ko[f] & 3) === 0) { const p = G.rel[G.p[f]]; if (p === 31 || p === 106) { const i = Y.ix.get(G.qid[G.x[f]]); if (i !== undefined) o.push(i); } } return o; }
  const NOMI = ['prob', 'stacco', 'campata', 'brano', 'quanti', 'scheda', 'schede', 'brani', 'coseno', 'libero', 'fatto', 'lung', 'diretto', 'due', 'tipo', 'entità', 'numero', 'data', 'nella domanda', 'noto', 'incerti', 'confronto', 'nominata', 'tipo forte', 'posto', 'prob piccolo', 'stacco piccolo', 'campata piccolo', 'brano piccolo', 'quanti piccolo', 'dal grande', 'fatti', 'forza fatti'];
  /** il valore detto dal modulo dei fatti della 6.5.8 («Tizio, nascita: 3 maggio 1950.» -> « 3 maggio 1950 »), da confrontare con le risposte del lettore */
  const detto = f => { if (!f || !f.testo) return null; const i = f.testo.indexOf(': '), j = f.testo.indexOf(', '); return ' ' + R.norma(f.testo.slice(i >= 0 ? i + 2 : j >= 0 ? j + 2 : 0)) + ' '; }, accordo = (f, t) => { const d = detto(f), n = R.norma(t); return d === null ? 0 : n && d.includes(' ' + n + ' ') ? 1 : -1; };
  /** indizi di ogni risposta possibile */
  function indizi(g, x, domanda, l, conf, fatti) {
    const T = tipi(x.Q.h), dir = diretti(x.E, x.Q), vic = vicinato(x.E, x.Q), pp = x.pp, dq = new Set(S().gettoni(domanda).flatMap(w => [w, w.replace(/^.{1,5}'(?=..)/, '')])), pos = new Map(x.E.map((y, i) => [y.e, i])); let mT = -99; for (const v of T) if (v > mT) mT = v; const inc = g.reduce((s, y) => s - (y.prob > 0 ? y.prob * Math.log(y.prob) : 0), 0), c = [];
    g.slice(0, QUANTE).forEach((y, i) => {
      const p = pp[y.m.p], sch = p.tipo === 'scheda', e = y.e, num = y.n !== undefined || /^n[-\d]/.test(y.ch), dat = y.y !== undefined || /\b\d{4}\b/.test(y.t) && e === undefined && !num, t = e !== undefined ? tipoDi(e) : (num ? [Y.ix.get(VAL['@numero']), Y.ix.get(VAL['@quantità']), ...(/^\d{4}$/.test(y.t) ? [Y.ix.get(VAL['@data'])] : [])] : dat ? [Y.ix.get(VAL['@data'])] : [Y.ix.get(VAL['@frase'])]); let tt = -6; for (const k of t) if (k !== undefined) tt = Math.max(tt, T[k] - mT);
      let ns = 0; for (const k of y.pp) if (pp[k].tipo === 'scheda') ns++; const w = S().gettoni(y.t); let altro = 0, altro1 = 0; for (let k = 0; k < g.length; k++) if (k !== i) { altro = Math.max(altro, g[k].prob); altro1 = Math.max(altro1, g[k].prob1); }
      c.push([Math.log(y.prob + 1e-5), Math.log((y.prob + 1e-4) / (altro + 1e-4)), y.m.s, y.m.h, Math.log(y.pp.size), sch ? 1 : 0, Math.log1p(ns), Math.log1p(y.pp.size - ns), sch ? .5 : p.c || 0, !sch && p.r < 0 ? 1 : 0, sch ? Math.max(-10, p.s) : -5, Math.log(y.en.length), Math.max(-9, dir.get(y.y !== undefined ? 'a' + y.y : y.ch) ?? -9), e === undefined ? -12 : Math.max(-12, due(e, vic, x.Q)), Math.max(-8, tt), e !== undefined ? 1 : 0, num ? 1 : 0, dat ? 1 : 0, w.length && w.every(z => dq.has(z)) ? 1 : 0, e !== undefined ? Math.log1p(J.G.noto[e]) : 0, inc, !conf || e === undefined ? 0 : conf.v === e ? 1 + Math.abs(conf.s) : conf.altra === e ? -1 - Math.abs(conf.s) : 0, e !== undefined && pos.has(e) ? 1 : 0, mT, i, Math.log(y.prob1 + 1e-5), Math.log((y.prob1 + 1e-4) / (altro1 + 1e-4)), y.m1 ? y.m1.s : -5, y.m1 ? y.m1.h : -5, y.pp1 ? Math.log(y.pp1.size) : -1, y.sg, accordo(fatti, y.t), accordo(fatti, y.t) * (fatti ? fatti.s : 0)]);
    }); return c;
  }
  const usaPesi = w => { W = w; }, rete = v => { let o = 0; if (!W) return NaN; for (const N of W.reti) { let s = N.b2; for (let j = 0; j < N.b1.length; j++) { let a = N.b1[j]; for (let i = 0; i < v.length; i++) a += N.w1[j][i] * (Math.max(-6, Math.min(6, (v[i] - W.mu[i]) / W.sd[i]))); s += N.w2[j] * Math.tanh(a); } o += s; } o /= W.reti.length; return 1 / (1 + Math.exp(-(W.a * o + W.c))); };
  /** domanda preparata + risposte unite -> le stesse risposte in ordine di fiducia, ognuna con f = probabilità che sia giusta */
  function scegli(g, x, domanda, l, conf, fatti) { const V = indizi(g, x, domanda, l, conf, fatti), o = V.map((v, i) => ({ ...g[i], v, f: rete(v) })); return o.sort((a, b) => b.f - a.f); }
  /** quanto fidarsi del modulo dei fatti: i suoi indizi, ciò che dice la lettura e se a confermarlo o a smentirlo è un brano di Wikipedia (le schede sono ancora Wikidata: non sono una conferma).
   *  gg: risposte della lettura { t, f, nb = brani a sostegno }; co: quanto la domanda è in due passi; piu: un nome più lungo contiene quello trovato. Pesi da strumenti/fiducia_fatti2.py */
  // «how high is Mont Blanc?» → «65»: un numero senza unità non è un'altezza, quindi non smentisce i 4.806 m e non gli passa davanti
  const MISURA = /\d[\s\u00a0\u202f]?(?:mm|cm|m|km|m²|km²|ha|g|kg|t|°C|K)\.?$/u, nudo = (u, t) => MISURA.test(u.testo || '') && /^\D{0,3}\d[\d.,\s]*$/u.test(t);
  const indiziFatto = (u, g0, co, piu) => { const gg = g0.filter(x => !nudo(u, x.t)), ac = gg.map(x => accordo(u, x.t)), c = gg.length ? ac[0] : 0, f = gg.length ? gg[0].f : 0, vicina = c < 0 && ac.slice(0, 3).includes(1) ? .5 : 0, brani = si => gg.reduce((m, x, i) => x.nb && (ac[i] === 1) === si ? Math.max(m, x.f) : m, 0); return [Math.log(u.prob + 1e-3), Math.log1p(u.con), u.no / 57, u.alias, u.j ? 1 : 0, u.ign ? 1 : 0, c > 0 ? 1 : vicina, c < 0 && !vicina ? 1 : 0, c < 0 ? f : 0, c > 0 ? f : 0, co || 0, piu ? 1 : 0, brani(true), brani(false), u.omo || 0]; };
  /** popolazione, stagioni, presidenti: i brani sono di qualche anno fa e danno un altro numero, quindi non confermano e non smentiscono. Lo stesso per i valori da tabella (simbolo chimico, temperatura di fusione), che i brani non dicono.
   *  Qui il fatto è credibile se la domanda si capisce tutta e il nome non è ambiguo: riletti a mano, 29 su 29 sulle domande di sviluppo che cambiano nel tempo */
  const DATATI = new Set(['eta', 'popolazione', 'capo_stato', 'capo_governo', 'stagioni', 'episodi', 'moneta', 'simbolo', 'atomico', 'formula', 'fusione', 'ebollizione', 'densita']), CHIARO = .9;
  const chiaro = (u, co, piu) => DATATI.has(u.intento) && u.prob >= .9 && !u.ign && !piu && u.omo < .6 && co < .2;
  function fiduciaFatto(u, gg, co, piu) { const K = W && W.fatti; if (!K) return null; let z = K.b; indiziFatto(u, gg, co, piu).forEach((x, i) => { z += K.w[i] * x; }); z += K.tipi && K.tipi[u.intento] || 0; const f = 1 / (1 + Math.exp(-z)); return chiaro(u, co, piu) ? Math.max(f, CHIARO) : f; }
  /** le risposte della lettura come le vuole indiziFatto */
  const sostegni = r => r ? r.g.slice(0, 8).map(y => { let nb = 0; for (const p of y.pp) if (r.pp[p].tipo !== 'scheda') nb++; return { t: y.t, f: y.f, nb }; }) : [];
  /** quante cose dice un fatto: «Tizio, interpreti: A, B, C.» -> 3. Un elenco di tre o più non è mai una risposta sicura: chi chiede «chi interpreta la madre?» ne vuole una sola */
  const quante = t => { const m = t.match(/^.*?, [^,:]{2,45}?\s?: (.+)$/s); return (m ? m[1] : t).replace(/\([^)]*\)/g, '').replace(/(\d{1,2}), (\d{3,4})\b/g, '$1 $2').split(/,\s+/).filter(x => x.trim()).length; }, ELENCO = 3;
  /** una risposta si dice sicura sopra la soglia, se non è un elenco */
  const sicura = (f, soglia, testo, tipo) => f >= soglia && !(tipo === 'fatto' && quante(testo) >= ELENCO);
  root.JoiScelta = { nudo, chiaro, DATATI, quante, ELENCO, sicura, sostegni, indiziFatto, fiduciaFatto, usaTipi, usaPesi, tipi, indizi, scegli, rete, accordo, NOMI, QUANTE, get K() { return W; } };
})(typeof window !== 'undefined' ? window : globalThis);
