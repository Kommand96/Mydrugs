/* Joi 6.5.9 — gettoni659.js: divide il testo nei pezzi del lettore (Unigram, vocabolario ridotto di Multilingual-MiniLM, MIT). GPL-3.0.
 * Stessi pezzi della libreria «tokenizers»: NFKC, parole separate da spazi, «▁» davanti a ogni parola, cammino di punteggio massimo. */
(function (root) {
  'use strict';
  let V = null, P = null, MAX = 0, IG = 0; const cache = new Map();
  // voci: testo con un pezzo per riga; punti: Float32Array
  function usa(voci, punti) { const r = voci.split('\n'); V = new Map(); P = punti; let m = 0; MAX = 0; for (let i = 0; i < r.length; i++) { V.set(r[i], i); if (i > 3 && P[i] < m) m = P[i]; if (r[i].length > MAX) MAX = r[i].length; } IG = m - 10; cache.clear(); }
  function parola(w) {   // -> [id, lunghezza in caratteri, …]
    const c = cache.get(w); if (c) return c; const n = w.length, s = new Float64Array(n + 1).fill(-1e300), da = new Int32Array(n + 1), id = new Int32Array(n + 1); s[0] = 0;
    for (let i = 0; i < n; i++) {
      if (s[i] < -1e299) continue; const cp = w.codePointAt(i) > 0xffff ? 2 : 1; let uno = false;
      for (let j = i + 1; j <= n && j - i <= MAX; j++) { const k = V.get(w.slice(i, j)); if (k === undefined || k < 4) continue; if (j - i === cp) uno = true; const p = s[i] + P[k]; if (p > s[j]) { s[j] = p; da[j] = i; id[j] = k; } }
      if (!uno) { const j = i + cp, p = s[i] + IG; if (p > s[j]) { s[j] = p; da[j] = i; id[j] = 3; } }
    }
    const o = []; for (let j = n; j > 0; j = da[j]) o.push([id[j], j - da[j]]); o.reverse(); const r = []; for (const [k, l] of o) { if (k === 3 && r.length && r[r.length - 2] === 3) r[r.length - 1] += l; else r.push(k, l); }
    if (cache.size > 60000) cache.clear(); cache.set(w, r); return r;
  }
  /** testo già in NFKC -> { ids, a, z }: pezzi e posizioni nel testo */
  function dividi(t, max) { const ids = [], a = [], z = [], re = /[^\s\u0085]+/g; let m; while ((m = re.exec(t)) && (!max || ids.length < max)) { const r = parola('▁' + m[0]); let p = m.index - 1; for (let i = 0; i < r.length; i += 2) { ids.push(r[i]); a.push(Math.max(p, m.index)); p += r[i + 1]; z.push(Math.max(p, a[a.length - 1] + 1)); } } if (max && ids.length > max) { ids.length = a.length = z.length = max; } return { ids, a, z }; }
  root.JoiGettoni = { usa, dividi, pronto: () => !!V };
})(typeof window !== 'undefined' ? window : globalThis);
