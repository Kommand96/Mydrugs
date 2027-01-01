/* Joi 6.5.9 — voci659.js: le domande che chiedono una spiegazione («perché vengono i capelli bianchi?»). GPL-3.0.
 * 1) la voce si cerca per parole (BM25) fra i concetti comuni di Wikipedia nella lingua di chi chiede (CC BY-SA 4.0); 2) si apre e si divide in passi di qualche frase;
 * 3) il passo si sceglie con le parole della domanda, il significato (trovatore) e i segni di una spiegazione. Il testo è copiato, mai riscritto. */
(function (root) {
  'use strict';
  const J = root.JoiLettura, P = { voci: 8, passi: 28, letti: 12, finestra: 430, minima: 60, par: .85, noto: .6, titolo: 1, soglia: 3, articolo: 1.5 }, W = { voce: 1, copre: 1, passo: 1, cos: 3, primo: .3, posto: -.05, perche: .3, testa: .2, legge: 0, campata: 0 }; const I = {}, T = {}, mem = new Map(), TF = [1, 2.4, 5.5, 14];
  // ---------- indice ----------
  const piatto = s => s.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '');
  function radice(w) { if (w.length > 4) w = w.replace(/(?:[aeiou]{1,2}|e?[ns]|er)$/, ''); else if (w.length === 4) w = w.replace(/[aeios]$/, ''); return w.slice(0, 7); }   // uguale a radice() in strumenti/voci_quotidiane.py
  const radici = s => (piatto(s).match(/[a-z0-9ß]+/g) || []).filter(w => w.length > 1).map(radice);
  const impronta = w => { let h = 2166136261; for (let i = 0; i < w.length; i++) h = Math.imul(h ^ w.charCodeAt(i), 16777619); return h >>> 0; };
  const COMUNI = new Set(radici('perché come cosa che quando quale quali mai viene vengono fa fanno succede serve funziona spiegami dimmi vuol dire causa sono avere si why how what does do is are the when which who explain cause causes happens happen work works mean for you if we warum wie was ist sind wieso machen macht passiert wozu dient funktioniert man pourquoi comment que est quoi sert fait font por que como para sirve funciona hace hacen es son waarom hoe wat is zijn doet doen we por que o serve faz fazem'));
  function usa(l, u8, testi) {
    const n = new DataView(u8.buffer, u8.byteOffset, 4).getUint32(0, true), m = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + n))); let o = (4 + n + 7) & ~7; const f = (C, k) => { const a = new C(k), b = k * C.BYTES_PER_ELEMENT; new Uint8Array(a.buffer).set(u8.subarray(o, o + b)); o = (o + b + 7) & ~7; return a; };
    I[l] = { ...m, E: f(Uint32Array, m.A), blo: f(Uint32Array, m.B + 1), pos: f(Uint32Array, m.B + 1), hh: f(Uint32Array, m.H), off: f(Uint32Array, m.H + 1), dl: f(Uint16Array, m.A), tw: f(Uint8Array, m.A), no: f(Uint8Array, m.A), pa: f(Uint8Array, m.A), p: f(Uint8Array, m.P) }; T[l] = testi;
  }
  /** le voci che parlano di quelle parole: [{a: voce, s: punteggio}], e il peso di ogni parola */
  function cerca(testo, l, k = P.voci) {
    const V = I[l], S = new Float32Array(V.A), t = new Float32Array(V.A), idf = new Map();
    for (const w of new Set(radici(testo))) {
      if (COMUNI.has(w)) continue; const h = impronta(w); let x = 0, y = V.H - 1; while (x < y) { const m = (x + y) >> 1; if (V.hh[m] < h) x = m + 1; else y = m; } if (V.hh[x] !== h) { idf.set(w, 0); continue; }
      const da = V.off[x], fi = V.off[x + 1], ii = [], vv = []; let a = -1; for (let i = da; i < fi;) { let c, z = 0, sh = 0; do { c = V.p[i++]; z += (c & 127) * 2 ** sh; sh += 7; } while (c > 127); a += Math.floor(z / 8); ii.push(a); vv.push(z & 7); }
      const q = Math.log(1 + (V.A - ii.length + .5) / (ii.length + .5)); idf.set(w, q); ii.forEach((d, i) => { const n = TF[vv[i] & 3] + (vv[i] & 4 ? 5 : 0); S[d] += q * n * 2.2 / (n + 1.2 * (.4 + .6 * V.dl[d] / V.media)); if (vv[i] & 4) t[d] += q; });
    }
    const o = []; for (let d = 0; d < V.A; d++) if (S[d] > 0) o.push({ a: d, s: S[d] * (1 + P.titolo * t[d] / (V.tw[d] / 4 + .1)) * (V.pa[d] ? P.par : 1) * (1 + P.noto * (V.no[d] - 26) / 30) }); return { voci: o.sort((x, y) => y.s - x.s).slice(0, k), idf };
  }
  /** voce a della lingua l: { t: titolo, p: [[titoletto, [frasi]]] } */
  async function voce(a, l) {
    const V = I[l]; let x = 0, y = V.B - 1; while (x < y) { const m = (x + y + 1) >> 1; if (V.blo[m] <= a) x = m; else y = m - 1; } const k = l + x;
    if (!mem.has(k)) { if (mem.size > 30) mem.delete(mem.keys().next().value); mem.set(k, T[l].leggi(V.pos[x], V.pos[x + 1]).then(u => new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text()).then(s => s.split('\u0001'))); }
    const r = (await mem.get(k))[a - V.blo[x]].split('\n'); let h = ''; return { t: r[0], p: r.slice(1).map(s => { const m = s.match(/^\u0002([^\u0002]*)\u0002/); if (m) { h = m[1]; s = s.slice(m[0].length); } return [h, s.split('\u0003')]; }) };
  }
  const B = '(?:(?<![\\p{L}\\d])(?=[\\p{L}\\d])|(?<=[\\p{L}\\d])(?![\\p{L}\\d]))', U = r => new RegExp(r.source.replace(/\\b/g, B).replace(/\\w/g, '[\\p{L}\\d]'), 'iu');   // \b e \w non conoscono le lettere accentate
  const CHIEDE = { it: U(/\bperch[eéè]\b|\bcome mai\b|\bcome (?:si (?:form|cre|svilupp|produc|trasmett|cura|prev|orient|difend|muov|riprodu)\w*|fa|fanno|funziona\w*|avviene|nasc\w+|riesc\w+|respir\w+|vol\w+)\b|\bcosa (?:succede|provoca|causa|fa)\b|\ba (?:che )?cosa serv\w+|\bspiega\w*/),
    en: U(/\bwhy\b|\bhow (?:do|does|did|can|come)\b|\bhow (?:is|are) .+(?:made|formed|produced|created|spread|treated)\b|\bwhat (?:causes|happens|makes)\b|\bwhat (?:is|are) .{2,60} for$|\bwhat does .+ do$|\bexplain\b/),
    es: U(/\bpor ?qu[eé]\b|\bc[oó]mo (?:nos |se mant|funciona|hace|pued|sab|se (?:form|cre|produc|desarroll|transmit|cur|prev|orient|muev|reprodu)|nac|respir|vuel|limpi|logr|consig)\w*|\bqu[eé] (?:causa|provoca|pasa|ocurre|sucede|hace)\b|\bpara qu[eé] sirv\w+|\bexplica\w*/),
    fr: U(/\bpourquoi\b|\bcomment (?:fonctionn|font|fait|se (?:form|cr[ée]|produi|d[ée]velopp|transmet|soign|repro)|naiss|na[iî]t|respir|vol|les|le |la |l['’]|un |une |[cç]a )\w*|\bqu['’]est-ce qui (?:cause|provoque|fait)\b|\bque se passe\b|\b[aà] quoi ser\w+|\bexpliqu\w+/),
    de: U(/\b(?:warum|wieso|weshalb|wozu)\b|\bwie (?:funktionier|entsteh|bilde|komm|mach|k[öo]nn|kann|wirk|schaff|lern|sch[üu]tz|orientier|atm|flieg|reinig|wiss|wei(?:ß|ss)|finde|vermehr|übertr)\w*|\bwas (?:verursacht|passiert|bewirkt|geschieht)\b|\bwoher (?:wiss|wei(?:ß|ss))\w*|\bwas macht \w+$|\berkl[aä]r\w*/),
    nl: U(/\bwaarom\b|\bhoe (?:werk|ontsta|kom|mak|maak|kan|kunn|word|wet|weet|vind|vlieg|adem|zorg|bescherm|verspreid)\w*|\bwat (?:veroorzaakt|gebeurt)\b|\bwaar(?:voor|toe) dien\w*|\bwat doet \w+$|\bleg\b.+\buit$/),
    pt: U(/\bpor ?qu[eê]\b|\bcomo (?:[eé] que|funciona|nos |se mant|faz|pod|sab|se (?:form|cri|produz|desenvolv|transmit|trat|orient|mov|reproduz)|(?:os|as|o|a) .+ (?:faz|sab|pod|consegu|limp|funcion|vo|respir)|nasc|respir|vo|consegu)\w*|\bo que (?:causa|provoca|acontece)\b|\bpara que serv\w+|\bexpliqu?\w+/) };
  const chiede = (t, l) => !!CHIEDE[l] && CHIEDE[l].test(t.replace(/[\s?!.…]+$/, ''));
  function finestre(v) {   // passi di qualche frase, sempre dall'inizio di una frase
    const o = []; for (const [h, ff] of v.p) { let b = [], n = 0; const chiudi = () => { if (n >= P.minima) o.push({ h, b: b.join(' '), k: o.length }); b = []; n = 0; }; for (const f of ff) { if (n && n + f.length > P.finestra) chiudi(); b.push(f); n += f.length + 1; } chiudi(); } return o;
  }
  // parole che segnano una causa o un funzionamento
  const SEGNI = { it: U(/\b(?:perch[eé]|poich[eé]|a causa|caus\w+|dovut\w+|provoca\w*|grazie a\w*|quindi|funzion\w+|permett\w+|consent\w+|serv\w+|in modo da|cosicch[eé]|determina\w*|dipend\w+)\b/), en: U(/\b(?:because|caus\w+|due to|results? (?:in|from)|therefore|thus|function\w*|allow\w*|enabl\w+|so that|leads? to|reason\w*|depend\w*|by means)\b/), es: U(/\b(?:porque|ya que|debid\w+|caus\w+|provoca\w*|gracias a|por lo que|funci\w+|permit\w+|sirv\w+|para que|depend\w+|raz[oó]n\w*)\b/),
    fr: U(/\b(?:parce que|car|en raison|caus\w+|d[ûu]\w* [àa]|provoqu\w+|gr[âa]ce|donc|fonction\w*|permet\w*|sert|afin|d[ée]pend\w*|raison\w*)\b/), de: U(/\b(?:weil|da|wegen|durch|ursache\w*|verursach\w+|f[üu]hrt|dadurch|daher|funktion\w*|erm[öo]glich\w+|dient|damit|aufgrund|grund|bewirk\w+|entsteh\w+)\b/), nl: U(/\b(?:omdat|doordat|door|oorza\w+|veroorza\w+|vanwege|waardoor|daardoor|dus|functie\w*|zorgt|dient|zodat|leidt|ontsta\w+)\b/), pt: U(/\b(?:porque|pois|devid\w+|caus\w+|provoca\w*|gra[çc]as|portanto|fun[çc]\w+|permit\w+|serv\w+|para que|depend\w+|raz[ãa]o|raz[õo]es)\b/) };
  const NOMI = ['voce', 'copre', 'passo', 'cos', 'primo', 'posto', 'perche', 'testa', 'legge', 'campata'];
  /** i passi candidati, con gli indizi in v (stesso ordine di NOMI) */
  async function passi(testo, l, dati) {
    if (!I[l]) return null; const { voci, idf } = cerca(testo, l); if (!voci.length) return null; let tot = 0; for (const x of idf.values()) tot += x || 6; const copre = r => { let s = 0; for (const w of r) s += idf.get(w) || 0; return s / (tot + 1e-6); }, X = [];
    for (const [r, x] of voci.entries()) { const v = await voce(x.a, l), t = new Set(radici(v.t)); for (const f of finestre(v)) { const b = new Set(radici(f.b)), h = new Set(radici(f.h)), n = (f.b.match(SEGNI[l]) || []).length; X.push({ x, r, t: v.t, f, v: [x.s / voci[0].s, copre(new Set([...b, ...h, ...t])), copre(b), 0, f.k ? 0 : 1, Math.log1p(f.k), n ? 1 : 0, copre(h), 0, 0] }); } }
    const s0 = c => c.v.reduce((s, y, i) => s + y * W[NOMI[i]], 0); X.sort((a, b) => s0(b) - s0(a)); X.length = Math.min(X.length, P.passi); const Q = dati && dati.Q || await J.capisci(testo), D = root.JoiGettoni.dividi, n = J.nfkc;
    const R = await J.M.corri('trovatore', X.map(c => [0, ...D(n(c.t) + (c.f.h ? ' (' + n(c.f.h) + ')' : '') + ' :').ids.slice(0, 20), ...D(n(c.f.b), 170).ids, 2]), true), dim = J.V.dim; R.forEach((r, k) => { let s = 0, q = 0; for (let i = 0; i < dim; i++) { s += r[i] * Q.v[i]; q += r[i] * r[i]; } X[k].v[3] = s / Math.sqrt(q); }); for (const c of X) c.s = s0(c); X.sort((a, b) => b.s - a.s);
    // il lettore, addestrato a dire se un brano risponde, rilegge i primi
    const Y = X.slice(0, P.letti); if (Y.length) { const c = await root.JoiRisposta.leggi(testo, Y.map(c => ({ t: c.t, b: c.f.b }))); for (const y of c) { const x = Y[y.p]; if (!x.v[8] || y.s > x.v[9]) { x.v[8] = y.h; x.v[9] = y.s; } } for (const c of Y) c.s = s0(c); Y.sort((a, b) => b.s - a.s); return Y.concat(X.slice(P.letti)); } return X;
  }
  async function spiega(testo, l, dati) {
    const X = await passi(testo, l, dati); if (!X || !X.length) return null; const m = X[0];
    return { testo: m.f.b, titolo: m.t, s: m.s, v: m.v, url: 'https://' + l + '.wikipedia.org/wiki/' + encodeURIComponent(m.t.replace(/ /g, '_')), X };
  }
  root.JoiVoci = { P, W, NOMI, chiede, usa, cerca, voce, finestre, passi, spiega, radici, impronta, I };
})(typeof window !== 'undefined' ? window : globalThis);
