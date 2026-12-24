/* Joi 6.5.8 — fatti658.js: fatti precisi di Wikidata in sette lingue. GPL-3.0.
 * Domanda -> (entità, intenzione): il nome dell'entità si cerca fra nomi e altri nomi di Wikidata, l'intenzione la riconosce un classificatore addestrato (vere/strumenti/classifica.py)
 * su domande umane di MKQA (Apple, CC BY-SA 3.0), Mintaka (Amazon, CC BY 4.0) e modelli tradotti con OPUS-MT (CC BY 4.0). Se l'una o l'altra manca, o la fiducia è bassa, non risponde.
 * Fatti e nomi: Wikidata, CC0, letti dalle tabelle permutans/wikidata-* su Hugging Face. Nessun testo delle domande sta nella pagina. */
(function (root) {
  'use strict';
  const S = () => root.JoiSFT, LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'], td = new TextDecoder(), SEGNO = 'xentx';
  let F = null, M = null, carico = null; const nomi = {}, inCorso = {}; const stato = { usi: 0, ultimo: null, usato: null };
  function testa(u8) { const n = new DataView(u8.buffer, u8.byteOffset, 4).getUint32(0, true); return [JSON.parse(td.decode(u8.subarray(4, 4 + n))), (4 + n + 7) & ~7]; }
  function lettore(u8, o) { return (T, n) => { const a = new T(n), b = n * T.BYTES_PER_ELEMENT; new Uint8Array(a.buffer).set(u8.subarray(o, o + b)); o = (o + b + 7) & ~7; lettore.fine = o; return a; }; }
  function usaFatti(u8) {
    const [m, o] = testa(u8), r = lettore(u8, o);
    F = { ...m, off: r(Uint32Array, m.N + 1), x: r(Uint32Array, m.F), qa: r(Float64Array, m.Q), qid: r(Uint32Array, m.M), ta: r(Int32Array, m.T), tm: r(Uint16Array, m.T), qy: r(Int16Array, m.Q), p: r(Uint8Array, m.F), k: r(Uint8Array, m.F), qu: r(Uint8Array, m.Q), tp: r(Uint8Array, m.T), noto: r(Uint8Array, m.N) }; F.ip = new Map(m.prop.map((p, i) => [p, i])); return F;
  }
  function usaIntenti(u8) { const [m, o] = testa(u8); M = { ...m, W: new Int8Array(u8.buffer, u8.byteOffset + o, m.D * m.classi.length) }; return M; }
  function usaNomi(l, u8) { const [m, o] = testa(u8), r = lettore(u8, o), n = { ...m, h: r(Uint32Array, m.n), e: r(Uint32Array, m.n), c: r(Uint16Array, m.n) }; n.lab = td.decode(u8.subarray(lettore.fine, lettore.fine + m.testo)).split('\n'); n.vu = new Set(m.vuote); n.note = new Set([...m.vuote, ...m.note]); return (nomi[l] = n); }
  function prepara(l) {
    if (!carico) carico = Promise.all([S().blocco('j658_fatti'), S().blocco('j658_intenti')]).then(([a, b]) => { usaFatti(a); usaIntenti(b); }, e => { carico = null; throw e; });
    if (!nomi[l] && !inCorso[l]) inCorso[l] = S().blocco('j658_nomi_' + l).then(u => usaNomi(l, u)).finally(() => { delete inCorso[l]; });
    return Promise.all([carico, inCorso[l]]);
  }
  // entità con quel nome: [indice, altroNome]
  function trova(l, k) {
    const N = nomi[l], h = S().fnv(k) >>> 0, c = S().fnv('z|' + k) & 0xffff, o = []; let a = 0, b = N.n; while (a < b) { const m = (a + b) >> 1; if (N.h[m] < h) a = m + 1; else b = m; }
    for (; a < N.n && N.h[a] === h; a++) if (N.c[a] === c) o.push([N.e[a] & 0x7fffffff, N.e[a] >>> 31]); return o;
  }
  const senzaApo = w => { const i = w.indexOf("'"); return i > 0 && i < 6 && i < w.length - 2 ? w.slice(i + 1) : w; }, senzaS = w => w.replace(/'s?$/, '');
  function classi(g) {
    const f = S().caratteristiche(g.join(' ')), C = M.classi.length, z = new Float64Array(C); for (const j of f) { const o = (j % M.D) * C; for (let c = 0; c < C; c++) z[c] += M.W[o + c]; }
    const w = M.sc / Math.sqrt(Math.max(f.length, 1)); let m = -1e9; for (let c = 0; c < C; c++) { z[c] = z[c] * w + M.b[c]; if (z[c] > m) m = z[c]; } let s = 0; for (let c = 0; c < C; c++) s += z[c] = Math.exp(z[c] - m); for (let c = 0; c < C; c++) z[c] /= s; return z;
  }
  function valori(e, p) { const i = F.ip.get(p), o = []; if (i === undefined || e >= F.N) return o; for (let a = F.off[e]; a < F.off[e + 1]; a++) if (F.p[a] === i) o.push(a); return o; }
  // «il primo», «l'ultimo», «nel 1989»: Wikidata qui ha solo il valore attuale o unico, quindi non si risponde
  const ORDINE = /^(prim[oaie]|second[oaie]|terz[oaie]|ultim[oaie]|precedent[ei]|prossim[oaie]|first|second|third|last|next|previous|former|latest|oldest|youngest|primer[oa]?s?|segund[oa]s?|tercer[oa]?|ultim[oa]s?|proxim[oa]s?|anterior(?:es)?|premiere?s?|deuxieme|seconde?|troisieme|derniere?s?|prochaine?|precedente?|erste[rnms]?|zweite[rnms]?|dritte[rnms]?|letzte[rnms]?|nachste[rnms]?|vorherige[rnms]?|eerste|tweede|derde|laatste|volgende|vorige|primeir[oa]s?|terceir[oa]s?|\d+(?:st|nd|rd|th|o|a|e|er|eme|\.)?)$/;
  // c = classificatore, con = parole piene nel nome, no = notorietà, rel = quanto è meno noto dell'omonimo più noto, alias = altro nome, j = proprietà di ripiego, ign = parole della domanda che nessuno spiega («chi interpreta NOVA in…»)
  const punti = (q, P) => q.c + P.len * Math.log(1 + q.con) + P.noto * Math.log(1 + q.no) - P.rel * q.rel - P.alias * q.alias - .1 * q.j - P.ign * q.ign;
  // «la città più popolosa di…», «the largest…»: serve un confronto fra entità, che qui non si fa (tranne la cima più alta)
  const SUPER = /^(piu|meno|maggior[ei]?|minor[ei]?|most|least|\w{3,}(?:gest|iest|hest|dest|test)|mas|menos|mayor(?:es)?|menor(?:es)?|plus|moins|meist\w*|groß?ss?te[rnms]?|großte[rnms]?|kleinste[rnms]?|langste[rnms]?|grootste|meeste|kleinste|langste|mais|maior(?:es)?)$/, SI_SUPER = new Set(['cima', 'profondita', 'opere', 'genere']), RUOLO = new Set(['cast']);
  // 6.5.9: chi ha SCRITTO una canzone non è chi la canta («Qui a écrit la chanson "Here Comes the Sun"?»: George Harrison, non «The Beatles»), e chi ha scritto un libro non è chi ha fatto la musica del film
  const nudo = s => ' ' + s.normalize('NFD').replace(/\p{M}/gu, '') + ' ', SCRITTO = / (?:scritt[oaie]|scrisse|scrive|scrivere|composto|composta|compose|wrote|written|writes?|writer|composed|composer|ecrite?s?|ecrivit|composee?s?|escribio|escrit[oa]s?|escribe|compuso|compuest[oa]|schreef|schreven|geschreven|schrieb|schrieben|geschrieben|komponierte?|gecomponeerd|componeerde|escreveu|compos) /, MUSICA = / (?:canzon[ei]|musica|musiche|colonna|brano|inno|songs?|music|soundtrack|theme|score|hymn|anthem|cancion|tema|banda|himno|chanson|musique|bande|hymne|lied|liedes|lieds|musik|filmmusik|titelsong|liedje|nummer|muziek|cancao|trilha|hino) /;
  // «la montagna più alta nel paese più grande dell'Asia»: due superlativi sono due domande
  const DUE_SUPER = /(?: (?:piu|mas|mais|plus|most|\p{L}{3,}(?:gest|iest|hest|dest|test)|hochste\w?|gro(?:ss|ß)te\w?|langste\w?|kleinste\w?|tiefste\w?|hoogste|grootste|langste|kleinste|diepste|maior|mayor|menor|minor|maggior) .*){2}/u;
  function analizza(testo, l, tutte) {
    const N = nomi[l], P = M.pesi, g = S().gettoni(testo).slice(0, 30); let best = null; const T = [];
    for (let n = Math.min(9, g.length); n > 0; n--) for (let i = 0; i + n <= g.length; i++) {
      const o = g.slice(i, i + n), vv = new Set([o.join(' '), [senzaApo(o[0]), ...o.slice(1)].join(' '), [...o.slice(0, -1), senzaS(o[n - 1])].join(' '), n === 1 ? senzaS(senzaApo(o[0])) : '']); let cand = [];
      for (const k of vv) { if (k.length < 2 || n === 1 && N.vu.has(k) || /^\d{1,4}$/.test(k) || o.every(x => N.vu.has(senzaApo(x)))) continue; cand = cand.concat(trova(l, k)); } if (!cand.length) continue;
      const resto = g.slice(0, i).concat(g.slice(i + n)); if (resto.some(x => ORDINE.test(x))) continue;
      const z = classi([...g.slice(0, i), SEGNO, ...g.slice(i + n)]), con = o.filter(x => !N.vu.has(senzaApo(x))).length, max = Math.max(...cand.map(x => F.noto[x[0]])), ig = resto.filter(x => !N.note.has(x) && !N.note.has(senzaApo(x)));
      const su = resto.some(x => SUPER.test(x)), rn = nudo(resto.join(' ')), scritto = SCRITTO.test(rn), musica = MUSICA.test(rn), due = DUE_SUPER.test(rn), ca = M.classi.indexOf('cantante'), co = M.classi.indexOf('compositore'); if (scritto && musica) z[co] += z[ca];
      for (let c = 1; c < z.length; c++) {
        if (z[c] < .05) continue; const it = M.classi[c], pr = M.prop[it]; if (su && !SI_SUPER.has(it) || due || RUOLO.has(it) && ig.length || scritto && (it === 'cantante' || it === 'compositore' && !musica)) continue;
        for (const [e, alias] of cand) {
          let j = 0; for (; j < pr.length; j++) if (valori(e, pr[j]).length) break; if (j === pr.length || j && (it === 'cantante' || it === 'compositore')) continue;   // «chi canta» non è «chi ha composto»
          // «Akron, Ohio»: ciò che resta può essere il luogo in cui sta l'entità
          let ign = ig.length; if (ign) { const lu = new Set(); for (const p of ['P131', 'P17', 'P175', 'P50', 'P57']) for (const a of valori(e, p)) if (F.k[a] === 0) for (const w of S().gettoni(N.lab[F.x[a]] || '')) lu.add(w); ign = ig.filter(x => !lu.has(x) && !lu.has(senzaApo(x))).length; }
          const q = { e, it, p: it === 'altezza' && pr[j] === 'P2044' && valori(e, 'P2043').length && resto.some(x => /^(misura|mide|mesure|misst|meet|mede)$/.test(x)) ? 'P2043' : pr[j], prob: z[c], n, i, c: Math.log(z[c]), con, no: F.noto[e], rel: Math.log((1 + max) / (1 + F.noto[e])), alias, j, ign }; q.s = punti(q, P); if (!best || q.s > best.s) best = q; if (tutte) T.push(q);
        }
      }
    }
    return tutte ? T : best;
  }
  // ---------- forma della risposta ----------
  const TEMPO = { '@giorni': ['giorni', 'days', 'días', 'jours', 'Tage', 'dagen', 'dias'], '@anni': ['anni', 'years', 'años', 'ans', 'Jahre', 'jaar', 'anos'], '@ore': ['ore', 'hours', 'horas', 'heures', 'Stunden', 'uur', 'horas'], '@minuti': ['minuti', 'minutes', 'minutos', 'minutes', 'Minuten', 'minuten', 'minutos'], '@mesi': ['mesi', 'months', 'meses', 'mois', 'Monate', 'maanden', 'meses'], '@settimane': ['settimane', 'weeks', 'semanas', 'semaines', 'Wochen', 'weken', 'semanas'], '@anni luce': ['anni luce', 'light-years', 'años luz', 'années-lumière', 'Lichtjahre', 'lichtjaar', 'anos-luz'], '@UA': ['UA', 'AU', 'UA', 'UA', 'AE', 'AE', 'UA'] };
  const AC = [' a.C.', ' BC', ' a. C.', ' av. J.-C.', ' v. Chr.', ' v.Chr.', ' a.C.'], CIRCA = ['circa ', 'around ', 'hacia ', 'vers ', 'um ', 'rond ', 'cerca de '], ETA = ['età: {n} anni', 'age: {n}', 'edad: {n} años', 'âge : {n} ans', 'Alter: {n} Jahre', 'leeftijd: {n} jaar', 'idade: {n} anos'], SEC = ['secolo', 'century', 'siglo', 'siècle', 'Jahrhundert', 'eeuw', 'século'];
  const LOC = { it: 'it-IT', en: 'en-US', es: 'es-ES', fr: 'fr-FR', de: 'de-DE', nl: 'nl-NL', pt: 'pt-PT' };
  function data(i, l) {
    const y = F.ta[i], a = Math.abs(y), m = Math.floor(F.tm[i] / 100), g = F.tm[i] % 100, p = F.tp[i], k = LINGUE.indexOf(l), ac = y < 0 ? AC[k] : '';
    if (p >= 10 && m) { const d = new Date(Date.UTC(2000, m - 1, g || 1)), o = p >= 11 && g ? { day: 'numeric', month: 'long' } : { month: 'long' }; d.setUTCFullYear(a); return new Intl.DateTimeFormat(LOC[l], { ...o, year: 'numeric', timeZone: 'UTC' }).format(d) + ac; }
    if (p === 7) { const s = Math.ceil(a / 100), R = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI'][s] || s; return { it: R + ' ' + SEC[0], en: s + (s % 10 === 1 && s !== 11 ? 'st' : s % 10 === 2 && s !== 12 ? 'nd' : s % 10 === 3 && s !== 13 ? 'rd' : 'th') + ' century', es: SEC[2] + ' ' + R, fr: R + (s === 1 ? 'er ' : 'e ') + SEC[3], de: s + '. ' + SEC[4], nl: s + 'e ' + SEC[5], pt: SEC[6] + ' ' + R }[l] + ac; }
    if (p < 9) return CIRCA[k] + (a >= 10000 ? new Intl.NumberFormat(LOC[l]).format(a) : a) + ac; return a + ac;
  }
  const num = (x, l) => { const a = Math.abs(x); return new Intl.NumberFormat(LOC[l], { maximumFractionDigits: a >= 1000 ? 0 : a >= 1 ? 2 : 6, useGrouping: a >= 1000 ? 'always' : false }).format(x); };
  function dice(a, l) {
    const x = F.x[a]; if (F.k[a] === 0) return nomi[l].lab[x] || ''; if (F.k[a] === 2) return data(x, l); if (F.k[a] === 3) return F.st[x];
    const u = F.unita[F.qu[x]], v = F.qa[x], t = TEMPO[u] ? TEMPO[u][LINGUE.indexOf(l)] : u; return num(v, l) + (t ? (/^°/.test(t) ? '\u00a0' : '\u00a0') + t : '') + (F.qy[x] ? ' (' + F.qy[x] + ')' : '');
  }
  const LISTA = new Set(['P31', 'P37', 'P47', 'P161', 'P40', 'P26', 'P166', 'P800', 'P106', 'P38', 'P112', 'P61', 'P50', 'P57', 'P86', 'P175', 'P170', 'P84', 'P398', 'P27', 'P30', 'P17', 'P136', 'P462', 'P186', 'P1346', 'P495', 'P127', 'P176', 'P178', 'P1034', 'P828', 'P780', 'P138', 'P1376', 'P35', 'P6', 'P169']);
  function rende(b, l) {
    const N = nomi[l], nome = N.lab[b.e]; let vv = valori(b.e, b.p), fr; if (!nome) return null;
    if (b.it === 'eta') {
      const n = valori(b.e, 'P569')[0], m = valori(b.e, 'P570')[0]; if (n === undefined) return null; const y = i => F.ta[F.x[i]], md = i => F.tm[F.x[i]], o = new Date(), a = m === undefined ? o.getFullYear() - y(n) - ((o.getMonth() + 1) * 100 + o.getDate() < md(n) ? 1 : 0) : y(m) - y(n) - (md(m) < md(n) ? 1 : 0); if (a < 0 || a > 125) return null;
      fr = nome + ', ' + ETA[LINGUE.indexOf(l)].replace('{n}', a) + ' (' + dice(n, l) + (m === undefined ? '' : ' – ' + dice(m, l)) + ').'; vv = [n]; return { testo: fr, vv };
    }
    const tx = [...new Set((LISTA.has(b.p) ? vv.slice(0, 8) : vv.slice(0, 1)).map(a => dice(a, l)).filter(Boolean))]; if (!tx.length) return null; let v = tx.join(', ');
    // un luogo più piccolo si completa col paese: «Louvre … Parigi, Francia»
    if (['P276', 'P131', 'P159', 'P19', 'P20'].includes(b.p)) { let c = valori(b.e, 'P17')[0]; if (c === undefined && F.k[vv[0]] === 0 && F.x[vv[0]] < F.N) c = valori(F.x[vv[0]], 'P17')[0]; const d = c === undefined ? '' : dice(c, l); if (d && !v.includes(d)) v += ' (' + d + ')'; }
    fr = nome + ', ' + N.prop[b.p] + ': ' + v + (/\.$/.test(v) ? '' : '.'); return { testo: fr, vv };
  }
  // ambiguità: chi è l'entità, se il nome è di più cose («Mercurio (pianeta)»)
  async function rispondi(testo, l) {
    stato.usato = null; if (!LINGUE.includes(l) || !testo || testo.length > 200) return null; await prepara(l); const b = analizza(testo, l); if (!b) return null; stato.ultimo = { nome: nomi[l].lab[b.e], it: b.it, prob: b.prob, s: b.s };
    if (b.s < M.pesi.soglia || M.solo_articolo.includes(b.it)) return null; const r = rende(b, l); if (!r) return null; stato.usi++;
    const u = { testo: r.testo, sentences: [r.testo], titolo: nomi[l].lab[b.e], url: 'https://www.wikidata.org/wiki/Q' + F.qid[b.e], tipo: 'fatto', intento: b.it, prob: b.prob, s: b.s, lingua: l, e: b.e, valori: r.vv, con: b.con, no: b.no, ign: b.ign, j: b.j, alias: b.alias ? 1 : 0 }; stato.usato = u; return u;
  }
  const grezzo = a => { const x = F.x[a]; return F.k[a] === 0 ? ['e', 'Q' + F.qid[x]] : F.k[a] === 1 ? ['n', F.qa[x]] : F.k[a] === 2 ? ['d', (F.ta[x] + '').padStart(4, '0') + '-' + String(Math.floor(F.tm[x] / 100)).padStart(2, '0') + '-' + String(F.tm[x] % 100).padStart(2, '0')] : ['s', F.st[x]]; };
  const linea = () => (F ? F.N.toLocaleString('it-IT') + ' entità, ' + F.F.toLocaleString('it-IT') + ' fatti · lingue lette: ' + (Object.keys(nomi).join(', ') || 'nessuna') : 'non ancora letti') + ' · risposte ' + stato.usi + (stato.ultimo ? ` · ultimo: «${stato.ultimo.nome}», ${stato.ultimo.it} (${stato.ultimo.prob.toFixed(2)})` : '');
  root.JoiFatti = { LINGUE, rispondi, analizza, punti, rende, prepara, usaFatti, usaIntenti, usaNomi, valori, grezzo, linea, stato, _F: () => F, _M: () => M, _nomi: nomi };
})(typeof window !== 'undefined' ? window : globalThis);
