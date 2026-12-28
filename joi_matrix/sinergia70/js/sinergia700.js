/* Joi 7.0 — sinergia700.js: il grafo di sinergia che scrive la risposta, collegato direttamente a Joi (nessun modello linguistico esterno). GPL-3.0.
 * Dalla teoria del grafo di sinergia dell'autore del progetto (sinergia.py, ebm/crf.py, pagina/sinergia.js), con i nodi al posto delle parole:
 *   s(a,c|M) = b_a + G_a·m + b_c + G_c·m + F_ac + P(a,c)     E = −s     p = exp(s/τ)/Z   (Z esatto: tutte le coppie)
 * a: aperture, c: chiusure (scritte a mano in sette lingue); m: i vettori che la pagina ha già (impronte e contesto 6.5.5, trovatore 6.5.9) e la forma della frase;
 * G, F, b: imparati fuori dalla pagina con la perdita contrastiva; τ tarata fuori campione; P: le preferenze della persona, imparate qui dai pollici con la regola «contrasto_sfera» (gradiente + termine di Oja, norma 1).
 * I nodi «sapere» e «allarme» sono vuoti: il grafo tace e resta la risposta di Joi. Crisi, salute, relazione, ricordi, comandi, conti e giochi non passano mai di qui. */
(function (root) {
  'use strict';
  const CFG = { attivo: true, sapere: .07, allarme: .15, incerto: .3, ascolto: .45, gioia: .25, sos: .45, sereno: .2, sereno_m: .3, ripete: .9, preferenza: 2.5 };
  const SOS = ['triste', 'stanco', 'rabbia', 'litigio', 'ansia', 'solo', 'lutto', 'segreto', 'sfogo', 'bloccato', 'fiducia', 'incubo'], CARI = { lutto: .5, bella: .4, ridere: .3, litigio: .4, critica: .4, segreto: .4, fiducia: .4, tempo_vola: .5, rieccoci: .5, vita_aggiorna: .5 },   // nodi che costano caro quando sbagliano («condoglianze» a chi ha rovesciato il caffè): parlano solo se sicuri
    ALLEGRI = ['accordo', 'va_bene', 'bella', 'successo', 'interessante', 'ridere'];
  let G = null, inCorso = null; const S = { recenti: [], usi: {}, ultimo: null, scritte: new Map(), P: { F: {}, k: 1 }, n: 0, taciuto: {} };
  const i8 = o => { const b = atob(o.w), q = new Int8Array(b.length); for (let i = 0; i < b.length; i++) q[i] = b.charCodeAt(i) << 24 >> 24; return { q, s: Float32Array.from(o.s), r: o.n[0], c: o.n[1] }; };
  function leggi(d) { const g = { ...d, Ga: i8(d.Ga), Gc: i8(d.Gc), F: i8(d.F) }; g.ia = Object.fromEntries(g.apre.map((x, i) => [x.n, i])); g.ic = Object.fromEntries(g.chiude.map((x, i) => [x.n, i])); g.ok = Uint8Array.from(atob(d.ok), c => c.charCodeAt(0)); return G = g; }
  async function carica() { if (G) return G; if (!inCorso) inCorso = root.JoiSFT.blocco('j700_grafo').then(u => leggi(JSON.parse(new TextDecoder().decode(u)))).finally(() => { inCorso = null; }); return inCorso; }
  // ---------- che cosa sente di un messaggio ----------
  const FINE = /(?<=[.!?…])["»”')]*\s+(?=\S)/u, ABB = /(?:^|\s)(?:sig|sigg|dott|dr|mr|mrs|ms|sr|sra|st|ecc|es|prof|bzw|z|b|d|h|u|a|p|m|etc|vs|no|nr|bijv|enz|[\p{L}\p{N}_])\.$/iu;
  function pezzi(t) { const o = []; for (let x of t.trim().split(/\s+/).join(' ').split(FINE)) { x = x.trim(); if (!x) continue; if (o.length && (!/\p{L}/u.test(x) || ABB.test(o[o.length - 1]))) o[o.length - 1] += ' ' + x; else o.push(x); } return o; }
  function forma(t) { t = t.trim(); const n = t ? t.split(/\s+/).length : 0, d = /[?？]$/.test(t.replace(/["»” )]+$/, '')); return [d, /\?/.test(t) && !d, /!/.test(t), n <= 2, n >= 3 && n <= 5, n >= 6 && n <= 10, n >= 11 && n <= 18, n > 18, /^["«“*(]/.test(t), /\p{Nd}/u.test(t), pezzi(t).length > 1, /[\n:]/.test(t)].map(Number); }
  const unita = v => { let n = 0; for (const x of v) n += x * x; n = Math.max(Math.sqrt(n), 1e-6); return Array.from(v, x => x / n); };
  function tratti(t, V) { const h = root.JoiSFT.Hvec('').length, x = V.x, Z = { h: unita(x.subarray(0, h)), c: unita(x.subarray(h, h + G.mu.c.length)), t: unita(x.subarray(h + G.mu.c.length)), q: forma(t) }, o = []; for (const q of 'hctq') for (let i = 0; i < G.mu[q].length; i++) o.push((Z[q][i] - G.mu[q][i]) / G.sd[q]); return Float32Array.from(o); }
  const per = (A, x, b) => { const o = new Float64Array(A.r); for (let i = 0; i < A.r; i++) { let s = 0; const w = i * A.c; for (let j = 0; j < A.c; j++) s += A.q[w + j] * x[j]; o[i] = s * A.s[i] + b[i]; } return o; };
  // ---------- energia, Z esatto, probabilità dei nodi ----------
  function leggiGrafo(m) {
    const nA = G.apre.length, nC = G.chiude.length, sa = per(G.Ga, m, G.ba), sc = per(G.Gc, m, G.bc), s = new Float64Array(nA * nC); let M = -Infinity; for (let a = 0; a < nA; a++) for (let c = 0; c < nC; c++) { const v = (sa[a] + sc[c] + G.F.q[a * nC + c] * G.F.s[a]) / G.tau; s[a * nC + c] = v; if (v > M) M = v; }
    let Z = 0; for (const v of s) Z += Math.exp(v - M); const pa = new Float64Array(nA), pc = new Float64Array(nC); for (let a = 0; a < nA; a++) for (let c = 0; c < nC; c++) { const p = Math.exp(s[a * nC + c] - M) / Z; pa[a] += p; pc[c] += p; } return { s, pa, pc, logZ: M + Math.log(Z) };
  }
  // ---------- preferenze della persona: contrasto_sfera su {apertura, chiusura, coppia} ----------
  const chiavi = (a, c) => ['a:' + G.apre[a].n, 'c:' + G.chiude[c].n, G.apre[a].n + '→' + G.chiude[c].n], su = k => { let t = 0; for (const x of k) t += S.P.F[x] || 0; return t / Math.sqrt(3); };
  function voto(testo, v) {
    const r = S.scritte.get(testo); if (!r || !G || !v) return false; const e = r.cand.map(k => k.s + CFG.preferenza * S.P.k * su(k.k)), M = Math.max(...e), p = e.map(x => Math.exp(x - M)), Z = p.reduce((a, b) => a + b, 0), x = {}, segno = v > 0 ? 1 : -1;
    r.cand.forEach((k, j) => { const g = segno * ((j === 0) - p[j] / Z); for (const q of k.k) x[q] = (x[q] || 0) + g / Math.sqrt(3); });
    const F = S.P.F, eta = 1; let y = 0; for (const q in x) y += (F[q] || 0) * x[q]; if (Object.keys(F).length) S.P.k = Math.min(3, Math.max(.1, S.P.k + .5 * y)); for (const q in F) F[q] *= 1 - eta * y; for (const q in x) F[q] = (F[q] || 0) + eta * x[q];
    let n = 0; for (const q in F) n += F[q] * F[q]; n = Math.sqrt(n) || 1; for (const q in F) F[q] /= n; S.scritte.delete(testo); return true;
  }
  // ---------- scrive ----------
  /** la coppia di nodi di energia più bassa fra quelle ammesse; se è incerta, soltanto nodi prudenti */
  function scegli(t, R, opz = {}) {
    const nA = G.apre.length, nC = G.chiude.length, p = n => R.pa[G.ia[n]], muto = new Set([G.ia.sapere, G.ia.allarme, ...(opz.vieta || []).map(n => G.ia[n]), ...Object.keys(CARI).filter(n => p(n) < CARI[n]).map(n => G.ia[n])]); const sos = SOS.reduce((x, n) => x + p(n), 0); let m = 0; for (let a = 0; a < nA; a++) if (!muto.has(a) && R.pa[a] > m) m = R.pa[a];
    let solo = null; if (m < CFG.incerto) { solo = sos >= CFG.sos ? ['triste', 'sfogo', 'stanco'] : /[?？]["»” )]*$/.test(t.trim()) ? ['non_so', 'confuso', 'compito', 'opinione', 'storia', 'esperienza'] : ['racconto', 'compito', 'confuso', 'interessante', 'insieme', 'accordo']; solo = new Set(solo.map(n => G.ia[n])); }
    const K = [], rac = G.ia.racconto; for (let a = 0; a < nA; a++) { if (muto.has(a) || solo && !solo.has(a)) continue; for (let c = 0; c < nC; c++) { if (!G.ok[a * nC + c] || solo && a === rac && G.chiude[c].n === 'niente') continue; const k = chiavi(a, c); K.push({ a, c, k, s: R.s[a * nC + c], v: R.s[a * nC + c] + CFG.preferenza * S.P.k * su(k) - CFG.ripete * S.recenti.slice(-4).reduce((x, r) => x + (r.a === a) * .5 + (r.c === c && G.chiude[c].n !== 'niente') * .5, 0) }); } }
    K.sort((x, y) => y.v - x.v); return { m, cand: K.slice(0, 6), incerto: !!solo, sos: sos + p('allarme') };
  }
  function variante(n, L) { const T = n[L] || []; if (!T.length) return ''; let b = 0; for (let i = 1; i < T.length; i++) if ((S.usi[T[i]] || 0) < (S.usi[T[b]] || 0)) b = i; S.usi[T[b]] = ++S.n; return T[b]; }
  const DEBOLI = new Set(['mondo', 'knowledge', 'sft', 'stub', 'retrieved', 'nomaterial', 'ack', 'debole']);
  /** quando il grafo parla: mai sopra crisi, salute, relazione, ricordi, comandi; dove le regole di Joi sono deboli, sì */
  function tace(x, m, pS, pA, sos, dis) {
    if (pA >= CFG.allarme) return 'allarme'; if (x.tipo === 'dialogo') { if (x.seduta && x.atto !== 'gioia') return 'seduta';
      if (!dis && sos < CFG.sereno && m >= CFG.sereno_m) return '';      // «mi dispiace, non dev’essere facile» a chi chiede del codice: nessun disagio nel grafo né nelle letture di Joi
      if (x.atto === 'ascolto') return m >= CFG.ascolto ? '' : 'ascolto'; if (x.atto === 'empatia') return m >= CFG.ascolto ? '' : 'empatia'; if (x.atto === 'gioia') return m >= CFG.gioia ? '' : 'gioia'; return 'protetto'; }
    if (!DEBOLI.has(x.tipo)) return 'protetto'; if (pS >= CFG.sapere && x.tipo !== 'debole' && x.tipo !== 'stub' && x.tipo !== 'nomaterial') return 'sapere'; if (x.tipo === 'ack' && m < CFG.incerto) return 'ack'; return '';
  }
  async function scrivi(testo, L, x) {
    S.ultimo = null; if (!CFG.attivo || !x.risposta || (x.tipo !== 'dialogo' && !DEBOLI.has(x.tipo)) || x.tipo === 'dialogo' && !['ascolto', 'empatia', 'gioia'].includes(x.atto)) return null;
    await carica(); const V = await root.JoiRelazione.vettore(testo, L), R = leggiGrafo(tratti(testo, V)), pS = R.pa[G.ia.sapere], pA = R.pa[G.ia.allarme]; let dis = false; try { const M = root.JoiPsi.meta(); dis = M && root.JoiPsi.teste(testo)[0] >= M.soglia_disagio[L]; } catch (_) { }
    const vieta = [...(dis ? ALLEGRI : []), ...(x.minore ? ['insieme'] : [])], K = scegli(testo, R, { vieta }), perche = tace(x, K.m, pS, pA, K.sos, dis), b = K.cand[0]; S.ultimo = { m: K.m, pS, pA, sos: K.sos, perche, a: b && G.apre[b.a].n, c: b && G.chiude[b.c].n, E: b ? -b.s : null, incerto: K.incerto, disagio: dis }; if (perche || !b) { S.taciuto[perche] = (S.taciuto[perche] || 0) + 1; return null; }
    const r = (variante(G.apre[b.a], L) + ' ' + variante(G.chiude[b.c], L)).trim() + (x.tipo === 'ack' && SEGNO[L] ? ' ' + SEGNO[L] : ''); S.recenti.push({ a: b.a, c: b.c }); if (S.recenti.length > 8) S.recenti.shift(); S.scritte.set(r, { cand: K.cand }); if (S.scritte.size > 60) S.scritte.delete(S.scritte.keys().next().value); return { testo: r, atto: 'sinergia', apre: S.ultimo.a, chiude: S.ultimo.c };
  }
  const SEGNO = { it: 'Me lo segno.', en: "I'll remember it.", es: 'Me lo apunto.', fr: 'Je le note.', de: 'Das merke ich mir.', nl: 'Dat onthoud ik.', pt: 'Vou lembrar-me.' };
  const linea = () => { const u = S.ultimo; return !u ? 'non interpellato in questo turno' : (u.perche ? 'tace (' + u.perche + ')' : `scrive ${u.a} → ${u.c}${u.incerto ? ', prudente' : ''}`) + ` · E ${u.E == null ? '—' : u.E.toFixed(2)} · sicurezza ${(100 * u.m).toFixed(0)}% · sapere ${(100 * u.pS).toFixed(0)}% · preferenze ${Object.keys(S.P.F).length}`; };
  const serializza = () => ({ P: S.P, usi: S.usi, n: S.n }), avvia = d => { S.P = d && d.P && d.P.F ? d.P : { F: {}, k: 1 }; S.usi = d && d.usi || {}; S.n = d && d.n || 0; }, dimentica = () => { avvia(null); S.recenti = []; S.scritte.clear(); };
  root.JoiSinergia = { scrivi, voto, linea, serializza, avvia, dimentica, carica, leggi, leggiGrafo, scegli, tratti, forma, pezzi, tace, CFG, _S: S, get G() { return G; } };
  if (typeof module !== 'undefined') module.exports = root.JoiSinergia;
})(typeof globalThis !== 'undefined' ? globalThis : this);
