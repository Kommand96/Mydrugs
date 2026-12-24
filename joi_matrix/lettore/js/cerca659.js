/* Joi 6.5.9 — cerca659.js: carica i dati della lettura dalla pagina e risponde alle domande sui fatti, dicendo quando non è sicura. GPL-3.0. */
(function (root) {
  'use strict';
  const J = root.JoiLettura, R = root.JoiRisposta, LINGUE = J.LINGUE, stato = { usi: 0, sicure: 0, incerte: 0, taciute: 0, voci: 0, ms: 0, ultimo: null, fili: 0 };
  const INCERTA = { it: x => `Non ne sono sicura, ma credo: ${x}.`, en: x => `I'm not sure, but I think: ${x}.`, es: x => `No estoy segura, pero creo que: ${x}.`, fr: x => `Je n’en suis pas sûre, mais je crois : ${x}.`, de: x => `Ich bin mir nicht sicher, aber ich glaube: ${x}.`, nl: x => `Ik weet het niet zeker, maar ik denk: ${x}.`, pt: x => `Não tenho certeza, mas acho que: ${x}.` };
  const blocco = id => root.JoiSFT.blocco(id);
  /** i testi restano nella pagina in base64: si decodifica solo il pezzo che serve, senza copiarli tutti in memoria */
  function testiDi(nodo) { return { leggi: async (a, b) => { const i = Math.floor(a / 3), j = Math.ceil(b / 3), s = atob(nodo.substringData(i * 4, (j - i) * 4)), o = new Uint8Array(b - a), d = a - i * 3; for (let k = 0; k < o.length; k++) o[k] = s.charCodeAt(k + d); return o; } }; }
  let base = null; const lingue = {}; let K = { sicura: .9, tace: .2 };
  async function caricaBase() {
    const json = async id => JSON.parse(new TextDecoder().decode(await blocco(id))), g = await json('j659_gettoni'); root.JoiGettoni.usa(g.voci, Float32Array.from(g.punti));
    J.usa.grafo(await blocco('j659_grafo')); J.usa.nomi('en', await blocco('j659_nomi_en')); J.usa.vettori(await blocco('j659_vettori')); J.usa.teste(await blocco('j659_teste')); const t = document.getElementById('j659_testi'); if (!t || t.childNodes.length !== 1) throw new Error('testi assenti o divisi'); J.usa.testi(testiDi(t.firstChild)); root.JoiConfronti.usa(await blocco('j659_confronti'));
    root.JoiScelta.usaTipi(await blocco('j659_tipi')); K = await json('j659_scelta'); root.JoiScelta.usaPesi(K); const f = stato.fili = Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 2) - 1)), m = new root.JoiMotore.Motore(f); await m.avvia(root.JoiMotore.scegli(await blocco('j659_motore_r'), await blocco('j659_motore_s'))); await m.modello('trovatore', await blocco('j659_trovatore'), 64, 1); await m.modello('lettore', await blocco('j659_lettore'), 256); if (document.getElementById('j659_lettoreg')) await m.modello('lettoreg', await blocco('j659_lettoreg'), 256); J.usa.motore(m);
  }
  async function prepara(l) {   // un errore non resta in memoria: alla domanda dopo si riprova
    if (!base) base = caricaBase().catch(e => { base = null; throw e; }); await base; if (l !== 'en' && !lingue[l]) lingue[l] = blocco('j659_nomi_' + l).then(u => J.usa.nomi(l, u)).catch(e => { delete lingue[l]; throw e; }); await lingue[l];
  }
  const voci = {}; async function preparaVoci(l) {   // indice per parole e testi delle voci comuni, solo della lingua che serve
    await prepara(l); if (!voci[l]) voci[l] = blocco('j659_voci_' + l).then(u => { const t = document.getElementById('j659_vocit_' + l); if (!t || t.childNodes.length !== 1) throw new Error('voci assenti o divise'); root.JoiVoci.usa(l, u, testiDi(t.firstChild)); }).catch(e => { delete voci[l]; throw e; }); await voci[l];
  }
  const maiuscola = s => s.replace(/^\p{Ll}/u, c => c.toUpperCase());
  const FATTI = .5;   // il modulo dei fatti dice altro: sotto questa fiducia si dà la sua risposta, detta come incerta
  let ultima = null; /** fatti: risposta del modulo dei fatti della 6.5.8 o null; se concorda con la lettura la fiducia sale. La chat può chiederlo due volte per la stessa domanda: si legge una volta sola */
  function rispondi(testo, l, fatti = null) { const k = l + '|' + testo; if (!ultima || ultima.k !== k) { const p = leggiTutto(testo, l, fatti); ultima = { k, p }; p.catch(() => { ultima = null; }); } return ultima.p; }
  async function leggiTutto(testo, l, fatti) {
    if (!LINGUE.includes(l) || !testo || testo.length > 220) return null; const t0 = performance.now(); await prepara(l); const r = await R.rispondi(testo, l, fatti);
    if (fatti && (!r || r.g[0].f < FATTI && root.JoiScelta.accordo(fatti, r.g[0].t) < 1)) { stato.usi++; stato.incerte++; stato.ms = performance.now() - t0; stato.ultimo = { t: fatti.testo, f: r ? r.g[0].f : 0, livello: 'fatti' }; const frase = INCERTA[l](fatti.testo.replace(/\.$/, '')); return { ...fatti, testo: frase, sentences: [frase], livello: 'incerta' }; }
    if (!r) return null; const a = r.g[0], p = r.pp[a.m.p], livello = a.f >= K.sicura ? 'sicura' : a.f >= K.tace ? 'incerta' : 'tace'; stato.ms = performance.now() - t0; stato.ultimo = { t: a.t, f: a.f, livello }; if (livello === 'tace') { stato.taciute++; return null; } stato.usi++; stato[livello === 'sicura' ? 'sicure' : 'incerte']++;
    const scheda = p.tipo === 'scheda', titolo = scheda ? J.nome(p.e, l) : p.t, frase = livello === 'sicura' ? maiuscola(a.t) + '.' : INCERTA[l](a.t);
    return { testo: frase, sentences: [frase], titolo, url: scheda ? 'https://www.wikidata.org/wiki/Q' + J.G.qid[p.e] : 'https://en.wikipedia.org/wiki/' + encodeURIComponent(p.t.replace(/ /g, '_')), tipo: scheda ? 'fatto' : 'brano', fiducia: a.f, livello, lingua: l, risposta: a.t, altre: r.g.slice(1, 4).map(x => x.t) };
  }
  /** «perché…?», «come funziona…?»: il passo che spiega, dalla voce nella lingua di chi chiede; null se non si chiede una spiegazione o se il passo è lontano */
  async function spiega(testo, l) {
    if (!LINGUE.includes(l) || !testo || testo.length > 220 || !root.JoiVoci.chiede(testo, l)) return null; await preparaVoci(l); const r = await root.JoiVoci.spiega(testo, l); if (!r || r.s < root.JoiVoci.P.soglia) return null; stato.voci++;
    return { testo: r.testo, sentences: [r.testo], titolo: r.titolo, url: r.url, tipo: 'voce', fiducia: r.s, lingua: l };
  }
  const n = x => x.toLocaleString('it-IT'), linea = () => (J.G && J.V ? `${n(J.G.F)} fatti, ${n(J.V.n)} brani di ${n(J.V.A)} voci · ${stato.fili} fili` : 'non ancora letti') + ` · sicure ${stato.sicure}, incerte ${stato.incerte}, taciute ${stato.taciute}, spiegazioni ${stato.voci}` + (stato.ultimo ? ` · ultima: «${stato.ultimo.t}» (${stato.ultimo.f.toFixed(2)}, ${Math.round(stato.ms)} ms)` : '');
  root.JoiCerca = { prepara, rispondi, spiega, linea, stato, testiDi };
})(typeof window !== 'undefined' ? window : globalThis);
