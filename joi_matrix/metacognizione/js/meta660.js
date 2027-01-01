/* Joi 6.6 — meta660.js: la metacognizione. I componenti che trovano una risposta dicono ognuno quanto ci credono; MAC (js/mac2.js, usato così com'è) li confronta, corregge chi si crede troppo o troppo poco,
 * sposta la fiducia verso chi sbaglia meno in quel genere di domande e impara quando chi parla con Joi le dice se ha ragione. GPL-3.0.
 * Non cambia la risposta trovata: cambia quanto Joi ci crede, e quindi se la dice come sicura, incerta, probabile, o se dice «non lo so»; e se credere ai dati di Wikidata o alla lettura quando dicono cose diverse.
 * Parte con l'esperienza di domande vere con risposta nota (blocco j660_esperienza, strumenti/esperienza660.js). Di chi parla con Joi si conservano solo numeri (stime, genere della domanda, giusto o sbagliato), mai le parole.
 * Le regole di crisi e sulla salute vengono prima e non passano di qui. */
(function (root) {
  'use strict';
  const MAC = root.JoiMAC.MutualAdaptiveCalibrationV2, AGENTI = ['scelta', 'lettoreGrande', 'lettorePiccolo', 'brani', 'campata', 'trovatore', 'grafo', 'tipo', 'fatti'], GENERI = ['persona', 'luogo', 'opera', 'numero', 'data', 'altro', 'fatto', 'dato'], LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'];
  // opzioni di MAC scelte sulla validazione (PROTOCOLLO.md). Memoria lunga perché l'esperienza è ferma; contesto per genere di domanda e per chi dà l'esito, così ciò che dice la persona pesa subito, ma solo sul genere di cui parla
  const OPZIONI = { contextFeatures: ['genere', 'chi'], windowSize: 6000, calibrationWindow: 6000, contextWindow: 1500, recencyHalfLife: 4000, peerTemperature: .01, peerInfluence: 1, maxPeerInfluence: 1, minContextSamples: 10, minContextMetaSamples: 10, minContextWeightSamples: 10 }, FERMO = 5, TETTO = .85, MAX_DIARIO = 400;
  class Motore extends MAC { observe(t, y) { this.zitto = true; try { return super.observe(t, y); } finally { this.zitto = false; } } getReport() { return this.zitto ? null : super.getReport(); } }      // il resoconto si calcola solo quando serve
  const sg = x => 1 / (1 + Math.exp(-x)), c01 = x => Math.max(0, Math.min(1, x)), lo = p => { const q = Math.max(.005, Math.min(.995, p)); return Math.log(q / (1 - q)); };
  // ---------- che genere di cosa si chiede: dalla testa che riconosce i tipi, quindi uguale in tutte le lingue ----------
  const TIPI = { persona: [5, 215380], luogo: [6256, 3624078, 515, 1549591, 1093829, 35657, 8502, 4022, 5107, 23442, 82794, 9430, 23397], opera: [11424, 7725634, 482994, 134556, 7889, 5398426, 105543609, 47461344], numero: [-1, -3], data: [-2], altro: [17156793, 13393265, 13027888, 476028, 4498974, -4] };
  let ix = null; function genere(T, rel) { if (!ix || ix.rel !== rel) { ix = { rel, v: Object.entries(TIPI).map(([k, q]) => [k, q.map(x => rel.indexOf(x)).filter(i => i >= 0)]) }; } let m = -Infinity, o = 'altro'; for (const [k, v] of ix.v) for (const i of v) if (T[i] > m) { m = T[i]; o = k; } return o; }
  // ---------- quanto ci crede ogni componente ----------
  /** y: una risposta della lettura con i suoi indizi (v, nell'ordine di JoiScelta.NOMI); ff: fiducia del fatto di Wikidata, se c'è; ac: 1 il fatto dice la stessa cosa, −1 un'altra */
  function stime(y, ff, ac) {
    const v = y.v, o = { scelta: y.f, lettoreGrande: c01(Math.exp(v[0])), lettorePiccolo: c01(Math.exp(v[25])), brani: sg(v[3]), campata: sg((v[2] - 10) / 2), tipo: c01(Math.exp(v[14])) }; if (!v[5]) o.trovatore = c01(v[8]); if (v[15]) o.grafo = sg(Math.max(v[12], v[13]) + 3); if (ff !== null && ff !== undefined && ac) o.fatti = ac > 0 ? ff : (1 - ff) * .5; return pulite(o);
  }
  /** il fatto di Wikidata: ci crede il modulo dei fatti; i lettori ci credono se hanno trovato la stessa cosa (y), o per niente se hanno trovato altro (altra: fiducia della loro risposta) */
  function stimeFatto(ff, y, altra) { const o = { fatti: ff }; if (y) { o.scelta = y.f; o.lettoreGrande = c01(y.prob); if (y.prob1 !== undefined) o.lettorePiccolo = c01(y.prob1); } else if (altra !== null && altra !== undefined) { o.scelta = (1 - altra) * .2; o.lettoreGrande = 0; } return pulite(o); }
  const pulite = o => { const r = {}; for (const a of AGENTI) if (Number.isFinite(o[a])) r[a] = Math.round(c01(o[a]) * 65535) / 65535; return r; };
  // ---------- l'esperienza in poco spazio: una riga per domanda, tutto il resto dello stato di MAC si ricostruisce ----------
  const VUOTO = 65535, q16 = x => Math.min(65534, Math.round(c01(x) * 65534)), d16 = n => n / 65534;
  function stringi(m, prove) {
    const H = m.history, n = H.length, A = AGENTI.length, C = [...new Set(H.map(h => h.contextKey))], t = JSON.stringify({ v: 1, n, da: H[0].step, step: m.step, contesti: C, prove, agenti: AGENTI, tagli: AGENTI.map(a => { const g = m.agents.get(a); return [g.samples[0].step, g.lossHistory[0].step, g.driftEvents]; }), meta: m.metaSamples[0].step, reset: m.driftResetStep, derive: m.driftEvents }), te = new TextEncoder().encode(t), p = te.length + 4 + 3 & ~3, u = new Uint8Array(p + n * 2 + n * (4 + 2 * A) * 2), d = new DataView(u.buffer); d.setUint32(0, te.length, true); u.set(te, 4); let o = p;
    for (const h of H) { u[o++] = h.y; u[o++] = C.indexOf(h.contextKey); } const R = AGENTI.map(a => new Map(m.agents.get(a).rawHistory.map(r => [r.step, r]))); const w = x => { d.setUint16(o, x, true); o += 2; }; for (const k of ['final', 'baseline', 'graph', 'meta']) for (const h of H) w(q16(h[k])); for (const M of R) { for (const h of H) { const r = M.get(h.step); w(r ? q16(r.rawP) : VUOTO); } for (const h of H) { const r = M.get(h.step); w(r ? q16(r.calibratedP) : VUOTO); } } return u;
  }
  function allarga(u) {
    const d = new DataView(u.buffer, u.byteOffset, u.length), k = d.getUint32(0, true), t = JSON.parse(new TextDecoder().decode(u.subarray(4, 4 + k))), n = t.n; let o = k + 4 + 3 & ~3; const Y = [], K = []; for (let i = 0; i < n; i++) { Y.push(u[o++]); K.push(t.contesti[u[o++]]); } const col = () => { const c = new Array(n); for (let i = 0; i < n; i++, o += 2) { const x = d.getUint16(o, true); c[i] = x === VUOTO ? null : d16(x); } return c; }, F = col(), B = col(), G = col(), M = col();
    const m = new Motore(OPZIONI), O = m.options, coda = (L, z) => L.length > z ? L.slice(-z) : L, per = (L, z) => { const r = new Map(); for (const [c, x] of L) r.has(c) ? r.get(c).push(x) : r.set(c, [x]); for (const [c, v] of r) r.set(c, coda(v, z)); return r; }; m.step = t.step;
    t.agenti.forEach((id, j) => { m.addAgent(id); const a = m.agents.get(id), raw = col(), cal = col(), S = [], L = []; for (let i = 0; i < n; i++) if (raw[i] !== null) { const step = t.da + i, y = Y[i], c = K[i]; if (step >= t.tagli[j][0]) S.push([c, { x: raw[i], y, w: 1, step }]); if (step >= t.tagli[j][1]) L.push([c, { loss: (cal[i] - y) ** 2, step }]); a.rawHistory.push({ rawP: raw[i], calibratedP: cal[i], y, step, contextKey: c }); } a.samples = coda(S.map(x => x[1]), O.calibrationWindow); a.contextSamples = per(S, O.contextWindow); a.lossHistory = coda(L.map(x => x[1]), O.windowSize); a.contextLoss = per(L, O.contextWindow); a.driftEvents = t.tagli[j][2]; a.model = m._fit(a.samples, O.minCalibrationSamples); });
    for (let i = 0; i < n; i++) m.history.push({ step: t.da + i, y: Y[i], final: F[i], baseline: B[i], graph: G[i], meta: M[i], contextKey: K[i], finalLoss: (F[i] - Y[i]) ** 2, baselineLoss: (B[i] - Y[i]) ** 2 });
    const S = m.history.filter(h => h.step >= t.meta).map(h => [h.contextKey, { x: h.graph, y: h.y, w: 1, step: h.step }]); m.metaSamples = coda(S.map(x => x[1]), O.calibrationWindow); m.contextMeta = per(S, O.contextWindow); m.driftResetStep = t.reset; m.driftEvents = t.derive; m._gia = t.prove; refit(m); return m;
  }
  const refit = m => { const S = m._weightedMetaSamples(); m.metaModel = root.JoiMAC.fitIsotonic(S, m.options.minMetaSamples); };
  // ---------- giudicare ----------
  const chiave = g => JSON.stringify({ genere: g, chi: 'utente' }), personali = (m, g) => (m.contextMeta.get(chiave(g)) || []).length;
  /** quanto pesa ciò che MAC ha imparato dalla persona, in un genere di domande: niente se le previsioni fatte così sono state peggiori della base, sempre di più se sono state migliori.
   *  gara: di quanto (in log-verosimiglianza) il modello personale ha previsto meglio della base, prima di vedere ogni esito; si parte credendo alla base 4 a 1 */
  const quanto = (m, g, n) => n / (n + FERMO) / (1 + 4 * Math.exp(-((m._gara || {})[g] || 0)));
  function impara(m, x, y) { const l = p => Math.log(Math.max(.02, y ? p : 1 - p)); m._gara ||= {}; m._gara[x.genere] = Math.max(-3, Math.min(8, (m._gara[x.genere] || 0) + (x.n ? l(x.mia) - l(x.base) : 0))); m.observe(x.token, y); }
  /** stime dei componenti -> probabilità che la risposta sia giusta.
   *  base: una copia di MAC che resta com'era alla partenza (m._base), così chi dà esiti a caso non rovina ciò che è stato misurato. È MAC con l'esperienza di partenza, a metà (in log-quote) con la fiducia addestrata della 6.5.9 (prima). Con gli esiti detti dalla persona in quel genere di domande pesa sempre di più ciò che MAC ha imparato da lei.
   *  Una persona può togliere sicurezza a Joi quanto vuole; dargliene di più sì, ma «sicura» resta solo ciò che lo è anche per la base: chi dice sempre «giusto» non deve renderla sicura di cose sbagliate */
  function valuta(m, s, g, prima, chi = 'utente') {
    const B = m._base || m, b = B.predict(s, { genere: g, chi: 'studio' }), base = sg(.5 * lo(b.probability) + .5 * lo(prima)); if (chi === 'studio') return { p: base, base, prima, genere: g, s, token: b.token, d: b, n: 0 };
    const n = personali(m, g); B.pending.delete(b.token); const r = m.predict(s, { genere: g, chi: 'utente' }), w = quanto(m, g, n); let p = n ? sg((1 - w) * lo(base) + w * lo(r.probability)) : base; if (p > base && base < TETTO) p = Math.max(base, Math.min(p, TETTO - .001)); return { p, base, prima, genere: g, s, token: r.token, d: n ? r : b, n, w, mia: r.probability };
  }
  let motore = null, carico = null, salvato = null, ultimo = null, detto = null, tieni = false, acceso = true; const recenti = [], stato = { giudicate: 0, esiti: 0, ms: 0, errore: null }, diario = [];
  function prepara() { if (!carico) carico = root.JoiSFT.blocco('j660_esperienza').then(async u => { const m = allarga(u); m._base = allarga(u); if (salvato) { let k = 0; for (const e of salvato) { applica(m, e); if (++k % 15 === 0) await new Promise(r => setTimeout(r, 0)); } } motore = m; return m; }).catch(e => { carico = null; stato.errore = String(e && e.message || e); throw e; }); return carico; }
  const applica = (m, e) => { try { const r = valuta(m, e.s, e.g, e.f); impara(m, r, e.y); diario.push(e); if (diario.length > MAX_DIARIO) diario.shift(); } catch (x) { console.warn('meta660: esito salvato non leggibile', x); } };
  /** chiamata da cerca659 dopo aver trovato le risposte: rivede la fiducia della lettura (a.f) e del fatto (f) */
  async function giudica({ testo, r, g, fatti, ff }) {
    if (!acceso || !g.length && !fatti) return null; const t0 = performance.now(); let m; try { m = await prepara(); } catch (e) { console.warn('meta660', e); return null; } const Sc = root.JoiScelta, a = g[0], o = { testo, lettura: null, fatto: null };
    if (a) { const T = Sc.tipi(r.Q.h); o.lettura = valuta(m, stime(a, fatti ? ff : null, fatti ? Sc.accordo(fatti, a.t) : 0), genere(T, Sc.rel()), a.f); }
    if (fatti) { const y = g.find(x => Sc.accordo(fatti, x.t) === 1); o.fatto = valuta(m, stimeFatto(ff, y, a ? a.f : null), Sc.DATATI.has(fatti.intento) ? 'dato' : 'fatto', ff); }
    ultimo = o; recenti.push(o); if (recenti.length > 20) recenti.shift(); stato.giudicate++; for (const k of m.pending.keys()) { if (m.pending.size <= 60) break; m.pending.delete(k); } stato.ms = performance.now() - t0; return { a: a ? { ...a, f0: a.f, f: o.lettura.p } : undefined, f: o.fatto ? o.fatto.p : ff };
  }
  /** la risposta mostrata è quella appena giudicata? (fonte: l'oggetto dato da cerca659) */
  function detta(fonte, conv) {
    if (tieni) { tieni = false; return detto; } detto = null; if (!fonte || fonte.risposta === undefined || !['sicura', 'incerta', 'debole'].includes(fonte.livello)) return null;
    // cerca659 ricorda le ultime risposte: la stima giusta è quella con la stessa fiducia, non per forza l'ultima
    const k = fonte.intento !== undefined ? 'fatto' : 'lettura', o = recenti.findLast(o => o[k] && o[k].p === fonte.fiducia); return detto = o ? { ...o[k], conv, lingua: fonte.lingua, livello: fonte.livello, esito: null } : null;
  }
  /** la persona dice se la risposta era giusta (1) o sbagliata (0) */
  function esito(x, y) { if (!x || x.esito !== null || !motore || !motore.pending.has(x.token)) return false; impara(motore, x, y); x.esito = y; stato.esiti++; diario.push({ s: x.s, g: x.genere, f: x.prima, y }); if (diario.length > MAX_DIARIO) diario.shift(); return true; }
  root.JoiMeta = { AGENTI, GENERI, LINGUE, OPZIONI, TETTO, Motore, genere, stime, stimeFatto, stringi, allarga, valuta, impara, prepara, giudica, detta, esito, personali, stato, diario, sg, lo,
    tieni: () => { tieni = true; }, accendi: x => { acceso = x; }, get motore() { return motore; }, get detto() { return detto; }, get ultimo() { return ultimo; },
    avvia: s => { salvato = s && s.v === 1 && Array.isArray(s.diario) ? s.diario.filter(e => e && e.s && e.f >= 0 && GENERI.includes(e.g) && (e.y === 0 || e.y === 1)).slice(-MAX_DIARIO) : null; stato.esiti = salvato ? salvato.length : 0; },
    serializza: () => ({ v: 1, diario: motore ? diario : salvato || [] }) };
})(typeof window !== 'undefined' ? window : globalThis);
