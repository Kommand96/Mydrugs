/* Joi 6.5.9 — voci659.js: le domande che chiedono una spiegazione («perché vengono i capelli bianchi?»). GPL-3.0.
 * 1) il trovatore cerca fra i brani di Wikipedia inglese di che cosa si parla; 2) la stessa voce si apre nella lingua di chi chiede (Wikipedia, CC BY-SA 4.0); 3) il trovatore sceglie il passo che risponde. Il testo è copiato, mai riscritto. */
(function (root) {
  'use strict';
  const J = root.JoiLettura, P = { voci: 5, finestra: 430, massime: 26, minima: 60, peso: .5, nome: .05, titolo: .03, soglia: .6 }; let T = null; const I = {}, mem = new Map();
  function usa(u8) {
    const n = new DataView(u8.buffer, u8.byteOffset, 4).getUint32(0, true), m = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + n))); let o = (4 + n + 7) & ~7; const f = (C, k) => { const a = new C(k), b = k * C.BYTES_PER_ELEMENT; new Uint8Array(a.buffer).set(u8.subarray(o, o + b)); o = (o + b + 7) & ~7; return a; };
    for (const [l, x] of Object.entries(m.L)) { const v = I[l] = { ...x, E: f(Uint32Array, x.A), blo: f(Uint32Array, x.B + 1), pos: f(Float64Array, x.B + 1) }; v.posto = new Map(); v.E.forEach((e, i) => v.posto.set(e, i)); }
  }
  /** voce nella lingua l: { t: titolo, p: [[titoletto, [frasi]]] } */
  async function voce(e, l) {
    const V = I[l], a = V && V.posto.get(e); if (a === undefined) return null; let x = 0, y = V.B - 1; while (x < y) { const m = (x + y + 1) >> 1; if (V.blo[m] <= a) x = m; else y = m - 1; } const k = l + x;
    if (!mem.has(k)) { if (mem.size > 30) mem.delete(mem.keys().next().value); mem.set(k, T.leggi(V.da + V.pos[x], V.da + V.pos[x + 1]).then(u => new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text()).then(s => s.split('\u0001'))); }
    const r = (await mem.get(k))[a - V.blo[x]].split('\n'); let h = ''; return { t: r[0], p: r.slice(1).map(s => { const m = s.match(/^\u0002([^\u0002]*)\u0002/); if (m) { h = m[1]; s = s.slice(m[0].length); } return [h, s.split('\u0003')]; }) };
  }
  // «perché», «come mai», «come funziona», «che cosa provoca»: si chiede una spiegazione, non un nome o un numero
  const B = '(?:(?<![\\p{L}\\d])(?=[\\p{L}\\d])|(?<=[\\p{L}\\d])(?![\\p{L}\\d]))', U = r => new RegExp(r.source.replace(/\\b/g, B).replace(/\\w/g, '[\\p{L}\\d]'), 'iu');   // \b e \w non conoscono le lettere accentate
  const CHIEDE = { it: U(/\bperch[eéè]\b|\bcome mai\b|\bcome (?:si (?:form|cre|svilupp|produc|trasmett|cura|prev|orient|difend|muov|riprodu)\w*|fa|fanno|funziona\w*|avviene|nasc\w+|riesc\w+|respir\w+|vol\w+)\b|\bcosa (?:succede|provoca|causa|fa)\b|\ba (?:che )?cosa serv\w+|\bspiega\w*/),
    en: U(/\bwhy\b|\bhow (?:do|does|did|can|come)\b|\bhow (?:is|are) .+(?:made|formed|produced|created|spread|treated)\b|\bwhat (?:causes|happens|makes)\b|\bwhat (?:is|are) .{2,60} for$|\bwhat does .+ do$|\bexplain\b/),
    es: U(/\bpor ?qu[eé]\b|\bc[oó]mo (?:nos |se mant|funciona|hace|pued|sab|se (?:form|cre|produc|desarroll|transmit|cur|prev|orient|muev|reprodu)|nac|respir|vuel|limpi|logr|consig)\w*|\bqu[eé] (?:causa|provoca|pasa|ocurre|sucede|hace)\b|\bpara qu[eé] sirv\w+|\bexplica\w*/),
    fr: U(/\bpourquoi\b|\bcomment (?:fonctionn|font|fait|se (?:form|cr[ée]|produi|d[ée]velopp|transmet|soign|repro)|naiss|na[iî]t|respir|vol|les|le |la |l['’]|un |une |[cç]a )\w*|\bqu['’]est-ce qui (?:cause|provoque|fait)\b|\bque se passe\b|\b[aà] quoi ser\w+|\bexpliqu\w+/),
    de: U(/\b(?:warum|wieso|weshalb|wozu)\b|\bwie (?:funktionier|entsteh|bilde|komm|mach|k[öo]nn|kann|wirk|schaff|lern|sch[üu]tz|orientier|atm|flieg|reinig|wiss|wei(?:ß|ss)|finde|vermehr|übertr)\w*|\bwas (?:verursacht|passiert|bewirkt|geschieht)\b|\bwoher (?:wiss|wei(?:ß|ss)|komm)\w*|\bwas macht \w+$|\berkl[aä]r\w*/),
    nl: U(/\bwaarom\b|\bhoe (?:werk|ontsta|kom|mak|maak|kan|kunn|word|wet|weet|vind|vlieg|adem|zorg|bescherm|verspreid)\w*|\bwat (?:veroorzaakt|gebeurt)\b|\bwaar(?:voor|toe) dien\w*|\bwat doet \w+$|\bleg\b.+\buit$/),
    pt: U(/\bpor ?qu[eê]\b|\bcomo (?:[eé] que|funciona|nos |se mant|faz|pod|sab|se (?:form|cri|produz|desenvolv|transmit|trat|orient|mov|reproduz)|(?:os|as|o|a) .+ (?:faz|sab|pod|consegu|limp|funcion|vo|respir)|nasc|respir|vo|consegu)\w*|\bo que (?:causa|provoca|acontece)\b|\bpara que serv\w+|\bexpliqu?\w+/) };
  const chiede = (t, l) => !!CHIEDE[l] && CHIEDE[l].test(t.replace(/[\s?!.…]+$/, ''));
  const FR = /(?<=[.!?])\s+(?=[A-ZÀ-Þ«"“(0-9])/;
  async function voceEn(e) { const V = J.V, a = V.voce.get(e); if (a === undefined) return null; const p = []; let t = ''; for (let i = V.ini[a]; i < V.ini[a + 1]; i++) { const x = await J.testo(i); t = x.t; p.push(['', x.b.split(FR)]); } return { t, p }; }
  function finestre(v) {   // passi di qualche frase, sempre dall'inizio di una frase
    const o = []; v.p.forEach(([h, ff], k) => { let b = [], n = 0; const chiudi = () => { if (n >= P.minima) o.push({ h, b: b.join(' '), k }); b = []; n = 0; }; for (const f of ff) { if (n && n + f.length > P.finestra) chiudi(); b.push(f); n += f.length + 1; } chiudi(); }); return o.slice(0, P.massime);
  }
  async function spiega(testo, l, dati) {
    const { g, E } = dati && dati.E ? dati : J.collega(testo, l), Q = dati && dati.Q || await J.capisci(testo), V = J.V, A = new Map(), nom = new Map(); E.slice(0, 8).forEach((x, r) => { if (!nom.has(x.e)) nom.set(x.e, r); });
    for (const b of J.brani(Q.v, E).slice(0, 80)) { const e = V.ent[V.art[b.i]], s = b.c + (nom.has(e) ? P.nome : 0), v = A.get(e); if (!v) A.set(e, { e, s, i: b.i }); }
    const c = []; for (const a of [...A.values()].sort((x, y) => y.s - x.s)) { const v = l === 'en' ? await voceEn(a.e) : await voce(a.e, l); if (v) c.push({ ...a, v }); if (c.length >= P.voci) break; } if (!c.length) return null;
    const X = [], D = root.JoiGettoni.dividi, n = J.nfkc; for (const a of c) for (const f of finestre(a.v)) X.push({ a, f, ids: [0, ...D(n(a.v.t) + (f.h ? ' (' + n(f.h) + ')' : '') + ' :').ids.slice(0, 20), ...D(n(f.b), 170).ids, 2] }); if (!X.length) return null;
    const R = await J.M.corri('trovatore', X.map(x => x.ids), true); R.forEach((r, k) => { let s = 0, q = 0; for (let i = 0; i < V.dim; i++) { s += r[i] * Q.v[i]; q += r[i] * r[i]; } X[k].c = s / Math.sqrt(q); X[k].s = X[k].c + P.peso * X[k].a.s; }); X.sort((a, b) => b.s - a.s); const m = X[0];
    return { testo: m.f.b, titolo: m.a.v.t, e: m.a.e, c: m.c, se: m.a.s, s: m.s, url: 'https://' + l + '.wikipedia.org/wiki/' + encodeURIComponent(m.a.v.t.replace(/ /g, '_')), altre: X.slice(1, 6).map(x => ({ t: x.a.v.t, b: x.f.b, c: x.c, se: x.a.s, s: x.s })), Q, E };
  }
  root.JoiVoci = { P, chiede, usa, testi: t => { T = t; }, voce, voceEn, finestre, spiega, I };
})(typeof window !== 'undefined' ? window : globalThis);
