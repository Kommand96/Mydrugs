/* Joi 6.6 — l'esperienza da cui parte la metacognizione: per ogni domanda con risposta nota si registra che cosa pensava ogni componente della risposta trovata, e se era giusta. GPL-3.0.
 * Uso: node esperienza.js <uscita.jsonl> <parte> <parti> <domande.json|jsonl>…      riprende da dove era arrivato; l'ordine è mescolato con un seme fisso, così anche una parte è un campione */
'use strict'; const fs = require('fs'), { J, C, F, Sc } = require('./nodo660.js'), { giusta, stretta, nucleo } = require('../../lettore/prove/valuta.js'), [, , uscita, parte, parti, ...ff] = process.argv; let ultima = null; const r4 = x => +(+x).toFixed(4);
globalThis.JoiMeta = { giudica: async o => { ultima = o; return null; } };
(async () => {
  const leggi = f => { const t = fs.readFileSync(f, 'utf8').trim(), ins = f.split('/').pop().split('.')[0]; return (t[0] === '[' ? JSON.parse(t) : t.split('\n').map(x => JSON.parse(x))).map(x => ({ ...x, ins })); }; let s = 660; const caso = () => (s = Math.imul(s ^ s >>> 15, 0x2c1b3c6d) + 0x297a2d39 | 0, (s >>> 0) / 4294967296), X = ff.flatMap(leggi).map(x => [caso(), x]).sort((a, b) => a[0] - b[0]).map(x => x[1]).filter((_, i) => i % parti === +parte);
  const fatte = new Set(fs.existsSync(uscita) ? fs.readFileSync(uscita, 'utf8').trim().split('\n').filter(Boolean).map(x => { const r = JSON.parse(x); return r.ins + r.id + r.L; }) : []); let n = 0, t0 = Date.now();
  for (const x of X) {
    if (fatte.has(x.ins + x.id + x.L)) continue; ultima = null; const q = /[?？]\s*$/.test(x.q) ? x.q : x.q + '?', u = await F.rispondi(q, x.L), c = await C.rispondi(q, x.L, u, false), o = ultima; if (!o) { fs.appendFileSync(uscita, JSON.stringify({ id: x.id, L: x.L, ins: x.ins, vuota: 1 }) + '\n'); continue; }
    const Q = await J.capisci(q), T = Sc.tipi(Q.h), so = o.r ? Sc.sostegni({ ...o.r, g: o.g }) : [];
    const riga = { id: x.id, L: x.L, ins: x.ins, src: x.f, q, sa: r4(Q.sa), co: r4(Q.co), T: Sc.famiglia ? Sc.famiglia(T) : [...T].map((v, i) => [v, i]).sort((a, b) => b[0] - a[0]).slice(0, 12).map(z => [z[1], +z[0].toFixed(2)]), fatto: u ? { t: u.testo, i: u.intento, ff: r4(o.ff), ok: +giusta(u.testo, x), st: +stretta(nucleo({ testo: u.testo, tipo: 'fatto' }), x) } : null,
      g: o.g.slice(0, 6).map((y, i) => ({ t: y.t, f: r4(y.f), ok: +giusta(y.t, x), st: +stretta(y.t, x), a: u ? Sc.accordo(u, y.t) : 0, nb: so[i] ? so[i].nb : 0, s: +(o.r.pp[y.m.p].tipo === 'scheda'), v: [...y.v].map(z => +(+z).toFixed(3)) })), detto: c ? { t: c.risposta || c.testo, f: r4(c.fiducia || 0), l: c.livello, ok: +giusta(c.testo, x) } : null };
    fs.appendFileSync(uscita, JSON.stringify(riga) + '\n'); if (++n % 10 === 0) console.log(n, X.length, Math.round((Date.now() - t0) / n), 'ms');
  } console.log('fatto', n);
})();
