/* Sceglie, con i moduli della pagina, i brani di un elenco di domande e li scrive interi: poi strumenti/leggi_tutti.py li legge in blocco e prove/unione.js prova come unire le risposte. GPL-3.0.
 * Uso: node brani_val.js <domande.json> <uscita.jsonl> [parte] [parti]      JOI_P='{"totale":40,"schede":8}' */
const fs = require('fs'), { J, carica } = require('./nodo659.js'); (async () => {
  const [, , inp, out, k = 0, n = 1] = process.argv, X = JSON.parse(fs.readFileSync(inp)).filter((_, i) => i % n == k); Object.assign(J.P, { totale: 40, schede: 8 }, JSON.parse(process.env.JOI_P || '{}')); carica([...new Set(X.map(x => x.L))]); const o = fs.createWriteStream(+n > 1 ? `${out}.${k}` : out), t = Date.now(); let i = 0;
  for (const d of X) {
    const q = /[?？]\s*$/.test(d.q) ? d.q : d.q + '?', r = await J.prepara(q, d.L), a3 = v => +v.toFixed(4);
    if (!o.write(JSON.stringify({ d, q: J.nfkc(q), E: r.E.slice(0, 7).map(e => [e.e, a3(e.s ?? 0)]), pp: r.pp.map(p => p.tipo === 'scheda' ? { k: 1, t: p.t, b: p.b, e: p.e, s: a3(p.s), sp: p.sp } : { k: 0, t: p.t, b: p.b, e: p.e, s: a3(p.s), c: a3(p.c), r: p.r, i: p.i }) }) + '\n')) await new Promise(s => o.once('drain', s));
    if (++i % 200 === 0) console.log(k, i, X.length, Math.round((Date.now() - t) / i), 'ms l’una');
  } o.end(() => console.log('fine', k, i));
})();
