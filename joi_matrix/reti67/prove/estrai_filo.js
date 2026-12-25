/* Joi 6.7 — domande di seguito: per ogni conversazione di ConvMix i candidati (le cose nominate finora, trovate con il collegatore di Joi) e i loro indizi. GPL-3.0.
 * Uso: node estrai_filo.js convmix.json uscita.jsonl parte parti [lingua]     le risposte di prima sono quelle vere del dataset */
'use strict'; const fs = require('fs'), { J, carica } = require('../../lettore/prove/nodo659.js'), [, , IN, OUT, parte, parti, L = 'en'] = process.argv;
carica([L]); const G = J.G, d = JSON.parse(fs.readFileSync(IN)).filter((_, i) => i % parti === +parte), out = fs.createWriteStream(OUT), qid = x => 'Q' + G.qid[x];
const cerca = t => J.collega(t, L).E.slice(0, 8).map(x => ({ e: x.e, q: qid(x.e), s: +x.s.toFixed(3), i: x.i, j: x.j, r: x.r, n: +x.n.toFixed(2), lab: J.nome(x.e, L), propri: /^[^\p{Ll}]/u.test(J.nome(x.e, 'en')) }));
const props = e => { const o = {}; for (const R of J.righe(e)) o[R.p] = (o[R.p] || 0) + 1; return o; }, tipi = e => J.righe(e).filter(r => r.p === 31 || r.p === 106 || r.p === 21).flatMap(r => r.sp.slice(0, 6).map(([, , f]) => f >= 0 && (G.ko[f] & 3) === 0 ? r.p + ':' + G.qid[G.x[f]] : '')).filter(Boolean);
(async () => { for (const c of d) { const T = []; for (const q of c.questions) {
    const t = q.question, u = await J.capisci(t), A = Array.from(u.A), H = Array.from(u.H), top = (v, k = 12) => v.map((x, i) => [i, x]).sort((a, b) => b[1] - a[1]).slice(0, k).map(([i, x]) => [i, +x.toFixed(3)]);
    T.push({ id: q.question_id, t, compl: q.completed || t, oro: q.entities.map(e => e.id), lab: q.entities.map(e => e.label), ris: q.answers.map(a => a.id), rt: q.answer_text, sa: +u.sa.toFixed(3), v: Array.from(u.v, x => +x.toFixed(4)), A: top(A), H: top(H), dom: cerca(t), rsp: cerca(q.answer_text) }); }
    const E = {}; for (const x of T.flatMap(t => [...t.dom, ...t.rsp])) if (!E[x.e]) E[x.e] = { p: props(x.e), t: tipi(x.e) }; out.write(JSON.stringify({ conv: c.conv_id, dom: c.domain, T, E }) + '\n'); } out.end(); })();
