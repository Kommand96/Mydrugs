/* Fa rispondere la catena della pagina a un elenco di domande (formato delle prove finali) e scrive tutto ciò che serve per tarare la fiducia. GPL-3.0.
 * Uso: node valuta.js <domande.json> <uscita.jsonl> [parte] [parti]      P={"ent":7,…} in JOI_P cambia i parametri della ricerca; JOI_FATTI=<uscita di fatti_val.js>: la fiducia tiene conto del modulo dei fatti, come nella pagina */
const fs = require('fs'), { J, carica } = require('./nodo659.js'), R = globalThis.JoiRisposta, C = globalThis.JoiConfronti, tok = s => globalThis.JoiSFT.gettoni(s).map(w => w.replace(/^.{1,5}'(?=..)/, '')).join(' ');
/** la regola delle prove finali (vere/prove/pagina_v1.js): un testo accettato a parole intere, o un numero entro il 3% */
function giusta(t, d) {
  const num = (t.match(/\d[\d.,\u00a0\u202f ]*/g) || []).flatMap(s => { const a = s.replace(/[\u00a0\u202f ]/g, '').replace(/[.,]$/, ''); return [parseFloat(a.replace(/,/g, '')), parseFloat(a.replace(/\./g, '').replace(',', '.'))]; }), k = ' ' + tok(t) + ' ';
  return d.testi.some(x => k.includes(' ' + x + ' ')) || d.numeri.some(n => num.some(m => Math.abs(m - n) <= .03 * Math.abs(n)));
}
module.exports = { giusta, tok };
if (require.main === module) (async () => {
  const [, , inp, out, k = 0, n = 1] = process.argv, X = JSON.parse(fs.readFileSync(inp)).filter((_, i) => i % n == k); Object.assign(J.P, JSON.parse(process.env.JOI_P || '{}')); carica([...new Set(X.map(x => x.L))], { lettore: +(process.env.JOI_LETTORI || 2) }); const o = fs.createWriteStream(+n > 1 ? `${out}.${k}` : out), t0 = Date.now(), K = globalThis.JoiScelta.K || {}, FA = process.env.JOI_FATTI ? JSON.parse(fs.readFileSync(process.env.JOI_FATTI)) : {}; let i = 0, ok = 0, ns = 0, os = 0;
  for (const d of X) {
    const q = /[?？]\s*$/.test(d.q) ? d.q : d.q + '?', fa = FA[d.id + d.L], r = await R.rispondi(q, d.L, fa ? { testo: fa.t, s: fa.f } : null), g = r ? r.g.slice(0, 5).map(x => ({ t: x.t, f: +x.f.toFixed(4), w: +x.prob.toFixed(4), w1: +x.prob1.toFixed(4), ok: +giusta(x.t, d), k: r.pp[x.m.p].tipo[0], e: x.e })) : [], c = r && r.conf;
    const v = { id: d.id, L: d.L, f: d.f, m: d.m, q: d.q, p: g.length ? g[0].f : 0, g, c: c && { t: J.nome(c.v, d.L), ok: +giusta(J.nome(c.v, d.L), d), s: +c.s.toFixed(3) }, sa: d.testi.slice(0, 3), n: d.numeri }, sicura = g.length && g[0].f >= (K.sicura || .9);
    ok += g.length ? g[0].ok : 0; if (sicura) { ns++; os += g[0].ok; } o.write(JSON.stringify(v) + '\n'); if (++i % 50 === 0) console.log(k, i, X.length, 'giuste', (ok / i).toFixed(3), 'sicure', ns, os, Math.round((Date.now() - t0) / i), 'ms l’una');
  } o.end(() => console.log('fine', k, i, 'giuste', (ok / i).toFixed(3), 'sicure', ns, 'giuste', os));
})();
