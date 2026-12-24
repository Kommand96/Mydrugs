/* Joi 6.5.9 — risposta659.js: dai brani letti alla risposta, nella lingua della domanda, con una fiducia tarata. GPL-3.0. */
(function (root) {
  'use strict';
  const J = root.JoiLettura, S = () => root.JoiSFT, LG = J.LINGUE, NIENTE = -32768, LOC = { it: 'it-IT', en: 'en-US', es: 'es-ES', fr: 'fr-FR', de: 'de-DE', nl: 'nl-NL', pt: 'pt-PT' };
  let K = null; const MAXT = 240, MAXQ = 40, LUNGA = 18, PER = 4;
  // ---------- lettura ----------
  function codifica(q, p) { const D = root.JoiGettoni.dividi, t = D(p.t + ' :').ids.slice(0, 16), b = D(p.b, MAXT - q.length - t.length - 4); return { ids: [0, ...q, 2, 2, ...t, ...b.ids, 2], o: q.length + 3 + t.length, n: b.ids.length, a: b.a, z: b.z }; }
  async function leggi(domanda, pp, chi = 'lettore') {
    const q = root.JoiGettoni.dividi(J.nfkc(domanda)).ids.slice(0, MAXQ), X = pp.map(p => codifica(q, p)), R = await J.M.corri(chi, X.map(x => x.ids), false), c = [];
    R.forEach((r, k) => {
      const x = X[k], n = x.n, s = new Float32Array(n), e = new Float32Array(n), h = r[2]; for (let i = 0; i < n; i++) { s[i] = r[(x.o + i) * 4]; e[i] = r[(x.o + i) * 4 + 1]; }
      const top = v => Array.from(v.keys()).sort((a, b) => v[b] - v[a] || a - b).slice(0, 12), z = []; const fi = top(e); for (const i of top(s)) for (const j of fi) if (j >= i && j < i + LUNGA) z.push([s[i] + e[j], i, j]); z.sort((a, b) => b[0] - a[0]);
      for (const [v, i, j] of z.slice(0, PER)) { const a = x.a[i], b = x.z[j]; c.push({ s: v, h, p: k, a, z: b, x: pp[k].b.slice(a, b) }); }
    });
    return c;
  }
  // ---------- dal testo inglese alla cosa nominata ----------
  const MESI = 'january february march april may june july august september october november december'.split(' '), PAROLE = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split(' ');
  const vicini = (a, b) => { const G = J.G; if (a < G.N) for (let f = G.off[a]; f < G.off[a + 1]; f++) if ((G.ko[f] & 3) === 0 && G.x[f] === b) return true; if (b < G.N) for (let f = G.off[b]; f < G.off[b + 1]; f++) if ((G.ko[f] & 3) === 0 && G.x[f] === a) return true; return false; };
  function risolvi(x, ctx) {
    const t = x.replace(/^(?:the|a|an)\s+/i, '').replace(/[’']s$/, ''), o = new Map(); for (const y of new Set([x, t])) { const k = S().gettoni(y).join(' '); if (k.length > 1) J.trovaNome(k, 'en', (e, r) => { if (!o.has(e) || r < o.get(e)) o.set(e, r); }); }
    let m = null; for (const [e, r] of o) { const s = Math.log1p(J.G.noto[e]) - 1.2 * r + (ctx !== undefined && ctx !== e && vicini(ctx, e) ? 4 : 0); if (!m || s > m.s) m = { e, s, r }; } return m;
  }
  const num = (v, l) => new Intl.NumberFormat(LOC[l], { maximumFractionDigits: Math.abs(v) >= 1000 ? 0 : Math.abs(v) >= 1 ? 2 : 6, useGrouping: Math.abs(v) >= 1000 ? 'always' : false }).format(v);
  const AC = [' a.C.', ' BC', ' a. C.', ' av. J.-C.', ' v. Chr.', ' v.Chr.', ' a.C.'];
  function data(y, md, p, l) {
    const a = Math.abs(y), m = Math.floor(md / 100), g = md % 100, ac = y < 0 ? AC[LG.indexOf(l)] : ''; if (p >= 10 && m) { const d = new Date(Date.UTC(2000, m - 1, g || 1)); d.setUTCFullYear(a); return new Intl.DateTimeFormat(LOC[l], { ...(p >= 11 && g ? { day: 'numeric' } : {}), month: 'long', year: 'numeric', timeZone: 'UTC' }).format(d) + ac; }
    if (p === 7) { const s = Math.ceil(a / 100), R = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI'][s] || s; return { it: `${R} secolo`, en: `${s}th century`, es: `siglo ${R}`, fr: `${R}e siècle`, de: `${s}. Jahrhundert`, nl: `${s}e eeuw`, pt: `século ${R}` }[l] + ac; } return a + ac;
  }
  const TEMPO = { '@giorni': ['giorni', 'days', 'días', 'jours', 'Tage', 'dagen', 'dias'], '@anni': ['anni', 'years', 'años', 'ans', 'Jahre', 'jaar', 'anos'], '@ore': ['ore', 'hours', 'horas', 'heures', 'Stunden', 'uur', 'horas'], '@minuti': ['minuti', 'minutes', 'minutos', 'minutes', 'Minuten', 'minuten', 'minutos'], '@mesi': ['mesi', 'months', 'meses', 'mois', 'Monate', 'maanden', 'meses'], '@settimane': ['settimane', 'weeks', 'semanas', 'semaines', 'Wochen', 'weken', 'semanas'], '@anni luce': ['anni luce', 'light years', 'años luz', 'années-lumière', 'Lichtjahre', 'lichtjaar', 'anos-luz'], '@UA': ['UA', 'AU', 'UA', 'UA', 'AE', 'AE', 'UA'] };
  const DOLLARI = { 'United States dollar': ['dollari', 'dollars', 'dólares', 'dollars', 'Dollar', 'dollar', 'dólares'], 'euro': ['euro', 'euros', 'euros', 'euros', 'Euro', 'euro', 'euros'], 'pound sterling': ['sterline', 'pounds sterling', 'libras esterlinas', 'livres sterling', 'Pfund Sterling', 'pond sterling', 'libras esterlinas'] };
  const UNITA = Object.assign(Object.create(null), { metre: ['metri', 'metres', 'metros', 'mètres', 'Meter', 'meter', 'metros'], kilometre: ['chilometri', 'kilometres', 'kilómetros', 'kilomètres', 'Kilometer', 'kilometer', 'quilômetros'], centimetre: ['centimetri', 'centimetres', 'centímetros', 'centimètres', 'Zentimeter', 'centimeter', 'centímetros'], mile: ['miglia', 'miles', 'millas', 'miles', 'Meilen', 'mijl', 'milhas'], foot: ['piedi', 'feet', 'pies', 'pieds', 'Fuß', 'voet', 'pés'], inch: ['pollici', 'inches', 'pulgadas', 'pouces', 'Zoll', 'inch', 'polegadas'], kilogram: ['chilogrammi', 'kilograms', 'kilogramos', 'kilogrammes', 'Kilogramm', 'kilogram', 'quilogramas'], pound: ['libbre', 'pounds', 'libras', 'livres', 'Pfund', 'pond', 'libras'], tonne: ['tonnellate', 'tonnes', 'toneladas', 'tonnes', 'Tonnen', 'ton', 'toneladas'], people: ['persone', 'people', 'personas', 'personnes', 'Menschen', 'mensen', 'pessoas'], episode: ['episodi', 'episodes', 'episodios', 'épisodes', 'Folgen', 'afleveringen', 'episódios'], season: ['stagioni', 'seasons', 'temporadas', 'saisons', 'Staffeln', 'seizoenen', 'temporadas'], time: ['volte', 'times', 'veces', 'fois', 'Mal', 'keer', 'vezes'], day: TEMPO['@giorni'], year: TEMPO['@anni'], hour: TEMPO['@ore'], minute: TEMPO['@minuti'], month: TEMPO['@mesi'], week: TEMPO['@settimane'], dollar: DOLLARI['United States dollar'], 'square kilometre': ['chilometri quadrati', 'square kilometres', 'kilómetros cuadrados', 'kilomètres carrés', 'Quadratkilometer', 'vierkante kilometer', 'quilômetros quadrados'], 'square mile': ['miglia quadrate', 'square miles', 'millas cuadradas', 'miles carrés', 'Quadratmeilen', 'vierkante mijl', 'milhas quadradas'] });
  const SIGLE = { m: 'metre', km: 'kilometre', cm: 'centimetre', mi: 'mile', ft: 'foot', feet: 'foot', in: 'inch', inches: 'inch', kg: 'kilogram', lb: 'pound', lbs: 'pound' }, unita = w => { w = w.toLowerCase().trim(); return SIGLE[w] || (w = w.replace(/meter/, 'metre'), UNITA[w] ? w : UNITA[w.replace(/s$/, '')] ? w.replace(/s$/, '') : ''); };
  /** valore di un fatto nella lingua l; r < 0: il soggetto invece dell'oggetto */
  function valore(f, rel, l) {
    const G = J.G, i = LG.indexOf(l); if (f < 0) return String(-f - 1); if (rel < 0) return J.nome(G.sog[f], l); const k = G.ko[f] & 3, x = G.x[f]; if (k === 0) return J.nome(x, l); if (k === 3) return G.st(x); if (k === 2) return data(G.dy[x], G.dm[x], G.dp[x], l);
    const u = G.unita[G.qu[x]], t = TEMPO[u] ? TEMPO[u][i] : DOLLARI[u.slice(1)] ? DOLLARI[u.slice(1)][i] : u.replace(/^§/, ''); return num(G.qv[x], l) + (t ? '\u00a0' + t : '');
  }
  function traduci(x, l, ctx) {   // parole inglesi del brano -> lingua della domanda: date, numeri, nomi
    let m; const t = x.trim().replace(/^[\s"“”'‘(\[]+|[\s"“”'’)\].,;:]+$/g, ''), mm = '(' + MESI.join('|') + ')';
    if (m = t.match(new RegExp(`^${mm} (\\d{1,2})(?:st|nd|rd|th)?,? (\\d{3,4})$`, 'i'))) return { t: data(+m[3], (MESI.indexOf(m[1].toLowerCase()) + 1) * 100 + +m[2], 11, l), y: +m[3] }; if (m = t.match(new RegExp(`^(\\d{1,2}) ${mm},? (\\d{3,4})$`, 'i'))) return { t: data(+m[3], (MESI.indexOf(m[2].toLowerCase()) + 1) * 100 + +m[1], 11, l), y: +m[3] }; if (m = t.match(new RegExp(`^${mm},? (\\d{3,4})$`, 'i'))) return { t: data(+m[2], (MESI.indexOf(m[1].toLowerCase()) + 1) * 100, 10, l), y: +m[2] };
    if (/^\d{1,4}$/.test(t)) return { t, n: +t }; if (PAROLE.includes(t.toLowerCase())) return { t: String(PAROLE.indexOf(t.toLowerCase())), n: PAROLE.indexOf(t.toLowerCase()) }; if (l === 'en') { const r = /^[A-Z0-9]/.test(t) ? risolvi(t, ctx) : null, q = r ? null : t.match(/^[$£€]?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?: (million|billion))?/); return { t, e: r ? r.e : undefined, n: q ? +q[1].replace(/,/g, '') * ({ million: 1e6, billion: 1e9 }[q[2]] || 1) : undefined }; }
    if (m = t.match(/^(?:about |around |approximately |over |nearly |almost )?([$£€])?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?:[ -](million|billion|trillion|percent)\b|(%))?(?:[ -]([a-z ]{1,24}))?(?: ?\(.*)?$/i)) {
      const v = +m[2].replace(/,/g, ''), w = (m[3] || m[4] || '').toLowerCase(), MI = { million: ['milioni', '', 'millones', 'millions', 'Millionen', 'miljoen', 'milhões', 1e6], billion: ['miliardi', '', 'mil millones', 'milliards', 'Milliarden', 'miljard', 'mil milhões', 1e9], trillion: ['mila miliardi', '', 'billones', 'billions', 'Billionen', 'biljoen', 'trilhões', 1e12] }, i = LG.indexOf(l), u = m[5] ? unita(m[5]) : '', $ = m[1] ? { $: DOLLARI['United States dollar'], '£': DOLLARI['pound sterling'], '€': DOLLARI.euro }[m[1]] : null;
      return { t: num(v, l) + (MI[w] ? ' ' + MI[w][i] : w ? ' %' : '') + (u || m[5] || $ ? (MI[w] ? { it: ' di', es: ' de', fr: ' de', pt: ' de' }[l] || '' : '') + ' ' + (u ? UNITA[u][i] : m[5] ? m[5].trim() : $[i]) : ''), n: v * (MI[w] ? MI[w][7] : 1) };
    }
    const r = risolvi(t, ctx); if (r) return { t: J.nome(r.e, l), e: r.e }; return { t };
  }
  const norma = t => S().normalizza(t).replace(/[^\p{L}\p{N}\s]/gu, ' ').split(/\s+/).filter(w => w && !/^(the|a|an)$/.test(w)).join(' ');
  const nk = v => 'n' + +v.toPrecision(4);   // 8848,86 e 8849 sono lo stesso numero
  /** mette insieme le campate che dicono la stessa cosa */
  function unisci(c, pp, l) {
    let m = -1e9; for (const x of c) { x.v = x.s + x.h; if (x.v > m) m = x.v; } let Zs = 0; for (const x of c) Zs += x.w = Math.exp(x.v - m); const o = new Map(), te = new Map();
    for (const x of c.sort((a, b) => b.v - a.v)) {
      const p = pp[x.p]; let ch, d; if (x.w / Zs < 1e-4) break;
      if (p.tipo === 'scheda') { const ff = p.sp.filter(([a, z]) => a < x.z && x.a < z); if (!ff.length) continue; const [a, z, f, rel] = ff[0]; if (ff.length > 6) continue; d = { ff: ff.map(y => [y[2], y[3]]), t: [...new Set(ff.map(y => valore(y[2], y[3], l)))].join(', ') }; const G = J.G, e = f < 0 ? -1 : rel < 0 ? G.sog[f] : (G.ko[f] & 3) === 0 ? G.x[f] : -1; if (e >= 0 && ff.length === 1) d.e = e; const k = f < 0 || rel < 0 || ff.length > 1 ? 0 : G.ko[f] & 3; ch = d.e !== undefined ? 'e' + d.e : f < 0 ? 'n' + (-f - 1) : k === 1 ? nk(G.qv[G.x[f]]) : k === 2 && G.dp[G.x[f]] === 9 ? 'n' + G.dy[G.x[f]] : norma(ff.length === 1 ? p.b.slice(a, z) : x.x); }
      else { d = traduci(x.x, l, p.e); ch = d.e !== undefined ? 'e' + d.e : d.n !== undefined ? nk(d.n) : norma(x.x); }
      if (!d.t || !ch) continue; const ct = norma(d.t);
      // la stessa cosa: stessa entità o stesso numero, stesse parole, oppure un'altra campata sovrapposta nello stesso brano
      let g = o.get(ch) || te.get(ct); if (!g && p.tipo !== 'scheda') for (const y of o.values()) if (y.m.p === x.p && y.m.a < x.z && x.a < y.m.z) { g = y; break; }
      if (g) { g.w += x.w; g.pp.add(x.p); } else { g = { ...d, ch, w: x.w, m: x, pp: new Set([x.p]), en: x.x }; o.set(ch, g); } if (!te.has(ct)) te.set(ct, g);
    }
    const g = [...o.values()].sort((a, b) => b.w - a.w); for (const x of g) x.prob = x.w / Zs; return g;
  }
  // ---------- due letture: il lettore piccolo legge tutto, il grande rilegge i brani migliori ----------
  const RILEGGE = 8;
  /** i brani che il lettore piccolo trova più promettenti */
  function migliori(c, quanti = RILEGGE) { const m = new Map(); for (const x of c) { const v = x.s + x.h, y = m.get(x.p); if (y === undefined || v > y) m.set(x.p, v); } return [...m].sort((a, b) => b[1] - a[1] || a[0] - b[0]).slice(0, quanti).map(x => x[0]); }
  /** risposte del grande e del piccolo insieme: prob = quota del grande, prob1 = quota del piccolo; restano le prime del grande più le prime due del piccolo */
  function insieme(grande, piccolo, quante = 8) {
    const st = new Map(piccolo.map(y => [y.ch, y])), te = new Map(piccolo.map(y => [norma(y.t), y])), o = []; for (const y of grande.slice(0, quante)) { const z = st.get(y.ch) || te.get(norma(y.t)); o.push({ ...y, prob1: z ? z.prob : 0, m1: z ? z.m : null, pp1: z ? z.pp : null, sg: 1 }); }
    const gia = new Set(o.map(y => y.ch)), gt = new Set(o.map(y => norma(y.t))); let n = 0; for (const y of piccolo) { if (n >= 2) break; if (gia.has(y.ch) || gt.has(norma(y.t))) continue; n++; o.push({ ...y, prob1: y.prob, m1: y.m, pp1: y.pp, prob: 0, sg: 0 }); } return o;
  }
  /** domanda (e risposta del modulo dei fatti, se c'è) -> { g: risposte in ordine di fiducia (f = probabilità che sia giusta), pp: ciò che è stato letto } */
  async function rispondi(domanda, l, fatti = null) {
    const x = await J.prepara(domanda, l), c1 = await leggi(domanda, x.pp), g1 = unisci(c1, x.pp, l), due = J.M.ha ? J.M.ha('lettoreg') : false; let g = g1.map(y => ({ ...y, prob1: y.prob, m1: y.m, pp1: y.pp, sg: 1 }));
    if (due) { const k = migliori(c1), c2 = (await leggi(domanda, k.map(i => x.pp[i]), 'lettoreg')).map(y => ({ ...y, p: k[y.p] })); g = insieme(unisci(c2, x.pp, l), g1); } if (!g.length) return null;
    const conf = root.JoiConfronti && root.JoiConfronti.M ? root.JoiConfronti.confronta(domanda, l) : null; return { ...x, conf, g: root.JoiScelta.scegli(g, x, domanda, l, conf, fatti) };
  }
  root.JoiRisposta = { leggi, unisci, migliori, insieme, rispondi, traduci, valore, risolvi, norma, codifica, data, num, RILEGGE };
})(typeof window !== 'undefined' ? window : globalThis);
