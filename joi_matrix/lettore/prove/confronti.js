/* Estrae dalle domande di Mintaka le due cose confrontate e le loro grandezze, con lo stesso codice della pagina. GPL-3.0.
 * Uso: node confronti.js estrai <uscita.jsonl>  |  node confronti.js misura      (validazione: precisione per fasce di nettezza) */
const fs = require('fs'), { J, carica } = require('./nodo659.js'), C = globalThis.JoiConfronti, LL = ['it', 'en', 'es', 'fr', 'de', 'pt']; carica(LL, { solo: 'grafo' });
const tipo = {}; for (const s of ['train', 'dev']) for (const x of JSON.parse(fs.readFileSync(`/home/user/vere/mintaka/${s}.json`))) tipo['mi' + x.id] = x.complexityType;
const D = fs.readFileSync('/home/user/vere/legate.jsonl', 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)).filter(d => d.f === 'mintaka' && (d.p === 'train' || d.p === 'val')), giusta = d => new Set(d.ris.filter(r => r[0] === 'entity' && r[1]).map(r => +r[1].slice(1)));
if (process.argv[2] === 'estrai') {
  const o = fs.createWriteStream(process.argv[3]); let n = 0; for (const d of D) { const g = giusta(d); for (const L of LL) { if (!d.q[L]) continue; const r = C.estrai(d.q[L], L); if (!r) continue; const t = g.has(J.G.qid[r.x]) ? 1 : g.has(J.G.qid[r.y]) ? -1 : 0; o.write(JSON.stringify({ id: d.id, p: d.p, L, tipo: tipo[d.id], g: r.g, d: r.d, t }) + '\n'); n++; } } o.end(() => console.log('scritte', n));
} else {
  const o = []; for (const d of D) if (d.p === 'val') for (const L of LL) { const r = d.q[L] && C.confronta(d.q[L], L); if (r) o.push({ s: r.s, ok: giusta(d).has(J.G.qid[r.v]), L, q: d.q[L], v: J.nome(r.v, L), c: r.c, tipo: tipo[d.id] }); } o.sort((a, b) => b.s - a.s);
  for (const q of [.25, .5, .75, 1]) { const k = Math.floor(o.length * q); console.log('le più nette', k, 'giuste', (o.slice(0, k).filter(x => x.ok).length / k).toFixed(3), 'soglia', o[k - 1].s.toFixed(3)); } for (let i = 0; i < o.length; i += Math.ceil(o.length / 24)) console.log(o[i].s.toFixed(2), o[i].ok, o[i].L, o[i].q, '→', o[i].v, o[i].c.join());
}
