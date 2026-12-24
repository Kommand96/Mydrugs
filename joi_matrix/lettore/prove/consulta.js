/* Controllo a mano: che cosa dicono Wikidata e Wikipedia (quelle della pagina) su una cosa. GPL-3.0.
 * Uso: node consulta.js "<nome>" "<parole da cercare, espressione regolare>" ["<nome>" "<parole>"]…      JOI_L=it,fr per cercare il nome anche in altre lingue */
const { J, carica } = require('./nodo659.js'); (async () => {
  const L = ['en', ...(process.env.JOI_L || '').split(',').filter(Boolean)]; carica(L, {}); const S = globalThis.JoiSFT, V = J.V, G = J.G, a = process.argv.slice(2);
  for (let i = 0; i < a.length; i += 2) {
    const o = new Map(); for (const l of L) J.trovaNome(S.gettoni(a[i]).join(' '), l, (e, r) => { if (!o.has(e) || r < o.get(e)) o.set(e, r); }); const E = [...o.keys()].sort((x, y) => G.noto[y] - G.noto[x]).slice(0, +(process.env.JOI_N || 2)), re = new RegExp(a[i + 1] || '.', 'i'); console.log(`\n### ${a[i]} — ${E.length ? '' : 'non trovato'}`);
    for (const e of E) {
      console.log(`== ${J.en(e)} (Q${G.qid[e]})`); for (const r of J.righe(e)) if (re.test(r.t)) console.log('   · ' + r.t.slice(0, 420)); const k = V.voce.get(e); if (k === undefined) { console.log('   (nessuna voce)'); continue; }
      let n = 0; for (let j = V.ini[k]; j < V.ini[k + 1] && n < 6; j++) { const t = (await J.testo(j)).b; for (const f of t.split(/(?<=[.!?])\s+/)) if (re.test(f) && n < 6) { n++; console.log('   » ' + f.slice(0, 380)); } }
    }
  }
})();
