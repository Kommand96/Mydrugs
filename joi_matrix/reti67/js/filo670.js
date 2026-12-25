/* Joi 6.7 — il filo del discorso: «chi è Einstein?» … «e dov'è nato?». GPL-3.0.
 * Una domanda di seguito non nomina la cosa di cui parla. Una piccola rete (strumenti/filo_modello.py, addestrata su ConvMix, CC BY 4.0, tradotto nelle sette lingue) sceglie fra le cose
 * nominate finora nella conversazione, o decide che la domanda si regge da sola; poi la domanda si riscrive con il nome, e il resto di Joi la legge come se fosse stata scritta intera.
 * Dati: ConvMix di P. Christmann, R. Saha Roy e G. Weikum (2022), CC BY 4.0, selezionato e tradotto in locale con OPUS-MT (Università di Helsinki, CC BY 4.0); in più domande da MKQA (CC BY-SA 3.0), Mintaka (CC BY 4.0) e Hannah-Datasets (CC BY 4.0). Nella pagina ci sono solo i pesi.
 * Gli indizi non dipendono dalla lingua: chi l'ha nominata e quando, che genere di cosa è, se ha la relazione chiesta nel grafo, il significato della domanda secondo il trovatore. */
(function (root) {
  'use strict';
  const J = () => root.JoiLettura, NX = 22, NQ = 6, NV = 192; let P = null, REL = null, GENERICI = new Set(); const FILO = new Map(), CFG = { soglia: 0.5,      // si riscrive quando P(si regge da sola) è sotto la soglia
     turni: 12, lontano: 2, forte: 5, altri: .03 };
  /** pesi: { tipi: {nome: posto}, nx, reti: [{ t, v, bv, c0, bc0, c1, bc1, n0, bn0, n1, bn1 }] } in Float32Array per righe */
  function usa(p, rel) { P = p; REL = rel; }
  /** blocco j670_filo: lunghezza dell'intestazione (4 byte), intestazione JSON { tipi, rel, reti, forme }, poi i pesi in float32 */
  function daBlocco(u) {
    const n = new DataView(u.buffer, u.byteOffset, 4).getUint32(0, true), m = JSON.parse(new TextDecoder().decode(u.subarray(4, 4 + n))), w = new Float32Array(u.slice(4 + n).buffer), reti = []; let p = 0;
    for (let k = 0; k < m.reti; k++) { const R = {}; for (const [nome, q] of m.forme) { R[nome] = w.subarray(p, p + q); p += q; } reti.push(R); } if (m.soglia) CFG.soglia = m.soglia; GENERICI = new Set(m.generici || []); usa({ tipi: m.tipi, reti }, m.rel);
  }
  let prep = null; const prepara = () => prep || (prep = (async () => { if (!P && root.JoiSFT) daBlocco(await root.JoiSFT.blocco('j670_filo')); })().catch(e => { console.warn('filo670', e); prep = null; }));
  const cerca = (t, l) => J().collega(t, l).E.slice(0, 8).map(x => ({ e: x.e, q: J().G.qid[x.e], s: x.s, i: x.i, j: x.j, n: x.n, lab: J().nome(x.e, l), propri: /^[^\p{Ll}]/u.test(J().nome(x.e, 'en')) }));
  const schede = new Map(), scheda = e => { let o = schede.get(e); if (o) return o; const G = J().G, R = J().righe(e); o = { p: new Set(R.map(r => r.p)), t: R.filter(r => r.p === 31 || r.p === 106 || r.p === 21).flatMap(r => r.sp.slice(0, 6).map(([, , f]) => f >= 0 && (G.ko[f] & 3) === 0 ? r.p + ':' + G.qid[G.x[f]] : '')).filter(Boolean) }; schede.set(e, o); return o; };
  const erf = x => { const t = 1 / (1 + .3275911 * Math.abs(x)), y = 1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - .284496736) * t + .254829592) * t * Math.exp(-x * x); return x < 0 ? -y : y; }, gelu = x => x * .5 * (1 + erf(x / Math.SQRT2));
  const lin = (W, b, x) => { const n = b.length, m = x.length, o = new Float64Array(n); for (let i = 0; i < n; i++) { let s = b[i]; for (let j = 0, k = i * m; j < m; j++) s += W[k + j] * x[j]; o[i] = s; } return o; };
  /** le cose nominate nei turni T, con i loro indizi per la domanda { dom, A, H } */
  function candidati(T, d, A, H) {
    const C = new Map(), i = T.length; T.forEach((t, k) => [t.dom, t.rsp].forEach((X, u) => { let m = 0; if (X.length) m = Math.max(...X.map(x => x.s)); X.forEach((x, z) => { let c = C.get(x.e); if (!c) C.set(x.e, c = { e: x.e, n: x.n, prop: x.propri, lab: x.lab, v: [], s: -9, mg: -9 }); c.v.push([k, u, z]); c.s = Math.max(c.s, x.s); c.mg = Math.max(c.mg, x.s - m); }); }));
    const prima = T.map(t => t.arg), ult = prima[i - 1], gen = new Set(d.dom.map(x => String(x.q))), top = v => Array.from(v, (x, k) => [k, x]).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([k, x]) => [REL[k], Math.exp(x)]), a = top(A), h = top(H), b = x => x ? 1 : 0, som = (r, p) => r.reduce((s, [k, x]) => s + (p.has(k) ? x : 0), 0);
    for (const c of C.values()) { const v = c.v, D = i - Math.max(...v.map(x => x[0])), E = scheda(c.e); c.t = E.t.filter(y => y in P.tipi).slice(0, 6).map(y => P.tipi[y]);
      c.f = [b(v.some(([k, u]) => k === i - 1 && u === 0)), b(v.some(([k, u]) => k === i - 1 && u === 1)), b(v.some(([k, u]) => k < i - 1 && u === 0)), b(v.some(([k, u]) => k < i - 1 && u === 1)), b(v.some(([k, u]) => k === 0 && u === 0)), b(D === 1), b(D === 2), b(D >= 3), Math.min(v.length, 5) / 5, Math.min(...v.map(x => x[2])) / 8, b(v.some(x => x[2] === 0)), c.s / 8, c.mg / 4, c.n / 8, b(c.prop), c.lab.split(/\s+/).filter(Boolean).length / 5, b(c.e === ult), b(prima.includes(c.e)), som(a, E.p), som(h, E.p), Math.min(E.p.size, 40) / 40, b(E.t.some(y => gen.has(y.split(':')[1])))]; }
    return [...C.values()];
  }
  /** probabilità che la domanda si regga da sola (posto 0) o parli di ognuno dei candidati */
  function scegli(C, q, v) {
    const o = new Float64Array(C.length + 1); let r0 = 0, r1 = 0; for (const c of C) { r0 = Math.max(r0, c.f[18]); r1 = Math.max(r1, c.f[21]); }
    for (const R of P.reti) { const w = lin(R.v, R.bv, v).map(x => Math.tanh(3 * x)), z = [lin(R.n1, R.bn1, lin(R.n0, R.bn0, [...q, ...w, r0, r1]).map(gelu))[0]];
      for (const c of C) { const t = new Float64Array(24); for (const y of c.t) for (let j = 0; j < 24; j++) t[j] += R.t[y * 24 + j]; z.push(lin(R.c1, R.bc1, lin(R.c0, R.bc0, [...c.f, ...t, ...w, ...t.map((x, j) => x * w[j]), ...q]).map(gelu))[0]); }
      const m = Math.max(...z); let S = 0; for (const x of z) S += Math.exp(x - m); z.forEach((x, k) => { o[k] += Math.exp(x - m) / S / P.reti.length; }); }
    return o;
  }
  // ---------- riscrivere la domanda con il nome ----------
  const W = s => `(?<![\\p{L}\\p{N}])(?:${s})(?![\\p{L}\\p{N}])`, r = (s, f = 'iu') => new RegExp(s, f), DI = { it: 'di', es: 'de', pt: 'de', fr: 'de', de: 'von', nl: 'van' };
  const LISTE = {
    it: { sogg: W('lui|lei|egli|ella|esso|essa|essi|esse|costui|costei'), poss: W('su[oai]|suoi|sue') },
    en: { sogg: W('he|she|they|him|them|it'), poss: W('his|her|its|their') },
    es: { sogg: W('él|ella|ellos|ellas'), poss: W('sus?|suy[oa]s?') },
    fr: { sogg: W('(?:t-)?ils?|(?:t-)?elles?|lui'), poss: W('son|sa|ses|leurs?') },
    de: { sogg: W('er|sie|ihn|ihm|ihnen|es'), poss: W('sein(?:e[mnrs]?)?|ihr(?:e[mnrs]?)?') },
    nl: { sogg: W('hij|zij|ze|hem|het'), poss: W('zijn|haar|hun') },
    pt: { sogg: W('ele|ela|eles|elas'), poss: W('seus?|suas?'), di: W('dele|dela|deles|delas') },
  };
  const LI = { it: W('lì|là|ci|vi'), en: W('there'), es: W('allí|allá|ahí'), fr: W("y|là|là-bas"), de: W('dort|da|darin'), nl: W('daar|er|daarin'), pt: W('lá|ali|aí') };
  const VERBO_FINE = { it: /(?:ato|ata|uto|uta|ito|ita|ati|ate|uti|ute|orto|orta|sso|ssa|tto|tta|vive|abita|fa|nacque|morì|canta|scrive)$/iu, es: /(?:ado|ada|ido|ida|ados|adas|idos|idas|ió|vive|hace|murió|muerto|muerta|escrito|hecho)$/iu, pt: /(?:ado|ada|ido|ida|eu|iu|ou|vive|faz|feito|escrito)$/iu, en: /(?:born|die|died|founded|released|made|live|published|written|ed)$/iu, fr: /(?:é|ée|és|ées|mort|morte|écrit|sorti|sortie|vit)$/iu, de: /(?:t|en)$/u, nl: /(?:en|d|t)$/u };
  const E_POI = { it: /^(?:e|ed|ma|e poi|e invece)\s+(?=\p{L})/iu, en: /^(?:and|but|so)\s+/iu, es: /^(¿?)(?:y|e|pero)\s+/iu, fr: /^(?:et|mais)\s+/iu, de: /^(?:und|aber)\s+/iu, nl: /^(?:en|maar)\s+/iu, pt: /^(?:e|mas)\s+/iu };      // «e la moglie?» → «la moglie di …?»
  const LEGAMI = new Set('di de du da do del della von van of by per par por à a an al to in en em with con com mit met da dal'.split(' '));
  /** le riscritture possibili, dalla più naturale */
  function riscrivi(testo, l, N, posto) {
    const q = testo.trim().replace(/\s*[?？]*\s*$/, '').replace(E_POI[l] || /^$/, '') || testo, L = LISTE[l], out = [], fine = s => { s = s.replace(/\s+/g, ' ').trim() + '?'; if (!out.includes(s)) out.push(s); }, di = DI[l];
    if (!L) return [q + ' ' + N + '?'];
    if (L.di && r(L.di).test(q)) fine(q.replace(r(L.di), `de ${N}`));
    const m = r(L.poss + '\\s+(\\p{L}[\\p{L}\\p{M}\'’-]*)').exec(q);
    if (m && !(l === 'nl' && /^zijn/i.test(m[0]) && m.index < 14 && !/^[\p{Lu}]/u.test(m[1]) && /^(?:er|de|het|die|dat|in|op|gemaakt)$/i.test(m[1])) && !(l === 'de' && !/^\p{Lu}/u.test(m[1]) && /^ihr$/i.test(m[0].split(/\s/)[0]))) fine(l === 'en' ? q.slice(0, m.index) + `${N}${/s$/.test(N) ? "'" : "'s"} ` + m[1] + q.slice(m.index + m[0].length) : q.slice(0, m.index) + `${m[1]} ${di} ${N}` + q.slice(m.index + m[0].length));
    if (!out.length) { const s = r(L.sogg).exec(q); if (s) { let a = q.slice(0, s.index), b = q.slice(s.index + s[0].length); if (l === 'fr') a = a.replace(/-$/, ' '); fine(a + N + b); } }
    if (!out.length && posto) { const w = [...q.matchAll(/[\p{L}\p{N}\p{M}]+(?:['’][\p{L}\p{N}\p{M}]+)*/gu)][posto - 1]; if (w) fine(q.slice(0, w.index + w[0].length) + ' ' + N + q.slice(w.index + w[0].length)); }      // «il film» → «il film Titanic»
    const u = (q.match(/[\p{L}\p{M}]+$/u) || [''])[0].toLowerCase(), forma = l === 'en' ? 'of' : di; if (LEGAMI.has(u)) fine(`${q} ${N}`); else if (VERBO_FINE[l] && VERBO_FINE[l].test(u)) { fine(`${q} ${N}`); fine(`${q} ${forma} ${N}`); } else { fine(`${q} ${forma} ${N}`); fine(`${q} ${N}`); }
    return out;
  }
  // ---------- la conversazione ----------
  const filo = c => { let T = FILO.get(c); if (!T) FILO.set(c, T = []); return T; }, suo = d => { const p = d.filter(x => x.propri).sort((a, b) => b.s - a.s)[0] || d[0]; return p ? p.e : null; };
  /** «chi è X?», «che cos'è X?»: la cosa è già tutta nella domanda, qualunque cosa si dicesse prima */
  const DEF = new Set("chi è era sono cos'è cos'era cos che cosa cosa'è cosè cos’è qual who is was are what who's what's quién quien qué que es fue era son qui est était qu'est ce c'est quoi quel quelle wer was ist war sind wie wat was zijn wie's quem o a é foi são".split(' '));
  const definizione = (t, l, dom) => { const u = t.replace(/[’‘`´]/g, "'").match(/[\p{L}\p{N}\p{M}]+(?:'[\p{L}\p{N}\p{M}]+)*/gu) || [], w = u.map(x => x.toLowerCase()), L = LISTE[l] || {}, g = dom.filter(x => x.propri).sort((a, b) => b.s - a.s)[0]; return !!g && g.i > 0 && /^(?:\p{L}')?[\p{Lu}\p{N}]/u.test(u[g.i] || '') && !(L.poss && r(L.poss).test(t)) && w.every((x, k) => k >= g.i && k < g.j || DEF.has(x)); };
  /** «chi ha scoperto la penicillina?»: una cosa comune che non è un ruolo né un genere («l'autore», «la capitale», «il film»: strumenti/filo_generici.js) è l'argomento, e la domanda si regge da sola */
  const richiama = (t, l) => { const L = LISTE[l] || {}; return ['sogg', 'poss', 'di'].some(k => L[k] && r(L[k]).test(t)) || !!(LI[l] && r(LI[l]).test(t)); };      // un pronome, un possessivo, «lì»
  const argomento = (t, l, dom) => !richiama(t, l) && dom.some(x => !x.propri && x.s >= CFG.forte && !dom.some(y => y.s >= 3 && y.i < x.j && x.i < y.j && GENERICI.has(y.q)));
  /** legge la domanda insieme ai turni di prima: { e, nome, p, testo, varianti } se parla di una cosa già nominata, altrimenti null */
  async function leggi(testo, l, T, u) {
    if (!P || !T.length) return null; u = u || await J().capisci(testo); const dom = cerca(testo, l); if (definizione(testo, l, dom) || argomento(testo, l, dom)) return { e: null, p: 1, sola: 1, dom }; const C = candidati(T, { dom }, u.A, u.H); if (!C.length) return null; const mx = X => X.reduce((s, x) => Math.max(s, x.s), 0);
    const q = [mx(dom) / 8, mx(dom.filter(x => x.propri)) / 8, dom.length / 8, u.sa, testo.split(/\s+/).filter(Boolean).length / 10, T.length === 1 ? 1 : 0], p = scegli(C, q, u.v); let k = 1; for (let i = 2; i < p.length; i++) if (p[i] > p[k]) k = i; if (p[0] >= CFG.soglia) return { e: null, p: p[0], sola: p[0], dom };
    const fai = i => { const c = C[i], g = dom.find(x => scheda(c.e).t.some(y => y.split(':')[1] === String(x.q))); return { e: c.e, nome: c.lab, p: p[i + 1], varianti: riscrivi(testo, l, c.lab, g ? g.j : 0) }; };
    const altri = C.map((_, i) => i).filter(i => p[i + 1] >= CFG.altri * p[k]).sort((a, b) => p[b + 1] - p[a + 1]).slice(0, 4).map(fai); return { ...altri[0], sola: p[0], dom, sa: u.sa, altri };
  }
  /** il grafo dei fatti sa già rispondere alla domanda com'è, e la domanda non ha pronomi: si regge da sola */
  const risposta = async (t, l) => { if (!root.JoiFatti || richiama(t, l)) return false; const f = await root.JoiFatti.rispondi(t, l).catch(() => null); return !!(f && f.testo); };
  /** la riscrittura a cui il grafo dei fatti sa rispondere, cominciando dalla cosa più probabile («dove è nato?» dopo «chi ha scritto I promessi sposi?»: il libro non è nato, Manzoni sì); se nessuna, la prima */
  async function riscrittura(x, l) {
    if (root.JoiFatti) for (const c of x.altri) for (const v of c.varianti) { const f = await root.JoiFatti.rispondi(v, l).catch(() => null); if (f && f.testo) return { s: v, e: c.e, nome: c.nome, p: c.p }; }
    return { s: x.varianti[0], e: x.e, nome: x.nome, p: x.p };
  }
  /** la domanda completata, o il testo com'è. Fra le riscritture si preferisce quella che il grafo dei fatti sa già leggere */
  async function completa(testo, l, conv, no) {
    CFG.ultimo = null; const T = filo(conv); if (no || !T.length || !LISTE[l] || testo.length > 160) return testo; const ultimo = T[T.length - 1]; if ((ultimo.zitti || 0) >= CFG.lontano) return testo;
    try {
      await prepara(); if (root.JoiCerca) await root.JoiCerca.prepara(l); if (!P || !chiede(testo, l) || persone(testo, l) || root.JoiCerca && await root.JoiCerca.rivolta(testo, l)) return testo;      // «come stai?», «quanti anni hai?» sono per Joi
      if (await risposta(testo, l)) return testo; const x = await leggi(testo, l, T.slice(-CFG.turni)); if (!x || x.e === null) return testo;
      const { s, ...c } = await riscrittura(x, l); CFG.ultimo = { prima: testo, dopo: s, ...c }; return s;
    } catch (e) { console.warn('filo670', e); return testo; }
  }
  /** dopo ogni turno: conoscenza = la risposta veniva dalla conoscenza (le chiacchiere contano solo per dire quanto è lontano l'argomento) */
  async function osserva(conv, testo, risposta, l, conoscenza) {
    const T = filo(conv), ult = CFG.ultimo; if (!conoscenza) { if (T.length) T[T.length - 1].zitti = (T[T.length - 1].zitti || 0) + 1; return; } try {
      await prepara(); if (root.JoiCerca) await root.JoiCerca.prepara(l);
      const dom = cerca(testo, l), x = ult && ult.prima === testo ? ult : null; let a = String(risposta || '').split('\n')[0]; const due = a.match(/^[^:]{3,120}:\s+(.+)$/); if (due) a = due[1]; a = a.slice(0, 220); T.push({ t: testo, dom, rsp: cerca(a, l), arg: x ? x.e : suo(dom) }); if (T.length > CFG.turni) T.shift(); } catch (e) { console.warn('filo670', e); }
  }
  /** «dove abito io?», «tu dove sei nata?»: la persona è già detta */
  const PERSONE = { it: 'io|mi|me|mio|mia|miei|mie|noi|nostr[oaie]|tu|ti|te|tuo|tua|tuoi|tue|joi', en: 'i|me|my|mine|we|us|our|you|your|yours|joi', es: 'yo|me|mi|mis|nosotros|nuestr[oa]s?|tú|tu|tus|te|ti|usted|joi', fr: "je|me|moi|mon|ma|mes|nous|notre|tu|toi|te|ton|ta|tes|vous|votre|joi", de: 'ich|mich|mir|mein\\p{L}*|wir|uns|unser\\p{L}*|du|dich|dir|dein\\p{L}*|joi', nl: 'ik|me|mij|mijn|wij|we|ons|onze|jij|je|jou|jouw|joi', pt: 'eu|me|mim|meu|minha|meus|minhas|nós|nosso|nossa|você|tu|te|teu|tua|joi' };
  const persone = (t, l) => new RegExp(`(?<![\\p{L}\\p{N}])(?:${PERSONE[l]})(?![\\p{L}\\p{N}])${l === 'fr' ? "|(?<![\\p{L}\\p{N}])[jmt]'(?=\\p{L})" : ''}`, 'iu').test(t.replace(/[’‘`´]/g, "'"));
  /** una domanda: con il punto interrogativo, o che comincia come una domanda («e la moglie» no: può essere qualunque cosa) */
  const chiede = (t, l) => /[?？]\s*$/.test(t.trim()) || !!(root.JoiSapere && root.JoiSapere.chiede && root.JoiSapere.chiede(t));
  const linea = () => { const u = CFG.ultimo; return !P ? 'si carica alla prima domanda di seguito' : u ? '«' + u.prima + '» letta come «' + u.dopo + '» (' + Math.round(100 * u.p) + '%)' : 'l’ultima domanda si reggeva da sola'; };
  const dimentica = c => c === undefined ? FILO.clear() : FILO.delete(c);
  root.JoiFilo = { definizione, argomento, richiama, risposta, persone, usa, daBlocco, prepara, linea, completa, osserva, dimentica, leggi, riscrittura, riscrivi, candidati, scegli, cerca, suo, filo, CFG, pronto: () => !!P, serializza: () => [...FILO.entries()].slice(-20), ripristina: x => { FILO.clear(); for (const [k, v] of x || []) FILO.set(k, v); } };
})(typeof window !== 'undefined' ? window : globalThis);
