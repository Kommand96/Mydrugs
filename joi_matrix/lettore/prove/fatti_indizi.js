/* Mette insieme, per ogni domanda a cui il modulo dei fatti risponde, i suoi indizi e ciò che ne pensa la lettura. GPL-3.0.
 * Uso: node fatti_indizi.js <uscita.jsonl> <risposte: fatti_val.js> <letti: valuta.js, separati da virgole>     node fatti_indizi.js <uscita.jsonl> --facili <parti di facili.js, separate da virgole> */
const fs = require('fs'), path = require('path'), _ = require('./nodo659.js'), { J: F } = require('../../vere/prove/nodo.js'), Sc = globalThis.JoiScelta, LL = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'];
(async () => {
  const [, , out, a, b] = process.argv, o = []; for (const l of LL) await F.prepara(l); const X = a === '--facili' ? b.split(',').flatMap(f => JSON.parse(fs.readFileSync(f))).filter(x => x.fatto).map(x => ({ id: 'f' + x.i, L: x.L, q: x.q, ok: x.fok, t: x.t, f: x.f, okl: x.ok })) : (() => { const R = JSON.parse(fs.readFileSync(a)); return b.split(',').flatMap(f => fs.readFileSync(f, 'utf8').trim().split('\n').map(JSON.parse)).filter(x => R[x.id + x.L]).map(x => ({ id: x.id, L: x.L, q: x.q, m: x.m, ok: R[x.id + x.L].ok, t: x.g.length ? x.g[0].t : null, f: x.p, okl: x.g.length ? x.g[0].ok : 0, g: x.g.slice(0, 3).map(y => y.t) })); })();
  for (const x of X) { const u = await F.rispondi(/[?？]\s*$/.test(x.q) ? x.q : x.q + '?', x.L); if (!u) continue; o.push(JSON.stringify({ ...x, ok: +!!x.ok, okl: +!!x.okl, fatto: u.testo, i: u.intento, v: Sc.indiziFatto(u, x.t, x.f, x.g) })); }
  fs.writeFileSync(out, o.join('\n') + '\n'); console.log(o.length);
})();
