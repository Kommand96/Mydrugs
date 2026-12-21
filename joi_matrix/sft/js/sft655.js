/* Joi 6.5.5 — sft655.js: la scelta della risposta addestrata su conversazioni (SFT), in sette lingue. GPL-3.0.
 * Codificatore doppio addestrato in sft/strumenti/addestra.py (numpy, gradienti scritti a mano) su coppie
 * (battuta dell'utente [+ battuta precedente di Joi] -> risposta) da Hannah-Datasets (Persona-Chat, SODA,
 * Conversation Chronicles, personalità) e da allenai/prosocial-dialog, tradotte in locale con OPUS-MT.
 *   contesto c = norm(Wu·H(utente) + Wp·H(precedente))   risposta r = norm(Wr·H(risposta))
 *   H(testo) = Σ E[caratteristica] / √n   (parole, coppie di parole, n-grammi di caratteri 3-4; hash FNV-1a)
 * Le caratteristiche sono identiche a sft/strumenti/caratteristiche.py (prove/parita.js lo verifica).
 * I dati (E in int8 con scala per riga, proiezioni in float32, banche delle risposte per lingua) stanno in blocchi
 * <script type="application/octet-stream" id="j655_…" data-gz="1"> e si leggono solo quando servono.
 */
(function (root) {
  'use strict';
  const D_BIT = 18, D = 1 << D_BIT;
  const LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'];

  // ---------- caratteristiche (identiche a caratteristiche.py) ----------
  const RE_APO = /[\u2019\u2018`\u00b4]/g, RE_SEGNI = /\p{M}/gu, RE_ALNUM = /[\p{L}\p{N}]/u;
  const eEmoji = cp => (cp >= 0x2600 && cp <= 0x27BF) || (cp >= 0x1F000 && cp <= 0x1FAFF);
  function normalizza(s) { return String(s).replace(RE_APO, "'").toLowerCase().normalize('NFD').replace(RE_SEGNI, ''); }
  function gettoni(s) {
    const a = Array.from(normalizza(s)), out = [];
    let cur = '';
    for (let i = 0; i < a.length; i++) {
      const ch = a[i];
      if (RE_ALNUM.test(ch)) cur += ch;
      else if (ch === "'" && cur && i + 1 < a.length && RE_ALNUM.test(a[i + 1])) cur += ch;
      else {
        if (cur) { out.push(cur); cur = ''; }
        if (eEmoji(ch.codePointAt(0))) out.push(ch);
      }
    }
    if (cur) out.push(cur);
    return out;
  }
  function fnv(s) {
    let h = 0x811c9dc5;
    for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
    return h >>> 0;
  }
  const cacheTok = new Map();
  function hashGettone(t) {
    let r = cacheTok.get(t);
    if (r) return r;
    r = [fnv('w|' + t) % D];
    const cps = Array.from(t);
    if (cps.length > 1 && !eEmoji(t.codePointAt(0))) {
      const w = ['<', ...cps, '>'];
      for (const n of [3, 4]) for (let k = 0; k + n <= w.length; k++) r.push(fnv('c|' + w.slice(k, k + n).join('')) % D);
    }
    if (cacheTok.size < 400000) cacheTok.set(t, r);
    return r;
  }
  function caratteristiche(s, maxGettoni = 60) {
    const g = gettoni(s).slice(0, maxGettoni), f = [];
    for (const t of g) for (const h of hashGettone(t)) f.push(h);
    for (let i = 0; i + 1 < g.length; i++) f.push(fnv('b|' + g[i] + ' ' + g[i + 1]) % D);
    return f;
  }

  // ---------- modello ----------
  let M = null, caricando = null;
  const banche = {};          // lingua -> { testi, fonti, R: Float32Array(N*k) }
  const stato = { ultimo: null, usi: 0, perLingua: {}, errori: 0, recenti: [] };   // recenti: risposte già date, da non ripetere

  async function blocco(id) {
    const e = document.getElementById(id);
    if (!e) throw new Error('blocco ' + id + ' assente');
    const buf = await (await fetch('data:application/octet-stream;base64,' + e.textContent.trim())).arrayBuffer();
    if (e.getAttribute('data-gz') !== '1') return new Uint8Array(buf);
    return new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  }
  // formato del modello: intestazione JSON (lunghezza in 4 byte) + E int8 (D*d) + scale float32 (D) + Wu, Wp, Wr float32 (d*k)
  function daBuffer(u8) {
    const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
    const lh = dv.getUint32(0, true);
    const meta = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + lh)));
    let o = 4 + lh; o = (o + 3) & ~3;
    const { d, k } = meta;
    const E = new Int8Array(u8.buffer, u8.byteOffset + o, D * d); o += D * d;
    const copia = n => { const a = new Float32Array(n); new Uint8Array(a.buffer).set(u8.subarray(o, o + 4 * n)); o += 4 * n; return a; };
    const sc = copia(D), Wu = copia(d * k), Wp = copia(d * k), Wr = copia(d * k);
    return { meta, d, k, E, sc, Wu, Wp, Wr };
  }
  function usaModello(m) { M = m; return M; }
  async function prepara() {
    if (M) return M;
    if (!caricando) caricando = blocco('j655_modello').then(u8 => usaModello(daBuffer(u8)));
    return caricando;
  }
  function Hvec(testo) {
    const h = new Float32Array(M.d);
    if (!testo) return h;
    const f = caratteristiche(testo);
    if (!f.length) return h;
    const w = 1 / Math.sqrt(f.length), d = M.d, E = M.E, sc = M.sc;
    for (const j of f) {
      const s = w * sc[j], o = j * d;
      for (let t = 0; t < d; t++) h[t] += s * E[o + t];
    }
    return h;
  }
  function proietta(h, W, out) {
    const d = M.d, k = M.k;
    for (let i = 0; i < d; i++) { const x = h[i]; if (!x) continue; const o = i * k; for (let j = 0; j < k; j++) out[j] += x * W[o + j]; }
    return out;
  }
  function norma(v) { let s = 0; for (const x of v) s += x * x; s = Math.sqrt(s) || 1e-6; for (let i = 0; i < v.length; i++) v[i] /= Math.max(s, 1e-6); return v; }
  function contesto(utente, precedente) {
    const c = new Float32Array(M.k);
    proietta(Hvec(utente), M.Wu, c);
    if (precedente) proietta(Hvec(precedente), M.Wp, c);
    return norma(c);
  }
  function risposta(testo) { return norma(proietta(Hvec(testo), M.Wr, new Float32Array(M.k))); }

  // peso per fonte (meta.pesi_fonte, tarato sulla validazione), trasformato in spostamento del coseno: log(peso)/scala
  function pesiFonte(F) { const p = (M.meta && M.meta.pesi_fonte) || {}, sc = M.meta.scala || 20; return Float32Array.from(F, f => Math.log(p[f] || 1) / sc); }
  async function banca(lingua) {
    if (banche[lingua]) return banche[lingua];
    await prepara();
    const js = JSON.parse(new TextDecoder().decode(await blocco('j655_banca_' + lingua)));
    const N = js.testi.length, k = M.k, R = new Float32Array(N * k);
    for (let i = 0; i < N; i++) R.set(risposta(js.testi[i]), i * k);
    banche[lingua] = { testi: js.testi, fonti: js.fonti, F: js.F, R, lw: pesiFonte(js.F) };
    return banche[lingua];
  }
  function pronta(lingua) { return !!(M && banche[lingua]); }

  // le n risposte migliori (coseno) per la battuta dell'utente; escludi: testi da non ripetere
  function migliori(lingua, utente, precedente, n = 6, escludi = null) {
    const B = banche[lingua];
    if (!B || !M) return [];
    const c = contesto(utente, precedente), k = M.k, R = B.R, N = B.testi.length;
    const top = [];   // [cos, i] in ordine decrescente, al massimo n + 8
    const lim = n + 8 + stato.recenti.length;
    for (let i = 0; i < N; i++) {
      let s = 0; const o = i * k;
      for (let j = 0; j < k; j++) s += c[j] * R[o + j];
      s += B.lw[B.fonti[i]];   // peso della fonte (in unità di coseno; 0 se non tarato)
      if (top.length < lim || s > top[top.length - 1][0]) {
        let p = top.length; top.push([s, i]);
        while (p > 0 && top[p - 1][0] < s) { top[p] = top[p - 1]; p--; }
        top[p] = [s, i];
        if (top.length > lim) top.pop();
      }
    }
    const ex = new Set([...(escludi || []), ...stato.recenti].filter(Boolean).map(t => normalizza(t).trim()));
    const nu = normalizza(utente).trim();
    const out = [];
    for (const [s, i] of top) {
      const t = B.testi[i], nt = normalizza(t).trim();
      if (nt === nu || ex.has(nt)) continue;
      out.push({ testo: t, cos: s - B.lw[B.fonti[i]], punti: s, fonte: B.F[B.fonti[i]] });
      if (out.length >= n) break;
    }
    return out;
  }
  // soglia di fiducia tarata sulla validazione (vedi sft/risultati): sotto, la frase dell'utente è lontana da ciò che il
  // modello ha visto in addestramento, e Joi lascia la parola agli altri moduli
  function soglia(lingua) { return M && M.meta.soglie ? (M.meta.soglie[lingua] ?? M.meta.soglie.en) : 1; }

  // scelta pesata fra le prime n: probabilità ∝ exp(scala·cos) (la stessa scala dell'addestramento) × moltiplicatore
  function scegli(lingua, utente, precedente, opz = {}) {
    try {
      const cand = migliori(lingua, utente, precedente, opz.n || 6, opz.escludi);
      if (!cand.length) return null;
      const fiducia = cand[0].cos >= soglia(lingua);
      const scala = (M.meta.scala || 20), molt = opz.moltiplicatore || (() => 1);
      const w = cand.map(c => Math.exp(scala * (c.punti - cand[0].punti)) * Math.max(0.05, molt(c.testo)));
      const tot = w.reduce((a, b) => a + b, 0);
      let r = (opz.caso ? opz.caso() : Math.random()) * tot, k = 0;
      for (; k < cand.length - 1; k++) { r -= w[k]; if (r <= 0) break; }
      const ris = { testo: cand[k].testo, cos: cand[k].cos, primo: cand[0].cos, fiducia, soglia: soglia(lingua), lingua, fonte: cand[k].fonte, candidati: cand };
      stato.ultimo = ris;
      return ris;
    } catch (e) { stato.errori++; console.warn('sft655', e); return null; }
  }
  function usata(ris) { if (!ris) return; stato.recenti.push(ris.testo); if (stato.recenti.length > 20) stato.recenti.shift(); stato.usi++; stato.perLingua[ris.lingua] = (stato.perLingua[ris.lingua] || 0) + 1; }
  function linea() {
    if (!M) return 'non ancora caricato (si carica alla prima frase o dopo l\'avvio) · 7 lingue';
    const u = stato.ultimo;
    return 'codificatore doppio ' + M.d + '→' + M.k + ' · banche pronte: ' + (Object.keys(banche).join(', ') || 'nessuna')
      + ' · risposte usate: ' + stato.usi + (Object.keys(stato.perLingua).length ? ' (' + Object.entries(stato.perLingua).map(([l, n]) => l + ' ' + n).join(', ') + ')' : '')
      + (u ? ' · ultima: «' + u.testo.slice(0, 60) + (u.testo.length > 60 ? '…' : '') + '» coseno ' + u.cos.toFixed(3) + ' (soglia ' + u.soglia.toFixed(3) + ', ' + (u.fiducia ? 'sicura' : 'incerta') + ', fonte ' + u.fonte + ')' : '');
  }

  root.JoiSFT = { LINGUE, normalizza, gettoni, fnv, caratteristiche, daBuffer, usaModello, prepara, banca, pronta, contesto, risposta, migliori, scegli, usata, soglia, linea, stato, _banche: banche,
    _bancaDa(lingua, js) { const N = js.testi.length, k = M.k, R = new Float32Array(N * k); for (let i = 0; i < N; i++) R.set(risposta(js.testi[i]), i * k); banche[lingua] = { testi: js.testi, fonti: js.fonti, F: js.F, R, lw: pesiFonte(js.F) }; return banche[lingua]; } };
})(typeof window !== 'undefined' ? window : globalThis);
