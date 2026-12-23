// Prove della ricerca col codice della pagina. Uso: node tara_sapere.js componenti <L> <va|te> <n> <uscita>
// Per ogni domanda salva le prove di vicinanza dei candidati migliori: la griglia dei pesi (tara_sapere.py) lavora su queste.
'use strict'; globalThis.JOI_TARATURA = 1; const fs = require('fs'), { apri, J } = require('./nodo.js'), [, , , L, parte, n, usc] = process.argv, D = parte === 'sviluppo' ? JSON.parse(fs.readFileSync(__dirname + '/sviluppo.json', 'utf8')).map(d => [d.q[L], -1, d.a]) : JSON.parse(fs.readFileSync(`${process.env.JOI_VITAE || '/home/user/vitae'}/prove_${L}.json`, 'utf8'))[parte].slice(0, +n);
const B = apri(L), SIN = [0, 0.25, 0.5], out = [];
for (const [q, giusto, tipo] of D) {
  const r = { q, giusto, tipo, c: {} }, pp = SIN.map(s => J._parti(q, L, s)), p = pp[0], set = new Set(giusto >= 0 ? [giusto] : []), mig = (v, k) => { const t = []; for (let i = 0; i < v.length; i++) { if (t.length < k || v[i] > v[t[t.length - 1]]) { let z = t.length; while (z > 0 && v[t[z - 1]] < v[i]) z--; t.splice(z, 0, i); if (t.length > k) t.pop(); } } return t; };
  const re = parte === 'sviluppo' ? new RegExp(tipo, 'iu') : null;
  for (const v of [p.cos, ...pp.map(x => x.b), ...pp.map(x => x.b2)]) for (const i of mig(v, 25)) set.add(i); for (const i of p.tit.keys()) set.add(i); for (const i of p.titSin.keys()) set.add(i);
  for (const i of set) r.c[i] = [+p.cos[i].toFixed(4), ...pp.map(x => +(x.b[i]).toFixed(3)), ...pp.map(x => +(x.b2[i]).toFixed(3)), +(p.tit.get(i) || 0).toFixed(3), +(p.titSin.get(i) || 0).toFixed(3)]; r.bm = [...pp.map(x => x.bm), ...pp.map(x => x.bm2)]; if (re) r.giusti = [...set].filter(i => re.test(B.A[i][0])); r.tipoD = J.tipoDomanda(q); r.k = +J.cancello(q).toFixed(3); out.push(r);
}
fs.writeFileSync(usc, JSON.stringify(out)); console.log(L, parte, out.length);
