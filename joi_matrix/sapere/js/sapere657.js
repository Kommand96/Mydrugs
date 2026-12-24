/* Joi 6.5.7 — sapere657.js: conoscenze avanzate in sette lingue, con comprensione dei concetti. GPL-3.0.
 * Codificatore doppio addestrato in sapere/strumenti/addestra_sapere.py (numpy, gradienti scritti a mano) su coppie supervisionate domanda -> articolo.
 *   domanda q = norm(H(domanda)·Wq + C(domanda)·Wk)      frase f = norm(H(frase)·Wl + C(frase)·Wkl)      articoli: vettori già calcolati
 *   H = parole, coppie, n-grammi (come JoiSFT); C = concetti di ConceptNet: perni inglesi condivisi dalle sette lingue e ambito del sapere
 * Attribuzioni (i blocchi j657_* ne sono opere derivate; testo abbreviato, mai riscritto):
 *   Wikipedia in it, en, es, fr, de, nl, pt, contributori di Wikipedia, CC BY-SA 4.0, letta da MixtureVitae-v1 (Ontocord, ODC-BY) — il titolo di ogni
 *   articolo sta nella banca e la risposta mostra titolo e indirizzo
 *   ConceptNet 5.7 (Speer, Chin, Havasi 2017), CC BY-SA 4.0 — https://conceptnet.io
 *   Stack Exchange (contributori), CC BY-SA 4.0: solo per addestrare, nessun testo nella pagina. Traduzioni: OPUS-MT (Univ. di Helsinki), CC BY 4.0
 * CC BY-SA 4.0 è compatibile a senso unico con la GPL-3.0. Dettagli: sapere/LEGGIMI.md nel repository degli strumenti. */
(function (root) {
  'use strict';
  const S = () => root.JoiSFT, LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'], D = 1 << 18;
  const banche = {}, inCorso = {}, tavole = {}; let M = null, caricando = null;
  const stato = { usato: null, ultimo: null, usi: 0, perLingua: {} };
  const td = new TextDecoder();

  // ---------- modello ----------
  function daBuffer(u8) {
    const lh = new DataView(u8.buffer, u8.byteOffset, 4).getUint32(0, true), meta = JSON.parse(td.decode(u8.subarray(4, 4 + lh))); let o = (4 + lh + 3) & ~3;
    const { d, k } = meta, E = new Int8Array(u8.buffer, u8.byteOffset + o, D * d); o += D * d;
    const cp = n => { const a = new Float32Array(n); new Uint8Array(a.buffer).set(u8.subarray(o, o + 4 * n)); o += 4 * n; return a; };
    const m = { meta, d, k, E, sc: cp(D), Wq: cp(d * k), Wk: cp(d * k), Wl: cp(d * k), Wkl: cp(d * k) }; if (meta.cancello) m.G = new Int8Array(u8.buffer, u8.byteOffset + o, D); return m;
  }
  const usaModello = m => (M = m);
  function prepara() { if (M) return Promise.resolve(M); if (!caricando) caricando = S().blocco('j657_modello').then(u => usaModello(daBuffer(u)), e => { caricando = null; throw e; }); return caricando; }
  function somma(f, W, out) {
    if (!f.length) return; const d = M.d, k = M.k, h = new Float32Array(d), w = 1 / Math.sqrt(f.length);
    for (const j of f) { const s = w * M.sc[j], o = j * d; for (let t = 0; t < d; t++) h[t] += s * M.E[o + t]; }
    for (let i = 0; i < d; i++) { const x = h[i], o = i * k; for (let j = 0; j < k; j++) out[j] += x * W[o + j]; }
  }
  function norma(v) { let s = 0; for (const x of v) s += x * x; s = Math.max(Math.sqrt(s), 1e-6); for (let i = 0; i < v.length; i++) v[i] /= s; return v; }

  // cancello: si chiede un sapere («perché il ghiaccio galleggia?») o si conversa («dove abiti?»)? Regressione logistica (strumenti/cancello.py)
  function cancello(testo) { const c = M.meta.cancello; if (!c) return 9; const f = S().caratteristiche(testo); let s = 0; for (const j of f) s += M.G[j % D]; return s * c.sc / Math.sqrt(Math.max(f.length, 1)) + c.b - c.s; }

  // ---------- concetti (identici a dati_sapere.py) ----------
  function concetti(testo, l) {
    const T = tavole[l], g = S().gettoni(testo).slice(0, 40), out = []; let i = 0;
    while (i < g.length) {
      let preso = 0;
      for (const n of [4, 3, 2, 1]) {
        if (i + n > g.length) continue;
        const k = g.slice(i, i + n).join(' ');
        if (n === 1 && (T.vuoteC.has(k) || Array.from(k).length < 3)) break;
        let v = T.t[k]; if (!v && n === 1 && k.includes("'")) v = T.t[k.slice(k.indexOf("'") + 1)];
        if (v) { out.push({ da: i, a: i + n, k, v }); preso = n; break; }
      }
      i += preso || 1;
    }
    return out;
  }
  function carConcetti(cc) {
    const f = [], h = S().fnv;
    for (const { v } of cc) { v[0].forEach((p, j) => { const x = h('k|' + p) % D; f.push(x); if (!j) f.push(x); }); if (v[1]) f.push(h('d|' + v[1]) % D); }
    return f;
  }
  function vettDomanda(testo, cc) { const q = new Float32Array(M.k); somma(S().caratteristiche(testo), M.Wq, q); if (M.meta.concetti) somma(carConcetti(cc), M.Wk, q); return norma(q); }
  function vettFrase(testo, l) { const q = new Float32Array(M.k); somma(S().caratteristiche(testo), M.Wl, q); if (M.meta.concetti) somma(carConcetti(concetti(testo, l)), M.Wkl, q); return norma(q); }

  // ---------- banca: testi, vettori, indice delle parole ----------
  const PAR = /\s*\([^)]*\)\s*$/;
  async function tavola(l) { if (!tavole[l]) usaTavola(l, JSON.parse(td.decode(await S().blocco('j657_concetti_' + l)))); return tavole[l]; }
  function usaTavola(l, j) { tavole[l] = { t: Object.assign(Object.create(null), j.t), vuote: new Set(j.vuote), vuoteC: new Set(j.vuoteC) }; return tavole[l]; }
  function banca(l) {
    if (banche[l]) return Promise.resolve(banche[l]);
    if (!inCorso[l]) inCorso[l] = (async () => { await Promise.all([prepara(), tavola(l)]); const j = JSON.parse(td.decode(await S().blocco('j657_banca_' + l))); return bancaDa(l, j, await S().blocco('j657_vett_' + l)); })().finally(() => { delete inCorso[l]; });
    return inCorso[l];
  }
  function bancaDa(l, j, u8) {
    const N = j.a.length, B = { A: j.a, V: new Int8Array(u8.buffer, u8.byteOffset, u8.byteLength), N, titoli: new Map() }, g1 = [], g2 = [];
    for (let i = 0; i < N; i++) {
      const [t, , ff] = j.a[i], nome = t.replace(PAR, ''), kt = S().gettoni(nome).join(' '); if (!B.titoli.has(kt)) B.titoli.set(kt, []); B.titoli.get(kt).push(i);
      g1.push(S().gettoni(t + ' ' + nome + ' ' + ff.slice(0, 3).map(x => x[1]).join(' '))); g2.push(S().gettoni(ff.slice(3).map(x => x[1]).join(' ')));
    }
    B.apertura = M && M.meta.pesi && !M.meta.pesi.bm && !root.JOI_TARATURA ? null : indice(g1); B.tutto = indice(g1.map((g, i) => g.concat(g2[i]))); banche[l] = B; return B;
  }
  function indice(GG) {
    const ind = new Map(), lun = new Float32Array(GG.length); let m = 0;
    GG.forEach((g, i) => { lun[i] = g.length; m += g.length; const c = new Map(); for (const x of g) { const p = senzaApo(x); c.set(p, (c.get(p) || 0) + 1); } for (const [w, n] of c) { let p = ind.get(w); if (!p) ind.set(w, p = []); p.push(i, n); } });
    m = m / GG.length || 1; return { ind, lun: lun.map(x => 1.2 * (0.25 + 0.75 * x / m)), N: GG.length };
  }
  const senzaApo = w => { const i = w.indexOf("'"); return i > 0 && i < 6 && i < w.length - 2 ? w.slice(i + 1) : w; };
  // BM25; le parole aggiunte dai concetti (sinonimi) pesano meno
  function bm25(B, pesi) {
    const s = new Float32Array(B.N);
    for (const [w, pe] of pesi) { const p = B.ind.get(w); if (!p) continue; const df = p.length / 2, idf = Math.log(1 + (B.N - df + 0.5) / (df + 0.5)) * pe; for (let z = 0; z < p.length; z += 2) { const tf = p[z + 1]; s[p[z]] += idf * tf * 2.2 / (tf + B.lun[p[z]]); } }
    return s;
  }
  function pesiParole(testo, l, cc, sin) {
    const T = tavole[l], w = new Map(); for (const g of S().gettoni(testo).slice(0, 40)) { const x = senzaApo(g); if (T.vuote.has(x)) continue; const p = T.vuoteC.has(x) ? 0.3 : 1; w.set(x, p); const v = T.t[x]; if (v && v[3]) for (const y of v[3].slice(0, 2)) if (!y.includes(' ') && !w.has(y) && !T.vuote.has(y)) w.set(y, 0.8 * p); }   // anche la forma base: «pipistrelli» -> pipistrello
    if (sin) for (const { v } of cc) for (const s of v[2].slice(0, 4)) for (const x of s.split(' ')) if (!w.has(x) && !T.vuote.has(x)) w.set(x, sin);
    return w;
  }
  const OPERA = /\b(film\w*|filme|band|banda|bande|gruppo|grupo|groupe|[aá]lbum|song|canzone|canci[oó]n|chanson|lied|company|empresa|azienda|entreprise|unternehmen|bedrijf|videogioco|videojuego|video ?games?|jeu vid[eé]o|computerspiel\w*|computerspel\w*|jogos? eletr[oô]nicos?|tv|series?|s[eé]ries?|fernsehserie|televisieserie|telenovela|rivista|revista|magazine?|book|libro|livre|livro|buch|boek|novel|novela|roman|romanzo|romance|short story|gamer|rapper|cantante|singer|musici[ae]n|charity|wrestler)\b/i;
  // le cinque prove di vicinanza: vettori, parole dell'apertura, parole di tutto l'articolo, titolo nominato, titolo raggiunto da un sinonimo di ConceptNet
  function parti(testo, l, sin) {
    const B = banche[l], cc = concetti(testo, l), q = vettDomanda(testo, cc), k = M.k, cos = new Float32Array(B.N), pp = pesiParole(testo, l, cc, sin), b = B.apertura ? bm25(B.apertura, pp) : new Float32Array(B.N), b2 = bm25(B.tutto, pp), qi = q.map(x => x / 127), tit = new Map(), titSin = new Map();
    for (let i = 0, o = 0; i < B.N; i++, o += k) { let c = 0; for (let j = 0; j < k; j++) c += qi[j] * B.V[o + j]; cos[i] = c; }
    let bm = 1e-6, bm2 = 1e-6; for (const x of b) if (x > bm) bm = x; for (const x of b2) if (x > bm2) bm2 = x;
    const g = S().gettoni(testo).slice(0, 40).map(senzaApo), vu = tavole[l].vuote, vc = tavole[l].vuoteC; 
    // quanto è specifico ciò che si nomina: «get» quasi niente, «tornado» tutto
    const raro = w => { const p = B.tutto.ind.get(w), df = p ? p.length / 2 : 1; return Math.min(1, Math.log(1 + B.N / df) / 5); }, base = g.map(x => { const v = tavole[l].t[x]; return v && v[3] && !v[3][0].includes(' ') ? v[3][0] : x; });
    for (let i = 0; i < g.length; i++) for (let n = Math.min(6, g.length - i); n > 0; n--) {
      const o = g.slice(i, i + n); if (n === 1 && (vu.has(o[0]) || o[0].length < 3) || n < g.length && o.every(x => vc.has(x))) continue;
      const f = Math.max(...o.map(raro)) * (1 + 0.1 * (n - 1)); for (const t of new Set([o.join(' '), base.slice(i, i + n).join(' ')])) for (const a of B.titoli.get(t) || []) tit.set(a, Math.max(tit.get(a) || 0, f));
    }
    // omonimi: «Universo (matematica)» vale meno di «Universo», a meno che la domanda nomini l'ambito
    for (const [a, f] of tit) { const m = /\(([^)]*)\)\s*$/.exec(B.A[a][0]); if (m && !S().gettoni(m[1]).some(x => g.includes(x))) tit.set(a, f * (OPERA.test(m[1]) ? 0.25 : 0.75)); }
    // sigle e nomi in maiuscolo («DIRE», «ICE») solo se scritti così
    for (const [a, f] of tit) { const t = B.A[a][0].replace(PAR, ''); if (t.length > 1 && t === t.toUpperCase() && t !== t.toLowerCase() && !testo.includes(t)) tit.set(a, f * 0.3); }
    const gt = S().gettoni(testo).slice(0, 40).map(senzaApo);
    for (const { da, a: fine, v } of cc) { const f = Math.max(...gt.slice(da, fine).map(raro)); v[2].forEach((t, r) => { for (const a of B.titoli.get(t) || []) titSin.set(a, Math.max(titSin.get(a) || 0, f / (1 + 0.3 * r))); }); }
    return { cc, q, cos, b, bm, b2, bm2, tit, titSin };
  }
  const punti = (P, c, b, bm, b2, bm2, n, r) => c + P.bm * b / (bm + P.bm0) + P.bt * b2 / (bm2 + P.bm0) + Math.max(P.tit * (n || 0), P.titSin * (r || 0));
  function cerca(testo, l, quanti = 5, escludi = -1) {
    const B = banche[l], P = M.meta.pesi, p = parti(testo, l, P.sin), top = [];
    for (let i = 0; i < B.N; i++) {
      if (i === escludi) continue; const s = punti(P, p.cos[i], p.b[i], p.bm, p.b2[i], p.bm2, p.tit.get(i), p.titSin.get(i)); if (top.length >= quanti && s <= top[top.length - 1].s) continue;
      let z = top.length; while (z > 0 && top[z - 1].s < s) z--; top.splice(z, 0, { i, s }); if (top.length > quanti) top.pop();
    }
    for (const t of top) { t.titolo = B.A[t.i][0]; t.nominato = p.tit.has(t.i) || p.titSin.has(t.i); } return { top, q: p.q, cc: p.cc, testo };
  }

  // ---------- che cosa si chiede ----------
  const TIPI = {
    causa: /\b(caus|perch[eé]|da cosa|come mai|come si form|why|why's|how (?:do|does|is|are) .*(?:form|happen)|por qu[eé]\b|por que|porque|c[oó]mo se (?:form|produ)|como se forma|pourquoi|provoqu|[àa] quoi est d|comment se form|ursach|wodurch|warum|wieso|weshalb|wie entsteh|entstehen|verursach|oorza|waardoor|waarom|veroorza|hoe ontsta|ontstaat|provoc|what makes)/i,
    sintomi: /\b(sintom|s[ií]ntom|symptom|symptôm|riconosc|reconoc|reconna[iî]t|reconhec|recogni[sz]e|erkennt|erkenn|herken|anzeichen|verschijnsel|signs of)/i,
    cura: /\b(cur[aei]\b|curar|tratta\b|si tratta (?!di)|terapi|treat|trata\b|tratam|soign|trait|behandel|behandl|therap|prevent|preven)/i,
    storia: /\b(stori|scopert|scopr|invent|histor|histór|discover|descubr|découv|geschicht|entdeck|geschieden|ontdek|descob|erfund|erfand|uitgevond)/i,
    uso: /\b(a cosa serve|a che serve|servono|si usa|usi\b|uso\b|applicaz|used for|uses?\b|applications?|para qu[eé] sirv|para que serv|\busos\b|aplicac|aplicaç|[àa] quoi ser|applications?|utilis|wof[uü]r|verwend|anwend|waarvoor|waar dient|gebruik|toepass)/i,
    funzione: /\b(come funzion|funziona|come fa(?:nno)?\b|cosa fa(?:nno)?\b|funzion|how do|how does|what do(?:es)? .* do\b|function|work\b|c[oó]mo funcion|qu[eé] hace|c[oó]mo se mant|c[oó]mo nos|funci[oó]n|funç|como é que|o que fa[zs]|comment fonction|que font|fonction|comment .*-t-il|wie funktion|was mach|funktion|wie sch[uü]tz|wie bleib|hoe werk|wat doen|functie|hoe bescherm|hoe blijv)/i,
    tipi: /\b(tipi|si classific|classifi|clasific|types? of|types\b|kinds of|tipos|quels types|arten von|welche arten|teilt man|soorten|ingedeeld)/i,
    proprieta: /\b(propriet|caratteristic|com'è fatt|propert|made of|structure|propied|caracter[ií]st|propried|propriét|caractérist|eigenschaft|aufgebaut|eigenschap|opgebouwd|composi)/i };
  function tipoDomanda(t) { for (const k of ['sintomi', 'cura', 'uso', 'storia', 'tipi', 'proprieta', 'causa', 'funzione']) if (TIPI[k].test(t)) return k; return ''; }

  function componi(r, i, l, tipo) {
    const [t, , ff] = banche[l].A[i], P = M.meta.pesi, T = tavole[l], B = banche[l], titolo = new Set(S().gettoni(t).map(senzaApo)), radice = w => w.length > 5 ? w.slice(0, 5) : w, rt = new Set([...titolo].map(radice));
    // parole della domanda oltre al titolo («respirano», «galleggia»): la frase che le contiene, o contiene un loro sinonimo, risponde meglio
    const chiave = []; let tot0 = 0; for (const [w, p] of pesiParole(r.testo, l, r.cc, 0.5)) { if (rt.has(radice(w)) || p <= 0.3) continue; const q = B.tutto.ind.get(w), idf = p * Math.log(1 + B.N / (q ? q.length / 2 : 1)); chiave.push([radice(w), idf]); if (p === 1) tot0 += idf; }
    const v = ff.map(([z, f], n) => { const x = vettFrase(f, l); let c = 0; for (let j = 0; j < M.k; j++) c += x[j] * r.q[j]; if (tot0) { const h = new Set(S().gettoni(f).map(y => radice(senzaApo(y)))); let o = 0; for (const [w, p] of chiave) if (h.has(w)) o += p; c += P.frase * Math.min(1, o / tot0); } return { n, f, s: c + (tipo && z === tipo ? P.tipo : 0) - P.pos * n / ff.length }; });
    const max = tipo ? 4 : 3, sc = [v[0]]; let tot = v[0].f.length;
    // la definizione apre sempre; poi le frasi più vicine alla domanda, rimesse nell'ordine dell'articolo
    if (!tipo && v[1]) { sc.push(v[1]); tot += v[1].f.length; }
    for (const x of v.slice(1).sort((a, b) => b.s - a.s)) { if (sc.length >= max) break; if (sc.includes(x) || tot + x.f.length > 700) continue; sc.push(x); tot += x.f.length; }
    return sc.sort((a, b) => a.n - b.n).map(x => x.f);
  }
  const url = (l, t) => 'https://' + l + '.wikipedia.org/wiki/' + encodeURIComponent(t.replace(/ /g, '_'));

  // ---------- parole: «come si dice», sinonimi (ConceptNet) ----------
  const NOMI = { it: 'italiano|italian|italien|italienisch|italiaans|italienne', en: 'inglese|english|ingl[eé]s|anglais|englisch|engels|inglês', es: 'spagnolo|spanish|español|espagnol|spanisch|spaans|espanhol', fr: 'francese|french|franc[eé]s|français|französisch|frans|francês', de: 'tedesco|german|alem[aá]n|allemand|deutsch|duits|alemão', nl: 'olandese|nederlandese|dutch|holand[eé]s|neerland[eé]s|néerlandais|hollandais|niederländisch|holländisch|nederlands|holandês|neerlandês', pt: 'portoghese|portuguese|portugu[eé]s|portugais|portugiesisch|portugees|português' };
  const DIRE = /(?:come si dice|how do (?:you|i) say|how to say|c[oó]mo se dice|comment dit-on|comment on dit|wie sagt man|wie heißt|hoe zeg je|como se diz)\s+[«"“'‘]?(.+?)[»"”'’]?\s+(?:in|en|auf|em|in het)\s+(?:het )?([\p{L}]+)/iu;
  const SINO = /(?:sinonim[oi] di|synonyms? (?:of|for)|sin[oó]nimos? de|synonymes? de|synonyme? (?:für|von)|synoniem(?:en)? (?:van|voor))\s+[«"“'‘]?(.+?)[»"”'’]?\s*\??$/iu;
  const DICE = { it: ['«{a}» in {n} si dice «{b}»{c}.', 'Parole vicine a «{a}»: {b}.', ' (anche {x})'], en: ['“{a}” in {n} is “{b}”{c}.', 'Words close to “{a}”: {b}.', ' (also {x})'], es: ['«{a}» en {n} se dice «{b}»{c}.', 'Palabras cercanas a «{a}»: {b}.', ' (también {x})'], fr: ['« {a} » en {n} se dit « {b} »{c}.', 'Mots proches de « {a} » : {b}.', ' (aussi {x})'], de: ['„{a}“ heißt auf {n} „{b}“{c}.', 'Ähnliche Wörter wie „{a}“: {b}.', ' (auch {x})'], nl: ['‘{a}’ is in het {n} ‘{b}’{c}.', 'Woorden die lijken op ‘{a}’: {b}.', ' (ook {x})'], pt: ['«{a}» em {n} diz-se «{b}»{c}.', 'Palavras próximas de «{a}»: {b}.', ' (também {x})'] };
  const tavParole = {};
  async function parola(l) { return tavParole[l] || (tavParole[l] = Object.assign(Object.create(null), JSON.parse(td.decode(await S().blocco('j657_parole_' + l))))); }
  const usaParole = (l, t) => { tavParole[l] = Object.assign(Object.create(null), t); };
  async function parole(testo, l) {
    let m = DIRE.exec(testo);
    if (m) {
      const a = Object.keys(NOMI).find(x => new RegExp('^(?:' + NOMI[x] + ')$', 'iu').test(m[2])); if (!a || a === l) return null;
      const k = S().gettoni(m[1].replace(/^(?:il|lo|la|i|gli|le|un|una|uno|the|an?|el|los|las|les?|der|die|das|ein|eine|de|het|een|os?|as?|um|uma)\s+|^l['’]/i, '')).join(' '), T = await parola(l), v = T[k]; if (!v) return null;
      let ris = v[a]; if (!ris && v.en && a !== 'en' && l !== 'en') { const P = await parola('en'); for (const e of v.en) { const w = P[S().gettoni(e).join(' ')]; if (w && w[a]) { ris = w[a]; break; } } }   // passando dall'inglese
      if (!ris) return null; const alt = ris.slice(1);
      return { testo: DICE[l][0].replace('{a}', m[1]).replace('{n}', m[2]).replace('{b}', ris[0]).replace('{c}', alt.length ? DICE[l][2].replace('{x}', alt.join(', ')) : ''), tipo: 'traduzione' };
    }
    m = SINO.exec(testo); if (!m) return null; await tavola(l); const v = tavole[l].t[S().gettoni(m[1]).join(' ')]; if (!v || v[2].length < 1) return null;
    return { testo: DICE[l][1].replace('{a}', m[1]).replace('{b}', v[2].join(', ')), tipo: 'sinonimi' };
  }

  // richieste di spiegazione anche senza punto interrogativo
  const CHIEDE = /^\s*(?:(?:joi|please|por favor|per favore|bitte|s'il te pla[iî]t|alsjeblieft)[,\s]+)*(?:spiegami|mi spieghi|parlami d|definisci|definizione|explain|describe|define|definition|tell me about|expl[ií]came|explica|expl[ií]que|h[aá]blame de|definici[oó]n|explique|parle[- ]moi d|d[eé]fini|erkl[aä]r|erz[aä]hl mir etwas [uü]ber|definier|leg .+ uit\b|vertel me over|definitie|fala[- ]me d|me fale? d|defini[cç])/i;
  const chiede = t => CHIEDE.test(t) || DIRE.test(t) || SINO.test(t);
  const diParole = t => DIRE.test(t) || SINO.test(t);      // «sinonimi di felice» non è uno sfogo
  // ---------- risposta ----------
  async function rispondi(testo, l, opz = {}) {
    if (!LINGUE.includes(l)) return null; stato.usato = null;
    const p = await parole(testo, l).catch(() => null); if (p) return segna({ ...p, lingua: l, sentences: [p.testo] });
    await prepara(); if (!CHIEDE.test(testo) && cancello(testo) < 0) return null;      // conversazione: niente enciclopedia
    await banca(l); const r = cerca(testo, l), t = r.top[0]; if (!t) return null;
    const so = (M.meta.soglie[l] || 0); t.sicuro = t.s >= so; stato.ultimo = { lingua: l, titolo: t.titolo, s: t.s, soglia: so, altri: r.top.slice(1).map(x => x.titolo) };
    if (!t.sicuro || opz.soloNominato && !t.nominato) return null;
    const tipo = tipoDomanda(testo), ff = componi(r, t.i, l, tipo);
    return segna({ testo: ff.join(' '), sentences: ff, titolo: t.titolo, url: url(l, t.titolo), ambito: banche[l].A[t.i][1], s: t.s, lingua: l, tipo: 'conoscenza', domanda: tipo, concetti: r.cc.map(c => c.v[0][0]) });
  }
  function segna(r) { stato.usato = { inizio: r.sentences[0], titolo: r.titolo, s: r.s, domanda: r.domanda, concetti: r.concetti, tipo: r.tipo, url: r.url }; stato.usi++; stato.perLingua[r.lingua] = (stato.perLingua[r.lingua] || 0) + 1; return r; }
  function linea() { const u = stato.ultimo; return (Object.keys(banche).map(l => l + ' ' + banche[l].N).join(', ') || 'non ancora letto') + ' · risposte ' + stato.usi + (u ? ` · ultimo: «${u.titolo}» ${u.s.toFixed(2)} (soglia ${u.soglia.toFixed(2)})` : ''); }
  root.JoiSapere = { _tavole: tavole, LINGUE, chiede, diParole, cancello, _modello: () => M, rispondi, cerca, concetti, carConcetti, vettDomanda, vettFrase, tipoDomanda, componi, parole, usaParole, _parti: parti, _punti: punti, banca, prepara, daBuffer, usaModello, usaTavola, _bancaDa: bancaDa, _banche: banche, linea, stato };
})(typeof window !== 'undefined' ? window : globalThis);
