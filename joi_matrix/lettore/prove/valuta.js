/* Fa rispondere la catena della pagina a un elenco di domande (formato delle prove finali) e scrive tutto ciò che serve per tarare la fiducia. GPL-3.0.
 * Uso: node valuta.js <domande.json> <uscita.jsonl> [parte] [parti]      P={"ent":7,…} in JOI_P cambia i parametri della ricerca; JOI_FATTI=<uscita di fatti_val.js>: la fiducia tiene conto del modulo dei fatti, come nella pagina */
const fs = require('fs'), { J, carica } = require('./nodo659.js'), R = globalThis.JoiRisposta, C = globalThis.JoiConfronti, tok = s => globalThis.JoiSFT.gettoni(s).map(w => w.replace(/^.{1,5}'(?=..)/, '')).join(' ');
/** la regola delle prove finali (vere/prove/pagina_v1.js): un testo accettato a parole intere, o un numero entro il 3%.
 *  Da P4 la chiave passa per le stesse forme della risposta: prima «Colin O'Donoghue» era sbagliato perché l'apostrofo si toglieva solo da una parte. Vale per tutte le versioni */
function giusta(t, d) {
  const num = (t.match(/\d[\d.,\u00a0\u202f ]*/g) || []).flatMap(s => { const a = s.replace(/[\u00a0\u202f ]/g, '').replace(/[.,]$/, ''); return [parseFloat(a.replace(/,/g, '')), parseFloat(a.replace(/\./g, '').replace(',', '.'))]; }), k = ' ' + tok(t) + ' ';
  return d.testi.some(x => k.includes(' ' + x + ' ') || x.includes("'") && k.includes(' ' + tok(x) + ' ')) || d.numeri.some(n => num.some(m => Math.abs(m - n) <= .03 * Math.abs(n)));
}
/** Regola severa (24/12/2026): la risposta dev'essere proprio quella, non un elenco o una frase che la contiene.
 *  Una cosa sola: contiene un testo accettato con poche parole in più, o è una data con l'anno giusto, o un numero entro il 3%.
 *  Più cose: la prima dev'essere giusta, e giuste devono essere almeno due, o almeno la metà. Di un articolo conta solo la prima frase. */
const MES = /\b(?:jan|feb|mar|apr|mai|may|mag|giu|lug|ago|aug|set|sep|okt|oct|ott|nov|dic|dez|dec|déc|gen|ene|avr|abr|jui|jul|jun|fév|aoû|mrt|mei|mär)\p{L}*/iu;
const nucleo = r => { let t = String(r.risposta || r.testo || ''); if (r.tipo === 'conoscenza' || r.tipo === 'voce' || r.tipo === 'persone' || !r.tipo || r.tipo === 'kb') return (t.match(/^.*?[.!?…](?=\s|$)/s) || [t])[0]; const m = r.tipo === 'fatto' && t.match(/^.*?, [^,:]{2,45}?\s?: (.+)$/s); if (m) t = m[1]; return t.replace(/\.$/, ''); };
function stretta(t, d) {
  t = t.replace(/\s*\((?:\d{4}|dal testo in inglese|[^)]{0,60})\)/g, '').trim(); if (!giusta(t, d)) return false; const w = tok(t).split(' ').filter(Boolean), anno = /\b\d{3,4}\b/.test(t) && (MES.test(t) || w.length <= 2);
  if (anno && w.length <= 6) return true; const una = x => { const k = tok(x).split(' ').filter(Boolean), kk = ' ' + k.join(' ') + ' '; return d.testi.some(y => kk.includes(' ' + y + ' ') && k.length <= y.split(' ').length + Math.max(4, y.split(' ').length)) || d.numeri.length > 0 && k.length <= 5 && giusta(x, { testi: [], numeri: d.numeri }); };
  const v = t.split(/,\s+|;\s*|\s+(?:and|e|y|et|und|en|&)\s+/).filter(x => x.trim()); if (v.length < 2) return una(t); if (d.testi.some(y => ' ' + tok(t) + ' ' === ' ' + y + ' ')) return true;
  const ok = v.map(una), n = ok.filter(Boolean).length; if (!n) return una(t) && v.length === 2; return ok[0] && (n >= 2 || n >= v.length / 2);
}
module.exports = { giusta, stretta, nucleo, tok };
if (require.main === module) (async () => {
  const [, , inp, out, k = 0, n = 1] = process.argv, X = JSON.parse(fs.readFileSync(inp)).filter((_, i) => i % n == k); Object.assign(J.P, JSON.parse(process.env.JOI_P || '{}')); carica([...new Set(X.map(x => x.L))], { lettore: +(process.env.JOI_LETTORI || 2) }); const o = fs.createWriteStream(+n > 1 ? `${out}.${k}` : out), t0 = Date.now(), K = globalThis.JoiScelta.K || {}, FA = process.env.JOI_FATTI ? JSON.parse(fs.readFileSync(process.env.JOI_FATTI)) : {}; let i = 0, ok = 0, ns = 0, os = 0;
  for (const d of X) {
    const q = /[?？]\s*$/.test(d.q) ? d.q : d.q + '?', fa = FA[d.id + d.L], r = await R.rispondi(q, d.L, fa ? { testo: fa.t, s: fa.f } : null), g = r ? r.g.slice(0, 5).map(x => ({ t: x.t, f: +x.f.toFixed(4), w: +x.prob.toFixed(4), w1: +x.prob1.toFixed(4), ok: +giusta(x.t, d), k: r.pp[x.m.p].tipo[0], e: x.e })) : [], c = r && r.conf;
    const v = { id: d.id, L: d.L, f: d.f, m: d.m, q: d.q, p: g.length ? g[0].f : 0, g, c: c && { t: J.nome(c.v, d.L), ok: +giusta(J.nome(c.v, d.L), d), s: +c.s.toFixed(3) }, sa: d.testi.slice(0, 3), n: d.numeri }, sicura = g.length && g[0].f >= (K.sicura || .9);
    ok += g.length ? g[0].ok : 0; if (sicura) { ns++; os += g[0].ok; } o.write(JSON.stringify(v) + '\n'); if (++i % 50 === 0) console.log(k, i, X.length, 'giuste', (ok / i).toFixed(3), 'sicure', ns, os, Math.round((Date.now() - t0) / i), 'ms l’una');
  } o.end(() => console.log('fine', k, i, 'giuste', (ok / i).toFixed(3), 'sicure', ns, 'giuste', os));
})();
