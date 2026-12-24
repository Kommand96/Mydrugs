/* Prova a tavolino come unire le risposte già lette (strumenti/leggi_tutti.py): quanti brani, quante schede, quali pesi. Niente reti da far girare: pochi secondi a prova. GPL-3.0.
 * Uso: node unione.js <brani.jsonl,…> <letti.jsonl[+letti dal grande.jsonl]> '<[{"schede":6,"totale":16}, …]>' [uscita.jsonl della prima configurazione] [risposte del modulo dei fatti: uscita di fatti_val.js] */
const fs = require('fs'), rl = require('readline'), { J, carica } = require('./nodo659.js'), { giusta } = require('./valuta.js'), R = globalThis.JoiRisposta, C = globalThis.JoiConfronti, Sc = globalThis.JoiScelta;
(async () => {
  const [, , fb, fl, conf, out, ff] = process.argv, FA = ff ? JSON.parse(fs.readFileSync(ff)) : {}, CF = JSON.parse(conf || '[{"schede":6,"totale":16}]'), leggiF = f => new Map(fs.readFileSync(f, 'utf8').trim().split('\n').map(l => { const x = JSON.parse(l); return [x.id + x.L, x.c]; })), [c, c2] = fl.split('+').map(leggiF); carica(['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'], out ? {} : { solo: 'grafo' });
  const coda = [], S = CF.map(() => ({})), o = out ? fs.createWriteStream(out) : null, piu = (s, k, g) => { const y = s[k] = s[k] || [0, 0, 0]; y[0]++; y[1] += g[0]; y[2] += g[1]; };
  for (const f of fb.split(',')) for await (const l of rl.createInterface({ input: fs.createReadStream(f) })) {
    const x = JSON.parse(l), d = x.d, cc = c.get(d.id + d.L), cg = c2 && c2.get(d.id + d.L); if (!cc || c2 && !cg) continue; const ns = x.pp.filter(p => p.k).length;
    CF.forEach((cf, z) => {
      const dentro = new Map(); let n = 0; x.pp.forEach((p, i) => { if (p.k ? i < cf.schede : n < cf.totale - Math.min(ns, cf.schede) && ++n) dentro.set(i, dentro.size); }); const pp = [...dentro.keys()].map(i => ({ ...x.pp[i], tipo: x.pp[i].k ? 'scheda' : 'brano' })); Object.assign(R.U || {}, cf.U || {});
      const dà = v => v.filter(y => dentro.has(y[2])).map(([s, h, i, a, b]) => ({ s, h, p: dentro.get(i), a, z: b, x: x.pp[i].b.slice(a, b) })), k = dà(cc), g1 = R.unisci(k, pp, d.L); let g = g1.slice(0, 10).map(y => ({ ...y, prob1: y.prob, m1: y.m, pp1: y.pp, sg: 1 })); if (cg) { const m = new Set(R.migliori(k, cf.rilegge || R.RILEGGE)); g = R.insieme(R.unisci(dà(cg).filter(y => m.has(y.p)), pp, d.L), g1); } const ok = g.map(y => giusta(y.t, d)), r = [+!!ok[0], +ok.slice(0, 5).some(Boolean)];
      piu(S[z], d.f, r); piu(S[z], d.f + ' ' + d.L, r); piu(S[z], 'tutte', r);
      if (o && z === 0) coda.push([d, x, pp, g, ok]);
    });
    for (const [d, x, pp, g, ok] of coda.splice(0)) { const w = C && C.confronta(x.q, d.L), y = { Q: await J.capisci(x.q), E: x.E.map(([e, s]) => ({ e, s })), pp }, fa = FA[d.id + d.L], V = Sc.indizi(g, y, x.q, d.L, w, fa ? { testo: fa.t, s: fa.f } : null); o.write(JSON.stringify({ id: d.id, L: d.L, f: d.f, m: d.m, q: d.q, g: g.map((y, i) => ({ t: y.t, w: +y.prob.toFixed(4), w1: +y.prob1.toFixed(4), ok: +!!ok[i], e: y.e, v: V[i].map(z => +z.toFixed(4)) })), c: w && { t: J.nome(w.v, d.L), ok: +giusta(J.nome(w.v, d.L), d), s: +w.s.toFixed(3), c: w.c, dentro: g.findIndex(y => y.e === w.v) }, sa: d.testi.slice(0, 3), n: d.numeri }) + '\n'); }
  }
  CF.forEach((cf, z) => { const p = k => S[z][k] ? `${(S[z][k][1] / S[z][k][0]).toFixed(3)}/${(S[z][k][2] / S[z][k][0]).toFixed(3)}` : '-'; console.log(JSON.stringify(cf), 'n', S[z].tutte[0], 'tutte', p('tutte'), 'mkqa', p('mkqa'), 'mintaka', p('mintaka'), '|', ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'].map(l => l + ' ' + p('mkqa ' + l) + ' ' + p('mintaka ' + l)).join('  ')); });
})();
