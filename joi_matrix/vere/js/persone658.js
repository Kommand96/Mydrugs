/* Joi 6.5.8 — persone658.js: domande a cui ha già risposto una persona, in sette lingue. GPL-3.0.
 * Domande e risposte: Aya Dataset (Cohere For AI, Apache 2.0) e OpenAssistant OASST2 (Apache 2.0), scelte e abbreviate, mai riscritte; quelle inglesi tradotte in locale con OPUS-MT (CC BY 4.0).
 * Risponde solo se la domanda è quasi la stessa: vicinanza dei vettori (codificatore di JoiSapere) e parole in comune pesate per rarità. */
(function (root) {
  'use strict';
  const S = () => root.JoiSFT, J = () => root.JoiSapere, LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt'], td = new TextDecoder(), banche = {}, inCorso = {}, stato = { usi: 0, ultimo: null, usato: null };
  let SO = { alta: .8, bassa: .7 };
  const radice = w => { const i = w.indexOf("'"); if (i > 0 && i < 6 && i < w.length - 2) w = w.slice(i + 1); return w.length > 6 ? w.slice(0, 6) : w; };
  function bancaDa(l, j, V) {
    const vu = J()._tavole[l].vuoteC, df = new Map(), G = j.a.map(x => { const g = new Set(S().gettoni(x[0]).map(radice)); for (const w of g) df.set(w, (df.get(w) || 0) + 1); return g; }), N = G.length, idf = w => Math.log(1 + N / (df.get(w) || .5)) * (vu.has(w) ? .15 : 1), P = G.map(g => { let s = 0; for (const w of g) s += idf(w); return s; }); if (j.soglie) SO = j.soglie; return (banche[l] = { A: j.a, V, G, P, idf, N });
  }
  function banca(l) {
    if (banche[l]) return Promise.resolve(banche[l]);
    if (!inCorso[l]) inCorso[l] = (async () => { await J().banca(l); const u = await S().blocco('j658_persone_' + l), n = new DataView(u.buffer, u.byteOffset, 4).getUint32(0, true); return bancaDa(l, JSON.parse(td.decode(u.subarray(4, 4 + n))), new Int8Array(u.buffer, u.byteOffset + 4 + n, u.byteLength - 4 - n)); })().finally(() => { delete inCorso[l]; }); return inCorso[l];
  }
  function cerca(testo, l) {
    const B = banche[l], q = J().vettDomanda(testo, J().concetti(testo, l)), k = q.length, g = new Set(S().gettoni(testo).slice(0, 40).map(radice)); let pq = 0, best = null; for (const w of g) pq += B.idf(w);
    for (let i = 0, o = 0; i < B.N; i++, o += k) { let c = 0; for (let t = 0; t < k; t++) c += q[t] * B.V[o + t]; c /= 127; if (c < .45) continue; let z = 0; for (const w of g) if (B.G[i].has(w)) z += B.idf(w); const s = .5 * c + .5 * (2 * z / (pq + B.P[i])); if (!best || s > best.s) best = { i, s, c }; }
    return best;
  }
  async function rispondi(testo, l, livello = 'alta') {
    stato.usato = null; if (!LINGUE.includes(l) || !testo || testo.length > 240) return null; await banca(l); const b = cerca(testo, l); if (!b) return null; const [q, r, f] = banche[l].A[b.i]; stato.ultimo = { q, s: b.s }; if (b.s < SO[livello]) return null;
    stato.usi++; return (stato.usato = { testo: r, sentences: [r], titolo: q, fonte: f === 'aya' ? 'Aya' : 'OpenAssistant', tipo: 'persone', s: b.s, lingua: l });
  }
  const linea = () => (Object.keys(banche).map(l => l + ' ' + banche[l].N).join(', ') || 'non ancora lette') + ' · risposte ' + stato.usi + (stato.ultimo ? ` · più vicina: «${stato.ultimo.q}» ${stato.ultimo.s.toFixed(2)} (soglie ${SO.bassa}–${SO.alta})` : '');
  root.JoiPersone = { LINGUE, banca, rispondi, cerca, linea, stato, _bancaDa: bancaDa, _banche: banche };
})(typeof window !== 'undefined' ? window : globalThis);
