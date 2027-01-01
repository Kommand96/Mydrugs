/* Joi 6.9.1 — insieme691.js: la dinamica dell'insieme. Cinque moduli di Joi (attenzione, memoria, corpo, emozione, dialogo) come popolazioni di unità semi-markoviane che si influenzano, in tempo continuo. GPL-3.0.
 * Il motore è motore690.c in WebAssembly (dinamica/js), lo stesso dell'esperimento di dicembre 2026. Ogni modulo ha due popolazioni:
 *  - il RITMO: tre fasi in giro, tempi di soggiorno concentrati e un passo diverso per ogni modulo. Con l'influenza reciproca i cinque ritmi si agganciano e battono insieme; senza, ognuno va per conto suo.
 *    La fase comune decide quando ciò che la persona ha scritto entra negli stati: di più quando i moduli sono raccolti nella stessa fase.
 *  - lo STATO: in che conversazione siamo (chiacchiera, ascolto, conoscenza), tempi a due gobbe. Con l'influenza lo stato comune è metastabile: resta anche se una frase sola dice altro, e cambia quando le letture spingono abbastanza unità insieme.
 *  Il resto di Joi non vede le unità: legge solo poche grandezze comuni (coerenza, fase, tre quote, novità). È la riduzione di dimensioni, misurata dal vivo.
 * 6.9.1: un cenno («sì, posso provarci», «boh») non dice di che cosa si parla, e non spinge gli stati: lo riconosce una lettura addestrata in sette lingue. Una seconda lettura dice se una frase resta nell'ascolto, da ciò che vedono tutti i moduli insieme.
 * È una dinamica emergente fra moduli. Non è una prova di coscienza, e Joi non deve dire che lo è. */
(function (root) {
  'use strict';
  const MODULI = ['attenzione', 'memoria', 'corpo', 'emozione', 'dialogo'], MODI = ['chiacchiera', 'ascolto', 'conoscenza'], NM = 5, GIRO = [[0, 1, 0], [0, 0, 1], [1, 0, 0]], TRE = [[0, .5, .5], [.5, 0, .5], [.5, .5, 0]];
  const CFG = { nr: 64, ns: 16, passo: [.9, .95, 1.12, 1, 1.05], cv: .3, Kr: 1.6, tempi: { tipo: 'misto', q: .8, corto: .25, lungo: 4, cv: .2 }, Ks: 1.35, sparsi: .05, beta: .5, T: 6, porta: 1, secondo: 1, massimo: 300, seme: 690, orologio: () => Date.now(), ascolto: .5, soglia: 0, richiamo: .5, cenno: .5, conferma: .15, apertura: .25, acceso: true };
  let X = null, W = null, W2 = null, tU = 0, conv = null, f = null, ultimo = null, giro = 0, conta = { turni: 0, cambi: 0 }, pronto = false; const memorie = new Map(), film = [], onde = [];
  const D = () => root.JoiDinamica, norma3 = v => { const m = Math.max(...v), e = v.map(x => Math.exp(x - m)), s = e[0] + e[1] + e[2]; return e.map(x => x / s); };
  // ---- le letture: che cosa vede ogni modulo nella frase
  const NUMERI = [192, 192, 0, 42, 11], IO = { it: /\b(io|mi|me|mio|mia|miei|mie|sono|ho|sto|posso|devo)\b|\w+(armi|ermi|irmi)\b/i, en: /\b(i|i'm|i've|i'd|i'll|im|me|my|myself)\b/i, es: /\b(yo|me|mí|mi|mis|soy|estoy|tengo|he|puedo|debo)\b/i, fr: /\b(je|me|moi|mon|ma|mes)\b|\b[jm]['’]/i, de: /\b(ich|mir|mich|mein\w*)\b/i, nl: /\b(ik|me|mij|mijn)\b/i, pt: /\b(eu|me|mim|meu|minha|meus|minhas|estou|sou|tenho|posso|devo)\b|-me\b/i };
  function forma(q, l) { const w = q.trim().split(/\s+/); return [Math.log(w.length), /[?？]\s*$/.test(q) ? 1 : 0, IO[l] && IO[l].test(q) ? 1 : 0, root.JoiSFT.rivoltaAJoi(q, l) ? 1 : 0, /!/.test(q) ? 1 : 0, (q.match(/[.!?…]+/g) || []).length / 3, w.slice(1).filter(x => /^\p{Lu}/u.test(x) && !/^I\b/.test(x)).length / w.length * (l === 'de' ? .5 : 1), /\d/.test(q) ? 1 : 0, /,/.test(q) ? 1 : 0, w.length <= 3 ? 1 : 0, /^(s[iìí]|no|ok|okay|yes|yeah|oui|non|ja|nee|nein|sim|não)\b/i.test(q.trim()) ? 1 : 0]; }
  /** i numeri che ogni modulo legge nella frase; null dove il modello non è ancora pronto. gist: ciò che la memoria tiene della conversazione fin qui */
  async function leggi(q, l, gist) {
    q = String(q).slice(0, 600); const O = [null, null, null, null, forma(q, l)]; let v = null; try { v = Float32Array.from((await root.JoiLettura.capisci(q)).v); } catch (_) { v = null; }
    if (v) { O[0] = v; const m = new Float32Array(192), n = gist && gist.length === 192; for (let i = 0; i < 192; i++) m[i] = n ? .7 * gist[i] + .3 * v[i] : v[i]; O[1] = m; }
    try { const e = root.JoiEmozioni.probabilita(q), P = root.JoiPsi.teste(q), z = new Float32Array(42), S = root.JoiPsi.meta && root.JoiPsi.meta(), g = S && S.soglia_disagio[l], lg = p => Math.log((p + .01) / (1.01 - p)) / 2; for (let i = 0; i < 28; i++) z[i] = lg(e[i]); for (let i = 0; i < 12 && i < P.length; i++) z[28 + i] = lg(P[i]); if (g) { z[40] = Math.max(0, lg(P[0]) - lg(g)); z[41] = P[0] >= g ? 1 : 0; } O[3] = z; } catch (_) { }
    return O;
  }
  /** pesi: { m, s, w } per modulo (media, scala, 3 colonne più il termine noto), in un solo Float32Array */
  function usaPesi(u8) { const a = new Float32Array(u8.buffer.slice(u8.byteOffset, u8.byteOffset + u8.byteLength)); let o = 0; W = NUMERI.map(n => { if (!n) return null; const r = { n, m: a.subarray(o, o + n), s: a.subarray(o + n, o + 2 * n), w: a.subarray(o + 2 * n, o + 2 * n + 3 * (n + 1)) }; o += 2 * n + 3 * (n + 1); return r; }); if (o !== a.length) throw new Error('pesi dell’insieme: ' + a.length + ' invece di ' + o); return W; }
  // ---- 6.9.1: due letture in più. Cenno: 192 numeri della frase + 11 di forma. Resta: 35 numeri, ciò che i moduli e la conversazione sanno in quel momento
  const NC = 203, NR = 35;
  function usaPesi691(u8) { const a = new Float32Array(u8.buffer.slice(u8.byteOffset, u8.byteOffset + u8.byteLength)), f = (o, n) => ({ n, m: a.subarray(o, o + n), s: a.subarray(o + n, o + 2 * n), w: a.subarray(o + 2 * n, o + 3 * n + 1) }); if (a.length !== 3 * NC + 1 + 3 * NR + 1) throw new Error('pesi 6.9.1: ' + a.length); return (W2 = { cenno: f(0, NC), resta: f(3 * NC + 1, NR) }); }
  const logit = (r, x) => { let z = r.w[r.n]; for (let i = 0; i < r.n; i++) z += (x[i] - r.m[i]) / r.s[i] * r.w[i]; return z; }, sig = z => 1 / (1 + Math.exp(-z));
  /** quanto la frase è un cenno, da 0 a 1; le frasi oltre dodici parole dicono sempre qualcosa */
  function nodo(v, fo) { if (!W2 || !v || fo[0] > Math.log(12.5)) return 0; const x = new Float32Array(NC); x.set(v); x.set(fo, 192); return sig(logit(W2.cenno, x)); }
  const lgP = p => Math.log((p + .01) / (1.01 - p)) / 2, coseno = (a, b) => { let s = 0, x = 0, y = 0; for (let i = 0; i < 192; i++) { s += a[i] * b[i]; x += a[i] * a[i]; y += b[i] * b[i]; } return s / Math.sqrt(x * y + 1e-9); };
  /** tratto: ciò che si sa dell'ascolto in corso { k frasi ascoltate, da quante frasi l'ultimo sfogo, mx il più forte, a la frase che l'ha aperto, freddi } */
  function numeriResta(V, detta, prima, fo, cen, P, s1, s2, v, gist, tr) { const x = new Float32Array(NR); let i = 0; for (const m of V) if (m) for (const z of m) x[i++] = z; x[i++] = lgP(P) - lgP(s1); x[i++] = lgP(P) - lgP(s2); for (const z of prima) x[i++] = z; for (const z of fo) x[i++] = z; x[i++] = cen; x[i++] = Math.min(6, tr.k); x[i++] = Math.min(4, tr.da); x[i++] = tr.mx; x[i++] = coseno(v, gist || tr.a); x[i++] = coseno(v, tr.a); x[i++] = tr.freddi; return x; }
  const voto = (r, x) => { const z = [0, 0, 0]; for (let k = 0; k < 3; k++) { let s = r.w[r.n * 3 + k]; for (let i = 0; i < r.n; i++) s += (x[i] - r.m[i]) / r.s[i] * r.w[i * 3 + k]; z[k] = s; } const m = Math.log(Math.exp(z[0] - Math.max(...z)) + Math.exp(z[1] - Math.max(...z)) + Math.exp(z[2] - Math.max(...z))) + Math.max(...z); return z.map(x => x - m + Math.log(3)); };
  const voti = O => O.map((x, m) => x && W && W[m] ? voto(W[m], x) : null);
  // ---- la dinamica
  function nasci(seme) {
    const J = D(), K = Array.from({ length: 2 * NM }, (_, i) => Array.from({ length: 2 * NM }, (_, j) => (i < NM) !== (j < NM) ? 0 : (i < NM ? CFG.Kr : CFG.Ks) / NM));
    X = new J.Dinamica({ S: 3, K, sparsi: CFG.sparsi, seme: seme || CFG.seme, moduli: [...CFG.passo.map(tau => ({ n: CFG.nr, tempi: { tipo: 'gamma', cv: CFG.cv }, tau, P: GIRO })), ...CFG.passo.map(() => ({ n: CFG.ns, tempi: CFG.tempi, tau: 1, P: TRE }))] });
    f = null; tU = CFG.orologio(); vivi(30); return X;
  }
  const OGNI = 5;      // si guarda ogni 0,1 tempi
  /** fase e coerenza comuni del ritmo da una riga di quote */
  function ritmo(F, o = 0) { let x = 0, y = 0; for (let m = 0; m < NM; m++) { const a = F[o + 3 * m], b = F[o + 3 * m + 1], c = F[o + 3 * m + 2]; x += (a - (b + c) / 2) / NM; y += (b - c) * .8660254 / NM; } return { r: Math.hypot(x, y), fase: Math.atan2(y, x) }; }
  const quote = (F, o = 0) => { const q = [0, 0, 0]; for (let m = NM; m < 2 * NM; m++) for (let k = 0; k < 3; k++) q[k] += F[o + 3 * m + k] / NM; return q; };
  /** vive T tempi; E = letture dei moduli (5 × 3 o null): entrano negli stati secondo la fase comune */
  function vivi(T, E) {
    if (!X) nasci(); const passi = Math.max(1, Math.round(T / (OGNI * D().DT))), e = X.v('E'); e.fill(0);
    if (!E) { let resto = passi; while (resto > 0) { const n = Math.min(resto, 200), g = X.gira(n * OGNI * D().DT, OGNI, true); tieni(g); resto -= n; } return f; }
    for (let i = 0; i < passi; i += 2) { const c = f ? ritmo(f) : { r: 0, fase: 0 }, porta = Math.max(0, 1 + CFG.porta * c.r * Math.cos(c.fase)), v = X.v('E'); for (let m = 0; m < NM; m++) for (let k = 0; k < 3; k++) v[(NM + m) * 3 + k] = E[m] ? Math.max(-4, Math.min(4, CFG.beta * E[m][k])) * porta : 0; tieni(X.gira(2 * OGNI * D().DT, OGNI, true)); }
    X.v('E').fill(0); return f;
  }
  function tieni(g) { const w = X.M * 3; f = g.f.slice((g.righe - 1) * w); for (let i = 0; i < g.righe; i++) { giro++; const c = ritmo(g.f, i * w); onde.push([c.r, c.fase, Array.from({ length: NM }, (_, m) => Math.atan2((g.f[i * w + 3 * m + 1] - g.f[i * w + 3 * m + 2]) * .8660254, g.f[i * w + 3 * m] - (g.f[i * w + 3 * m + 1] + g.f[i * w + 3 * m + 2]) / 2))]); if (giro % 3 === 0) film.push(g.u.slice(i * X.N, (i + 1) * X.N)); } if (onde.length > 1500) onde.splice(0, onde.length - 1500); if (film.length > 320) film.splice(0, film.length - 320); }
  /** il tempo passato da solo fra un messaggio e l'altro */
  function recupera() { const t = CFG.orologio(), s = Math.max(0, t - tU) / 1000 * CFG.secondo; tU = t; if (s > .05) vivi(Math.min(s, CFG.massimo)); }
  /** una frase della persona: letture → stati, con l'influenza. Torna le poche grandezze comuni che il resto di Joi può leggere */
  async function turno(q, l, id) {
    if (!CFG.acceso || !pronto || !D() || !W) return (ultimo = null); if (!X) nasci(); recupera();
    if (id !== conv) { conv = id; if (!memorie.has(id)) { memorie.set(id, { gist: null, quote: null, tratto: null }); riparti(); } else riparti(memorie.get(id).quote); }
    const m = memorie.get(id), O = await leggi(q, l, m.gist), prec = m.gist, S = root.JoiPsi && root.JoiPsi.meta && root.JoiPsi.meta(); if (O[1]) m.gist = O[1]; let P = null; try { P = root.JoiPsi.teste(q)[0]; } catch (_) { }
    return frase({ O, V: voti(O), P, s1: S && S.soglia_disagio[l], s2: S && S.soglia_seguito[l], gist: prec }, m);
  }
  /** una frase già letta dai moduli: cenno, resta nell'ascolto?, poi gli stati. Il tratto d'ascolto segue le stesse regole della 6.5.6: lo apre uno sfogo, due frasi fuori lo chiudono */
  function frase({ O, V, P, s1, s2, gist }, m) {
    const cen = nodo(O[0], O[4]), prima = quote(f), tr = m.tratto; let resta = null, z = null; const detta = leggere(V);
    if (P != null && s1 != null && O[0]) {
      if (P >= s1) resta = true;
      else if (tr && W2) { if (cen >= CFG.cenno) resta = !tr.freddi && prima[1] >= CFG.conferma; else { z = logit(W2.resta, numeriResta(V, detta, prima, O[4], cen, P, s1, s2, O[0], gist, tr)); resta = z >= CFG.soglia; } }
      if (P >= s1) { if (tr) { tr.k++; tr.da = 0; tr.mx = Math.max(tr.mx, lgP(P) - lgP(s1)); tr.freddi = 0; } else m.tratto = { k: 1, da: 0, mx: lgP(P) - lgP(s1), a: O[0], freddi: 0 }; }
      else if (tr) { if (resta) { tr.k++; tr.da++; tr.freddi = 0; } else if (++tr.freddi >= 2) m.tratto = null; }
    }
    const r = passo(V, m, cen >= CFG.cenno ? 0 : 1 - cen, P != null && P >= s1 ? CFG.apertura : z === null ? 0 : CFG.richiamo * Math.max(-2, Math.min(2, z - CFG.soglia))); r.cenno = cen; r.resta = resta; return r;
  }
  const leggere = V => { const s = [0, 0, 0]; let n = 0; for (const v of V) if (v) { n++; for (let k = 0; k < 3; k++) s[k] += v[k]; } return norma3(n ? s.map(x => x / Math.sqrt(n)) : [0, 0, 0]); };
  /** spinta: quanto la frase entra negli stati (0 per un cenno). richiamo: la lettura «resta nell'ascolto» spinge gli stati dalla stessa parte, così ciò che Joi fa e lo stato comune vanno insieme */
  function passo(V, m, spinta = 1, richiamo = 0) {
    const prima = quote(f), detta = leggere(V), R = [-richiamo / 2, richiamo, -richiamo / 2];
    vivi(CFG.T, V.map(v => v && v.map((x, k) => x * spinta + R[k]))); const q = quote(f), c = ritmo(f), modo = q.indexOf(Math.max(...q)), era = prima.indexOf(Math.max(...prima)); conta.turni++; if (modo !== era && m && m.quote) conta.cambi++;
    if (m) m.quote = q; return (ultimo = { modo: MODI[modo], quote: q, detta, coerenza: c.r, fase: c.fase, novita: m && m.nuova === false ? spinta * detta.reduce((a, p, k) => a + p * (1 - prima[k]), 0) : .5, voti: V }, m && (m.nuova = false), ultimo);
  }
  /** una conversazione nuova comincia senza un modo; una ripresa ritrova il suo */
  function riparti(q) { const s = X.v('s'), a = X.v('eta'), g = D().casuale(CFG.seme + conta.turni * 31 + 7), o = NM * CFG.nr; for (let i = o; i < X.N; i++) { const x = g(); s[i] = q ? x < q[0] ? 0 : x < q[0] + q[1] ? 1 : 2 : Math.floor(x * 3); a[i] = g() * .5; } vivi(.2); }
  // ---- misure dal vivo delle tre parti
  /** dimensione effettiva (rapporto di partecipazione) degli ultimi stati di tutte le unità; il massimo è il doppio delle unità guardate */
  function dimensione(F = film) {
    const T = F.length; if (T < 60) return null; const N = F[0].length, P = 2 * N, Z = new Float32Array(T * P); for (let i = 0; i < N; i++) { let a = 0, b = 0; for (let t = 0; t < T; t++) { const s = F[t][i] * 2.0943951; a += Z[t * P + 2 * i] = Math.cos(s); b += Z[t * P + 2 * i + 1] = Math.sin(s); } for (let t = 0; t < T; t++) { Z[t * P + 2 * i] -= a / T; Z[t * P + 2 * i + 1] -= b / T; } }
    let tr = 0, tr2 = 0; for (let a = 0; a < T; a++) for (let b = a; b < T; b++) { let s = 0; for (let i = 0; i < P; i++) s += Z[a * P + i] * Z[b * P + i]; tr2 += (a === b ? 1 : 2) * s * s; if (a === b) tr += s; } return tr2 ? tr * tr / tr2 : null;
  }
  /** aggancio di fase fra i moduli e velocità comune, sulle ultime onde */
  function aggancio(O = onde) { const n = O.length; if (n < 100) return null; let s = 0, c = 0, r = 0, giri = 0; for (let a = 0; a < NM; a++) for (let b = a + 1; b < NM; b++) { let x = 0, y = 0; for (const o of O) { x += Math.cos(o[2][a] - o[2][b]); y += Math.sin(o[2][a] - o[2][b]); } s += Math.hypot(x, y) / n; c++; } for (let t = 0; t < n; t++) { r += O[t][0] / n; if (t) { let d = O[t][1] - O[t - 1][1]; d -= 2 * Math.PI * Math.round(d / (2 * Math.PI)); giri += d; } } return { fra: s / c, r, giri: Math.abs(giri) / (2 * Math.PI) / (n * OGNI * D().DT), libero: CFG.passo.reduce((x, t) => x + 1 / t, 0) / NM / 3 }; }
  // ---- l'ascolto: lo apre una difficoltà raccontata (JoiPsi), lo tiene aperto lo stato comune
  const inAscolto = () => !!(ultimo && ultimo.quote[1] >= CFG.ascolto);
  /** JoiPsi ha aperto l'ascolto per una sua strada (un lutto, un'emozione riconosciuta): il tratto comincia anche se P(disagio) era sotto la soglia */
  const apri = id => { const m = memorie.get(id); if (!m) return; if (!m.tratto && m.gist) m.tratto = { k: 1, da: 0, mx: 0, a: m.gist, freddi: 0 }; else if (m.tratto) m.tratto.freddi = 0; };
  /** vero se l'ultima frase di questa conversazione fa parte di un ascolto */
  const tiene = id => !!(ultimo && conv === id && ultimo.resta === true);
  function accendi() { if (!W || !W2) return false; if (!X) nasci(); return (pronto = true); }
  const salva = () => ({ conta, memorie: [...memorie].slice(-60).map(([id, m]) => [id, { quote: m.quote, tratto: m.tratto && { ...m.tratto, a: Array.from(m.tratto.a, x => +x.toFixed(4)) }, gist: m.gist && Array.from(m.gist, x => +x.toFixed(4)) }]) });
  function riprendi(s) { memorie.clear(); conv = null; ultimo = null; if (!s || !Array.isArray(s.memorie)) return; for (const [id, m] of s.memorie) if (m && (!m.quote || m.quote.length === 3)) { const g = m.gist && m.gist.length === 192 ? Float32Array.from(m.gist) : null, r = m.tratto && m.tratto.a && m.tratto.a.length === 192 ? { ...m.tratto, a: Float32Array.from(m.tratto.a) } : m.aperta && g ? { k: 1, da: 0, mx: 0, a: g, freddi: 0 } : null;      /* un salvataggio della 6.9 dice solo se l'ascolto era aperto */ memorie.set(id, { quote: m.quote || null, tratto: r, gist: g, nuova: !m.quote }); } if (s.conta) conta = { turni: +s.conta.turni || 0, cambi: +s.conta.cambi || 0 }; }
  const istantanea = () => ultimo && { modo: ultimo.modo, quote: ultimo.quote.map(x => +x.toFixed(3)), detta: ultimo.detta.map(x => +x.toFixed(3)), coerenza: +ultimo.coerenza.toFixed(3), novita: +ultimo.novita.toFixed(3), cenno: +(ultimo.cenno || 0).toFixed(3), resta: ultimo.resta };
  function linea() { if (!X || !W || !pronto) return 'non ancora accesa: aspetta che gli altri moduli siano letti'; recupera(); const a = aggancio(), d = dimensione(), n = X.N, v = x => x.toFixed(2).replace('.', ','); return (ultimo ? 'modo comune: ' + ultimo.modo + ' (' + Math.round(100 * Math.max(...ultimo.quote)) + '% delle unità) · ' : '') + (a ? 'ritmi agganciati ' + v(a.fra) + ' (1 = del tutto), ' + v(a.giri / a.libero) + ' della velocità dei moduli da soli · ' : '') + (d ? 'dimensione effettiva ' + v(d) + ' su ' + 2 * n + ' · ' : '') + conta.cambi + ' cambi di modo in ' + conta.turni + ' messaggi · dinamica fra moduli, non coscienza'; }
  root.JoiInsieme = { MODULI, MODI, NUMERI, CFG, leggi, forma, usaPesi, usaPesi691, voti, nodo, numeriResta, leggere, lgP, turno, frase, passo, vivi, nasci, riparti, recupera, quote, ritmo, dimensione, aggancio, inAscolto, apri, tiene, accendi, salva, riprendi, istantanea, linea, get ultimo() { return ultimo; }, get conv() { return conv; }, get X() { return X; }, get f() { return f; }, get conta() { return conta; }, film, onde, memorie };
  if (typeof module !== 'undefined') module.exports = root.JoiInsieme;
})(typeof window !== 'undefined' ? window : globalThis);
