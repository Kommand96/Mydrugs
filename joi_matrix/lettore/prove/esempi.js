/* Prepara per ogni domanda i brani che la pagina leggerebbe. Uso: node esempi.js <domande.json [{id, L, q}]> <uscita.jsonl> [parte] [parti] */
const fs = require('fs'), { J, carica } = require('./nodo659.js'); (async () => {
  const [, , inp, out, k = 0, n = 1] = process.argv, X = JSON.parse(fs.readFileSync(inp)).filter((_, i) => i % n == k), LL = [...new Set(X.map(x => x.L))]; carica(LL); const o = fs.createWriteStream(+n > 1 ? `${out}.${k}` : out), t = Date.now(); let i = 0;
  for (const x of X) {
    const r = await J.prepara(x.q, x.L), Q = f => J.G.qid[f];
    o.write(JSON.stringify({ id: x.id, L: x.L, q: J.nfkc(x.q), E: r.E.slice(0, 7).map(e => Q(e.e)), pp: r.pp.map(p => ({ k: p.tipo === 'scheda' ? 1 : 0, t: p.t, b: p.b, e: Q(p.e), s: +p.s.toFixed(3), sp: p.sp && p.sp.map(([a, z, f, rel]) => [a, z, f < 0 ? 0 : rel < 0 ? Q(J.G.sog[f]) : (J.G.ko[f] & 3) === 0 ? Q(J.G.x[f]) : 0, rel]) })) }) + '\n');
    if (++i % 500 === 0) console.log(k, i, X.length, Math.round((Date.now() - t) / i), 'ms l’una');
  } o.end(() => console.log('fine', k, i));
})();
