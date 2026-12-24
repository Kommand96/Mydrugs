/* Joi 6.5.9 — cerca659.js: carica i dati della lettura dalla pagina e risponde alle domande sui fatti, dicendo quando non è sicura. GPL-3.0. */
(function (root) {
  'use strict';
  const J = root.JoiLettura, R = root.JoiRisposta, LINGUE = J.LINGUE, stato = { usi: 0, sicure: 0, incerte: 0, taciute: 0, chiacchiere: 0, voci: 0, ms: 0, ultimo: null, fili: 0 };
  const INCERTA = { it: x => `Non ne sono sicura, ma credo: ${x}.`, en: x => `I'm not sure, but I think: ${x}.`, es: x => `No estoy segura, pero creo que: ${x}.`, fr: x => `Je n’en suis pas sûre, mais je crois : ${x}.`, de: x => `Ich bin mir nicht sicher, aber ich glaube: ${x}.`, nl: x => `Ik weet het niet zeker, maar ik denk: ${x}.`, pt: x => `Não tenho certeza, mas acho que: ${x}.` };
  // il fatto in sé è quasi sempre vero: l'incertezza è se risponde alla domanda
  const CAPITO = { it: x => `Se ho capito bene la domanda: ${x}.`, en: x => `If I understood the question correctly: ${x}.`, es: x => `Si he entendido bien la pregunta: ${x}.`, fr: x => `Si j’ai bien compris la question : ${x}.`, de: x => `Wenn ich die Frage richtig verstehe: ${x}.`, nl: x => `Als ik de vraag goed begrijp: ${x}.`, pt: x => `Se entendi bem a pergunta: ${x}.` };
  const blocco = id => root.JoiSFT.blocco(id);
  /** i testi restano nella pagina in base64: si decodifica solo il pezzo che serve, senza copiarli tutti in memoria */
  function testiDi(nodo) { return { leggi: async (a, b) => { const i = Math.floor(a / 3), j = Math.ceil(b / 3), s = atob(nodo.substringData(i * 4, (j - i) * 4)), o = new Uint8Array(b - a), d = a - i * 3; for (let k = 0; k < o.length; k++) o[k] = s.charCodeAt(k + d); return o; } }; }
  let base = null, motore = null; const lingue = {}, letti = new Set(); let K = { sicura: .9, tace: .2 };
  const testo8 = u => JSON.parse(new TextDecoder().decode(u)), passo = async (id, usa) => { if (letti.has(id)) return; await usa(await blocco('j659_' + id)); letti.add(id); };   // se un passo non riesce, alla domanda dopo si riprende da lì
  async function caricaBase() {
    await passo('gettoni', u => { const g = testo8(u); root.JoiGettoni.usa(g.voci, Float32Array.from(g.punti)); }); await passo('grafo', J.usa.grafo); await passo('nomi_en', u => J.usa.nomi('en', u)); await passo('vettori', J.usa.vettori); await passo('teste', J.usa.teste); await passo('confronti', root.JoiConfronti.usa);
    const t = document.getElementById('j659_testi'); if (!t || t.childNodes.length !== 1) throw new Error('testi assenti o divisi'); J.usa.testi(testiDi(t.firstChild));
    await passo('tipi', root.JoiScelta.usaTipi); await passo('scelta', u => { K = testo8(u); root.JoiScelta.usaPesi(K); J.usa.cancello(K.cancello); });
    if (!motore) { const f = stato.fili = Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 2) - 1)), m = new root.JoiMotore.Motore(f); await m.avvia(root.JoiMotore.scegli(await blocco('j659_motore_r'), await blocco('j659_motore_s'))); motore = m; }
    await passo('trovatore', u => motore.modello('trovatore', u, 64, 1)); await passo('lettore', u => motore.modello('lettore', u, 256)); if (document.getElementById('j659_lettoreg')) await passo('lettoreg', u => motore.modello('lettoreg', u, 256)); J.usa.motore(motore);
  }
  async function prepara(l) {   // un errore non resta in memoria: alla domanda dopo si riprova
    if (!base) base = caricaBase().catch(e => { base = null; throw e; }); await base; if (l !== 'en' && !lingue[l]) lingue[l] = blocco('j659_nomi_' + l).then(u => J.usa.nomi(l, u)).catch(e => { delete lingue[l]; throw e; }); await lingue[l];
  }
  const voci = {}; async function preparaVoci(l) {   // indice per parole e testi delle voci comuni, solo della lingua che serve
    await prepara(l); if (!voci[l]) voci[l] = blocco('j659_voci_' + l).then(u => { const t = document.getElementById('j659_vocit_' + l); if (!t || t.childNodes.length !== 1) throw new Error('voci assenti o divise'); root.JoiVoci.usa(l, u, testiDi(t.firstChild)); }).catch(e => { delete voci[l]; throw e; }); await voci[l];
  }
  const maiuscola = s => s.replace(/^\p{Ll}/u, c => c.toUpperCase());
  const CHIACCHIERA = .3;   // sotto questa probabilità non è una domanda di conoscenza (validazione: passa il 99,7% delle domande vere, si ferma il 90% delle chiacchiere)
  let ultima = null; /** fatti: risposta del modulo dei fatti della 6.5.8 o null; se concorda con la lettura la fiducia sale. La chat può chiederlo due volte per la stessa domanda: si legge una volta sola */
  function rispondi(testo, l, fatti = null) { const k = l + '|' + testo; if (!ultima || ultima.k !== k) { const p = leggiTutto(testo, l, fatti); ultima = { k, p }; p.catch(() => { ultima = null; }); } return ultima.p; }
  async function leggiTutto(testo, l, fatti) {
    if (!LINGUE.includes(l) || !testo || testo.length > 220) return null; const t0 = performance.now(), Sc = root.JoiScelta, fine = (t, f, livello) => { stato.ms = performance.now() - t0; stato.ultimo = { t, f, livello }; if (livello === 'tace') stato.taciute++; else { stato.usi++; stato[livello === 'sicura' ? 'sicure' : 'incerte']++; } };
    await prepara(l); if (!fatti && (await J.capisci(testo)).sa < CHIACCHIERA) { stato.chiacchiere++; return null; }
    const r = await R.rispondi(testo, l, fatti), a = r && r.g[0];
    if (fatti) {   // fatti e lettura: parla chi ha più probabilità di aver ragione; se concordano si dà la frase intera del fatto
      const f = Sc.fiduciaFatto(fatti, a && a.t, a ? a.f : 0, r ? r.g.slice(0, 3).map(x => x.t) : []);
      if (!a || f >= a.f || Sc.accordo(fatti, a.t) === 1) { const livello = f >= K.sicura ? 'sicura' : 'incerta', frase = livello === 'sicura' ? fatti.testo : CAPITO[l](fatti.testo.replace(/\.$/, '')); fine(fatti.testo, f, livello); return { ...fatti, testo: frase, sentences: [frase], fiducia: f, s: f, livello, risposta: fatti.testo }; }
    }
    if (!a) return null; const p = r.pp[a.m.p], livello = a.f >= K.sicura ? 'sicura' : a.f >= K.tace ? 'incerta' : 'tace'; fine(a.t, a.f, livello); if (livello === 'tace') return null;
    const scheda = p.tipo === 'scheda', titolo = scheda ? J.nome(p.e, l) : p.t, frase = livello === 'sicura' ? maiuscola(a.t) + '.' : INCERTA[l](a.t);
    return { testo: frase, sentences: [frase], titolo, url: scheda ? 'https://www.wikidata.org/wiki/Q' + J.G.qid[p.e] : 'https://en.wikipedia.org/wiki/' + encodeURIComponent(p.t.replace(/ /g, '_')), tipo: scheda ? 'fatto' : 'brano', fiducia: a.f, s: a.f, livello, lingua: l, risposta: a.t, altre: r.g.slice(1, 4).map(x => x.t) };
  }
  /** «perché…?», «come funziona…?»: il passo che spiega, dalla voce nella lingua di chi chiede; null se non si chiede una spiegazione o se il passo è lontano */
  async function spiega(testo, l) {
    if (!LINGUE.includes(l) || !testo || testo.length > 220 || !root.JoiVoci.chiede(testo, l)) return null; await preparaVoci(l); const r = await root.JoiVoci.spiega(testo, l); if (!r || r.s < root.JoiVoci.P.soglia) return null; stato.voci++;
    return { testo: r.testo, sentences: [r.testo], titolo: r.titolo, url: r.url, tipo: 'voce', fiducia: r.s, s: r.s, lingua: l };
  }
  const n = x => x.toLocaleString('it-IT'), linea = () => (J.G && J.V ? `${n(J.G.F)} fatti, ${n(J.V.n)} brani di ${n(J.V.A)} voci · ${stato.fili} fili` : 'non ancora letti') + ` · sicure ${stato.sicure}, incerte ${stato.incerte}, taciute ${stato.taciute}, chiacchiere ${stato.chiacchiere}, spiegazioni ${stato.voci}` + (stato.ultimo ? ` · ultima: «${stato.ultimo.t}» (${stato.ultimo.f.toFixed(2)}, ${Math.round(stato.ms)} ms)` : '');
  root.JoiCerca = { prepara, rispondi, spiega, linea, stato, testiDi };
})(typeof window !== 'undefined' ? window : globalThis);
