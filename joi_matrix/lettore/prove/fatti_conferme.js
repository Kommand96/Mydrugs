/* Il modulo dei fatti legge Wikidata; il lettore legge schede (ancora Wikidata) e brani di Wikipedia. Una conferma vale se viene dai brani. Qui, per ogni domanda a cui il modulo dei fatti risponde, si raccoglie che cosa
 * trova la lettura, con quanti brani e quante schede a sostegno, e i segni della domanda (composta, nome più lungo). GPL-3.0.
 * Uso: node fatti_conferme.js <uscita.jsonl> <parte> <parti> <domande.jsonl>…      riprende da dove era arrivato */
const fs = require('fs'), { J, carica } = require('./nodo659.js'), { J: F } = require('../../vere/prove/nodo.js'), { giusta } = require('./valuta.js'), LL = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'];
(async () => {
  const [, , uscita, parte, parti, ...ff] = process.argv, CO = process.env.JOI_COMPOSTA; for (const l of LL) await F.prepara(l); carica(LL, { lettore: 2 }); if (CO) J.usa.composta(JSON.parse(fs.readFileSync(CO))); const G = J.G, FF = F._F(), qe = new Map(); for (let e = 0; e < G.qid.length; e++) qe.set(G.qid[e], e);
  const X = ff.flatMap(f => fs.readFileSync(f, 'utf8').trim().split('\n').map(x => JSON.parse(x))).filter((_, i) => i % parti === +parte), fatte = new Set(fs.existsSync(uscita) ? fs.readFileSync(uscita, 'utf8').trim().split('\n').filter(Boolean).map(x => { const r = JSON.parse(x); return r.ins + r.id + r.L; }) : []); let n = 0;
  for (const x of X) {
    if (fatte.has(x.ins + x.id + x.L)) continue; const q = /[?？]\s*$/.test(x.q) ? x.q : x.q + '?', u = await F.rispondi(q, x.L); if (!u) continue; const Q = await J.capisci(q), { E } = J.collega(q, x.L), e = qe.get(FF.qid[u.e]), k = E.findIndex(y => y.e === e), z = k >= 0 ? E[k] : null, piu = z ? +E.some(y => y.e !== e && y.i <= z.i && y.j >= z.j && y.j - y.i > z.j - z.i) : 0;
    const r = await globalThis.JoiRisposta.rispondi(q, x.L, u), g = r ? r.g.slice(0, 8).map(y => { let nb = 0, ns = 0; for (const p of y.pp) if (r.pp[p].tipo === 'scheda') ns++; else nb++; return { t: y.t, f: +y.f.toFixed(4), pr: +y.prob.toFixed(4), nb, ns, a: globalThis.JoiScelta.accordo(u, y.t) }; }) : [];
    fs.appendFileSync(uscita, JSON.stringify({ id: x.id, L: x.L, q: x.q, ins: x.ins, ok: x.testi ? +giusta(u.testo, x) : x.fatto === u.testo ? x.ok : null, fatto: u.testo, i: u.intento, u: { prob: u.prob, con: u.con, no: u.no, alias: u.alias, j: u.j, ign: u.ign, omo: +u.omo.toFixed(3) }, co: +Q.co.toFixed(4), sa: +Q.sa.toFixed(3), piu, k, g, testi: x.testi, numeri: x.numeri }) + '\n'); if (++n % 20 === 0) console.log(n, X.length);
  } console.log('fatto', n);
})();
