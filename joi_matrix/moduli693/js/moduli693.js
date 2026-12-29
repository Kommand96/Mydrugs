/* Joi 6.9.3 — moduli693.js: collega alla pagina i moduli in C++ (WebAssembly, blocco j693_wasm). GPL-3.0.
 *   memoria prospettica (prospettiva.hpp; PM-Bench, Liu e Gabriel 2026) · curiosità (curiosita.hpp; Rothe, Lake, Gureckis 2017) · iniziativa: agente CTCS-HRRL (ctcs.hpp, iniziativa.hpp)
 *   corpo fungiforme della drosofila (fungiforme.hpp; Dasgupta e altri 2018) · sonno e pensieri (sonno.hpp; Andrews-Hanna e altri) · testi e legami sul grafo di variazione di vg (varianti.hpp; vgteam/vg, MIT)
 * Regole: prima crisi e salute (non cambiano), poi questi moduli; in quei turni e quando la persona sta male niente domande, pensieri o promemoria. Tutto resta in questo browser; «dimentica quello che ti ho raccontato» cancella anche questo.
 * Misure e limiti: moduli693/LEGGIMI.md. */
(function (root) {
  'use strict';
  const LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'], CFG = { attivo: true, domande: true, pensieri: true, promemoria: true, mosca: true, battito: 10000, tardi: 5, pena: .1, dose: .05, forza: 0 };
  const S = { pensiero: null, pensati: [], vigilie: [], ultimo: 0, lingua: 'it', giudizi: 0, frasi: 0, domande: 0, sogni: 0, notte: '', ultimaAzione: 0, novita: null, sessione: true, pausa: 0 }; let M = null, inCorso = null, salvato = null, ag = -1, N = null, W = null, X = null, sorte = Math.random, errore = null, timer = null;
  // ---------- caricamento ----------
  const byte = o => o instanceof Uint8Array ? o : o && typeof o === 'object' ? Uint8Array.from(Object.values(o)) : null;
  function c(f, ...a) { const l = [], b = a.map(x => { if (typeof x !== 'string') return x; const p = M.stringToNewUTF8(x); l.push(p); return p; }), r = M['_' + f](...b); for (const p of l) M._free(p); return r; }
  const t = (...a) => M.UTF8ToString(c(...a)), ora = (d = Date.now()) => Math.floor((d - new Date(d).getTimezoneOffset() * 6e4) / 6e4);
  function leggiPesi(u8) { const n = new DataView(u8.buffer, u8.byteOffset, 4).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + n))), o = {}; for (const k in h) o[k] = u8.slice(4 + n + h[k][0], 4 + n + h[k][0] + h[k][1]); return o; }
  async function carica() {
    if (M) return M; if (!inCorso) inCorso = (async () => {
      const [w, p] = await Promise.all([root.JoiSFT.blocco('j693_wasm'), root.JoiSFT.blocco('j693_pesi')]); W = leggiPesi(p); N = new Float32Array(W.norme.buffer); const m = await root.JoiModuli693({ wasmBinary: w }); M = m;
      ag = c('a_crea', 4, 6, 3, 64, (sorte() * 1e6) | 0, .9, .05, 5e-4, 0); X = M._malloc(768 * 128); const z = M._malloc(768), u = M._malloc(768); M.HEAPF32.fill(0, z >> 2, (z >> 2) + 192); M.HEAPF32.fill(1, u >> 2, (u >> 2) + 192); c('f_crea', 192, z, u); rimetti(salvato); return M;
    })().catch(e => { errore = String(e && e.message || e); inCorso = null; M = null; throw e; }); return inCorso;
  }
  function pesi(b) { const p = M._malloc(b.length); M.HEAPU8.set(b, p); c('a_carica', ag, p); M._free(p); }
  function rimetti(s) {
    pesi(W.iniziativa); c('p_carica', s && s.p || ''); c('c_carica', s && s.c || ''); c('i_azzera'); c('f_azzera'); if (!s) return;
    const a = byte(s.a); if (a && a.length === 2 * c('a_numeri', ag)) pesi(a); if (Array.isArray(s.z) && s.z.length === 10) { M.HEAPF32.set(s.z, c('i_z') >> 2); c('i_carica', 0, 0); } const f = byte(s.f); if (f && f.length === 8000) { const p = M._malloc(8000); M.HEAPU8.set(f, p); c('f_carica', p); M._free(p); }
  }
  // ---------- stato ----------
  const CAMPI = ['pensiero', 'pensati', 'vigilie', 'ultimo', 'lingua', 'giudizi', 'frasi', 'domande', 'sogni', 'notte'];
  function serializza() { if (!M) return salvato; const o = { v: 1 }; for (const k of CAMPI) o[k] = S[k]; const q = c('a_pesi', ag); o.a = M.HEAPU8.slice(q, q + 2 * c('a_numeri', ag)); const z = c('i_z') >> 2; o.z = Array.from(M.HEAPF32.subarray(z, z + 10)); o.p = t('p_salva'); o.c = t('c_salva'); const f = c('f_salva'); o.f = M.HEAPU8.slice(f, f + 8000); return o; }
  function avvia(s) { salvato = s && s.v === 1 ? s : null; if (salvato) for (const k of CAMPI) if (salvato[k] !== undefined) S[k] = salvato[k]; S.sessione = true; if (!Array.isArray(S.pensati)) S.pensati = []; if (!Array.isArray(S.vigilie)) S.vigilie = []; if (M) rimetti(salvato); if (!timer) timer = setInterval(battito, CFG.battito); }
  /** «dimentica quello che ti ho raccontato», e il pulsante che cancella la memoria */
  function dimentica() { salvato = null; Object.assign(S, { pausa: 0, pensiero: null, pensati: [], vigilie: [], giudizi: 0, frasi: 0, domande: 0, notte: '' }); if (M) rimetti(null); }
  // ---------- testi ----------
  const nome = () => { const n = root.joiNome693 ? root.joiNome693() : null; return n && sorte() < .3 ? ', ' + String(n).replace(/^\p{L}/u, x => x.toUpperCase()) : ''; }, su = s => s.replace(/^([¿¡«„“"\s]*)(\p{L})/u, (_, a, b) => a + b.toUpperCase());
  const dici = (k, l, v = {}) => t('j_frase', l, k, sorte(), ['n=' + nome(), ...Object.entries(v).map(([a, b]) => a + '=' + b)].join('\x1e')), riga = r => { const f = r.split('\x1f'); return { id: +f[0], tipo: +f[1], stato: +f[2], quando: +f[3], creato: +f[4], l: f[5], x: f[6], frase: f[7], tema: f[9] }; }, righe = s => s ? s.split('\x1e').map(riga) : [];
  const quando = (r, l, o) => t('j_quando', l, r.quando, o, r.tipo === 0 ? 1 : 0);
  // ---------- prima della risposta: gli impegni ----------
  /** torna la risposta se il messaggio riguarda un promemoria (o «basta domande»); gli eventi raccontati li registra in silenzio */
  function prima(testo, l, rel) {
    S.risposta = 0; S.detta = false; S.evento = false; if (!CFG.attivo || !M || !LG.includes(l)) return null; const o = ora(), fissa = rel && /minore|scorda/.test(rel.atto || ''); if (rel && /scorda/.test(rel.atto || '')) return null;
    const att = c('c_attesa'), b0 = c('c_basta'); S.att = att; S.risposta = c('c_leggi', testo, l, o); if (fissa && rel.atto !== 'relazione_minore') return null;   // chi dice la sua età in un promemoria: prima la risposta fissa, poi il promemoria
   
    const E = t('p_leggi', testo, l, o).split('\x1d'), che = E[0], R = che === 'quando' ? [] : righe(E[1]), r = R[0], a = s => { S.detta = true; return fissa ? { ...rel, testo: rel.testo + ' ' + s } : { atto: 'promemoria', testo: s, modulo693: true }; };
    S.evento = che === 'evento'; if (che === 'quando') return a(dici('quando', l, { x: E[1] })); if (che === 'vuoto') return a(dici('vuoto', l)); if (che === 'annullati') return a(dici('annullati', l)); if (che === 'elenco') return a(R.length ? dici('elenco', l, { x: R.map(r => r.x + (r.tipo < 2 ? ' (' + quando(r, l, o) + ')' : '')).join('; ') }) : dici('vuoto', l));
    if (che.startsWith('nuovo') && r) { let s = r.tipo === 3 ? dici('tema', l, { x: r.x }) : r.tipo === 2 ? dici('sess', l, { x: r.x }) : dici('preso', l, { x: r.x, q: quando(r, l, o) }); if (r.tipo === 0 && !S.nota) { S.nota = true; s += ' ' + dici('nota', l); } return a(s); }
    if (che === 'spostato' && r) return a(r.tipo === 1 ? dici('spostatoe', l, { q: quando(r, l, o) }) : dici('spostato', l, { x: r.x, q: quando(r, l, o) })); if (che === 'annullato' && r && r.tipo !== 1) return a(dici('annullato', l, { x: r.x })); if (che === 'fatto' && r && r.tipo !== 1) return a(dici('fatto', l));
    if (c('c_basta') !== b0) return a(dici('basta', l)); if (att >= 0 && S.risposta === -2 && !fissa) return a(dici('rifiuto', l)); return null;
  }
  /** nelle altre lingue, quando nessun modulo ha una risposta e la persona ha raccontato un impegno */
  const evento = l => M && S.evento && LG.includes(l) ? dici('evento', l) : null;
  // ---------- dopo la risposta: ciò che è scaduto, una domanda, un pensiero ----------
  function scaduti(o, sess, testo, l, soloOra) { const out = []; for (const r of righe(t('p_scaduti', o, sess ? 1 : 0, testo, l))) { if (soloOra && r.tipo !== 0) continue; if (r.tipo === 1 && out.some(x => x.tipo === 1)) continue; c('p_segna', r.id, 1); const v = LG.includes(r.l) ? r.l : l; if (r.tipo === 1 && o - r.quando > 14 * 1440) continue; out.push({ tipo: r.tipo, testo: r.tipo === 1 ? dici('seguito', v, { x: r.frase }) : r.tipo === 0 && o - r.quando > CFG.tardi ? dici('tardi', v, { x: r.x, q: quando(r, v, o) }) : dici('ricordo', v, { x: r.x }) }); } return out; }
  /** d: { tace, triste, fisso }. Torna i messaggi in più di Joi (di solito nessuno). tace: turno di crisi, di salute o di gioco; fisso: la risposta deve restare sola */
  async function dopo(testo, risposta, l, d) {
    if (!CFG.attivo || !M || !LG.includes(l)) return []; const o = ora(), nuova = S.sessione || Date.now() - S.ultimo > 6 * 36e5; S.ultimo = Date.now(); S.lingua = l; let v = null, nov = .5;
    try { const q = JoiSFT.contesto(testo, ''); v = tipizza(q, 0); if (v) { M.HEAPF32.set(v, X >> 2); const p = c('a_punti'); c('f_guarda', X, 1, 1, p, 0); nov = M.HEAPF32[p >> 2]; S.novita = nov; if (!d.tace) c('f_vista', X, 1); } } catch (e) { console.warn('mosca693', e); }
    if (d.tace) { S.risposta = 0; S.att = -1; c('c_lascia'); c('i_fatto', 0); S.ultimaAzione = 0; return []; }
    const w = testo.trim().split(/\s+/).length, dom = /[?？]/.test(testo), out = CFG.promemoria && !d.triste ? scaduti(o, nuova, testo, l, false) : []; S.sessione = false;
    if (S.att >= 0 && S.risposta === 1 && w < 30 && root.JoiRelazione) ricorda(S.domanda, testo.trim(), l); 
    if (!out.length && nuova && !d.triste && CFG.promemoria) for (const r of righe(t('p_vicini', o, 1440))) if (!S.vigilie.includes(r.id) && Math.floor(r.creato / 1440) < Math.floor(o / 1440)) { S.vigilie.push(r.id); out.push({ tipo: 4, testo: dici('vigilia', LG.includes(r.l) ? r.l : l, { x: r.frase }) }); break; }
    if (S.pausa > 0) S.pausa--; if (S.att >= 0 && S.risposta !== 1) S.pausa = S.risposta === -2 ? 6 : 3; if (d.triste) S.pausa = Math.max(S.pausa, 4);   // a chi non vuole rispondere, o lascia cadere la domanda, per qualche turno non si chiede altro
    // una domanda che cambia argomento si fa solo dopo un messaggio breve; se è pertinente, sempre
    // l'agente: rispondere e basta, fare una domanda, raccontare un pensiero
    const minore = !!(root.JoiRelazione && root.JoiRelazione._S.minore), q = CFG.domande ? c('c_scegli', testo, l, o, minore ? 1 : 0, sorte()) : -1, per = q >= 0 && c('c_pertinente'), basta = c('c_basta'), pens = S.pensiero && S.pensiero.l === l && CFG.pensieri && !(basta && o - basta < 43200), libera = (S.pausa <= 0 || CFG.forza) && !PESO.test(testo) && !out.length && !S.detta && !d.triste && !d.fisso && !/[?？]\s*["»”)]*\s*$/.test(risposta), am = 1 | (libera && q >= 0 && (per || !dom && w <= 6) ? 2 : 0) | (libera && pens ? 4 : 0);
    const ris = S.ultimaAzione === 1 ? (S.risposta || -1) : S.ultimaAzione === 2 ? (!dom && w >= 2 ? 1 : -1) : 0; let a = c('i_turno', ag, dom ? 1 : 0, d.triste ? 1 : 0, Math.min(1, w / 20), ris, per ? 1 : 0, nov, pens ? 1 : 0, am, 1) % 1000; if (CFG.forza && am >> CFG.forza & 1) a = CFG.forza;   // forza: solo per le prove
    c('i_fatto', a); S.ultimaAzione = a;
    S.risposta = 0; S.att = -1;
    if (a === 1) { const k = 'q_' + t('c_att', q); let s = dici(k, l); S.domanda = su(s); s = per ? su(s) : dici('ponte', l) + s; c('c_fatta', q, o); S.domande++; out.push({ tipo: 5, testo: s, domanda: true }); }
    else if (a === 2) { const p = S.pensiero; S.pensiero = null; out.push({ tipo: 6, testo: p.b ? dici('pensiero', l, { a: p.a, b: p.b }) : dici('pensierouno', l, { a: p.a }), domanda: true }); }
    return out;
  }
  const SEP = ' — ';
  function ricorda(q, testo, l) { const R = root.JoiRelazione._S, k = (q ? q + SEP : '') + testo; if (!R || !q || R.M.some(m => m.t === k)) return; const i = R.M.findIndex(m => m.t === testo); if (i >= 0 && testo.split(/\s+/).length > 3) return; if (i >= 0) R.M.splice(i, 1); R.M.push({ t: k, l, g: Date.now(), v: null, a: [] }); if (R.M.length > root.JoiRelazione.CFG.max) R.M.shift(); }
  // ---------- corpo fungiforme ----------
  /** toglie media e scarto (0 contesto, 1 risposta) */
  function tipizza(x, che) { if (!x || !N || x.length !== 192) return null; const o = new Float32Array(192), m = che * 384; for (let i = 0; i < 192; i++) o[i] = (x[i] - N[m + i]) / N[m + 192 + i]; return o; }
  function riga192(l, i) { const B = root.JoiSFT._banche[l], o = new Float32Array(192); for (let j = 0; j < 192; j++) o[j] = B.Q[i * 192 + j] * B.S[i]; return o; }
  /** per ogni candidata: novità (1 = mai detto niente di simile) e giudizio (−1…1) dalle sinapsi; il giudizio negativo sposta i punti, il resto pesa sulla scelta fra le candidate già vicine */
  function mosca(l, cand) {
    if (!CFG.attivo || !CFG.mosca || !M || !cand.length) return; try { const n = Math.min(cand.length, 60); for (let i = 0; i < n; i++) M.HEAPF32.set(tipizza(cand[i].i === undefined ? root.JoiSFT.risposta(cand[i].testo) : riga192(l, cand[i].i), 1), (X >> 2) + 192 * i); const p = X + 768 * 100; c('f_guarda', X, n, 0, p, p + 4 * n); let sp = false;
      for (let i = 0; i < n; i++) { const q = cand[i]; q.nov = M.HEAPF32[(p >> 2) + i]; q.giu = M.HEAPF32[(p >> 2) + n + i]; q.m693 = Math.exp(1.5 * (q.nov - 1) + 1.5 * q.giu); if (q.giu < -CFG.dose) { q.punti += CFG.pena * q.giu; sp = true; } } if (sp) cand.sort((a, b) => b.punti - a.punti); } catch (e) { console.warn('mosca693', e); }
  }
  function detta(testo) { if (!M || !CFG.mosca) return; try { M.HEAPF32.set(tipizza(root.JoiSFT.risposta(testo), 1), X >> 2); c('f_vista', X, 0); S.frasi++; } catch (e) { console.warn('mosca693', e); } }
  function giudica(testo, valore) { if (!M || !CFG.mosca) return; try { M.HEAPF32.set(tipizza(root.JoiSFT.risposta(testo), 1), X >> 2); c('f_dopamina', X, valore); S.giudizi++; } catch (e) { console.warn('mosca693', e); } }
  // ---------- sonno ----------
  const PESO = /\b(zelfdoding|zelfmoord|selbstmord\w*|selbsttötung|suizid\w*|sterbehilfe|sterben|stirbt|euthan\w*|eutan[aá]s\w*|overdos\w*|mort[oaie]|morire|lutto|funeral\w*|cancro|tumore|malat\w+|depress\w*|ansia|aborto|divorzi\w*|died|dead|death|dying|cancer|sick|illness|suicid\w*|abus\w*|divorc\w*|muri[oó]|muert\w*|cáncer|enferm\w*|décéd\w*|gestorben|krebs|krank\w*|overleden|kanker|ziek\w*|morreu|câncer|doen[çt]\w*|luto|deuil)\b/i;
  /** di notte: fra i ricordi della persona cerca due cose lontane che un percorso largo unisce (grafo di vg), prepara un pensiero e fa ripassare l'agente */
  function sonno() {
    if (!M || !CFG.attivo) return []; const L = [], R = root.JoiRelazione ? root.JoiRelazione._S : null, l = S.lingua, m = R ? R.M.filter(m => m.l === l && !m.t.includes(SEP) && !PESO.test(m.t) && m.t.split(/\s+/).length >= 3).slice(-60) : [];
    const v = c('a_vissute', ag), n = v > 20 ? c('a_ripassa', ag, 200) : 0; if (v) L.push('iniziativa: ' + v + ' esperienze' + (n ? ', ripassate ' + n + ' volte' : ''));
    if (m.length >= 6) { const s = M._malloc(4 * m.length), x = M._malloc(768 * m.length); m.forEach((q, i) => { const y = tipizza(root.JoiSFT.contesto(q.t, ''), 0); let z = 0; for (const a of y) z += a * a; z = Math.sqrt(z) || 1; M.HEAPF32.set(y.map(a => a / z), (x >> 2) + 192 * i); M.HEAPF32[(s >> 2) + i] = 1; });
      let ok = false; for (let k = 0; k < 6 && !ok; k++) { const r = t('s_notte', x, m.length, 192, s, 1 + Math.floor(sorte() * 1e6)).split('\x1f').map(Number); if (!k) { S.notte = 'ricordi diversi toccati: rimuginio ' + r[4].toFixed(2) + ', veglia ' + r[5].toFixed(2) + ', sogno ' + r[6].toFixed(2); L.push('pensieri del sonno su ' + m.length + ' ricordi · ' + S.notte); } if (r[0] < 0 || r[1] < 0 || r[3] > .8) continue; const a = m[r[0]].t, b = m[r[1]].t, c_ = [a, b].sort().join('|'); if (S.pensati.includes(c_)) continue; S.pensiero = { l, a, b }; S.pensati.push(c_); if (S.pensati.length > 60) S.pensati.shift(); S.sogni++; ok = true; L.push('legame trovato: «' + a + '» e «' + b + '» (percorso ' + r[2].toFixed(2) + ', somiglianza diretta ' + r[3].toFixed(2) + ')'); } M._free(s); M._free(x); }
    return L;
  }
  // ---------- il battito: i promemoria a orario arrivano da soli, se la pagina è aperta ----------
  let mostra = null, libera = null; function battito() { if (!M || !CFG.attivo || !CFG.promemoria || !mostra || libera && !libera()) return; try { const R = scaduti(ora(), false, '', S.lingua, true); if (R.length) mostra(R); } catch (e) { console.warn('promemoria693', e); } }
  // ---------- diagnostica ----------
  function linee() {
    if (!M) return [['moduli C++ (6.9.3)', errore ? 'errore: ' + errore : 'si caricano…']]; const z = c('i_z') >> 2, Z = Array.from(M.HEAPF32.subarray(z, z + 4)).map(x => x.toFixed(2)), Q = righe(t('p_salva')).filter(r => r.stato === 0);
    return [['memoria prospettica (6.9.3)', 'impegni in attesa: ' + Q.length + (Q.length ? ' · ' + Q.slice(0, 3).map(r => r.x || r.frase).join('; ') : '')], ['curiosità (6.9.3)', 'cose che so di te: ' + c('c_note') + ' su 16 · incertezza ' + c('c_incertezza').toFixed(1) + ' bit · domande fatte: ' + S.domande],
      ['iniziativa, agente CTCS-HRRL (6.9.3)', 'curiosità ' + Z[0] + ' · invadenza ' + Z[1] + ' · pensieri non detti ' + Z[2] + ' · distanza ' + Z[3] + ' · turni vissuti ' + c('i_volte') + ' · ultima azione: ' + ['risponde e basta', 'una domanda', 'un pensiero'][S.ultimaAzione]],
      ['corpo fungiforme (6.9.3)', 'frasi passate dal filtro: ' + S.frasi + ' · novità di ciò che hai scritto: ' + (S.novita == null ? '—' : S.novita.toFixed(2)) + ' · giudizi 👍👎: ' + S.giudizi], ['sonno e pensieri (6.9.3)', (S.notte || 'non ha ancora sognato') + (S.pensiero ? ' · un pensiero da raccontare' : '') + ' · legami trovati: ' + S.sogni]];
  }
  // ---------- il corpo: il worker usa lo stesso modulo, con i pesi già addestrati ----------
  async function perCorpo() { try { const w = await root.JoiSFT.blocco('j693_wasm'), p = leggiPesi(await root.JoiSFT.blocco('j693_pesi')); return { wasm: w, pesi: p.corpo ? { cpp: 1, pesi: p.corpo } : null }; } catch (e) { console.warn('corpo693', e); return null; } }
  root.JoiModuli = { carica, avvia, serializza, dimentica, prima, evento, dopo, mosca, detta, giudica, sonno, battito, linee, perCorpo, scaduti, CFG, S, ora, _c: c, _t: t, _righe: righe, pronta: () => !!M, collega: (l, f) => { libera = l; mostra = f; }, caso: f => { sorte = f; } };
})(typeof window !== 'undefined' ? window : globalThis);
