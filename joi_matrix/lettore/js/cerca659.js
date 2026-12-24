/* Joi 6.5.9 — cerca659.js: carica i dati della lettura dalla pagina e risponde alle domande sui fatti, dicendo quando non è sicura. GPL-3.0. */
(function (root) {
  'use strict';
  const J = root.JoiLettura, R = root.JoiRisposta, LINGUE = J.LINGUE, stato = { usi: 0, sicure: 0, incerte: 0, taciute: 0, chiacchiere: 0, voci: 0, ms: 0, ultimo: null, fili: 0 };
  const INCERTA = { it: x => `Non ne sono sicura, ma credo: ${x}.`, en: x => `I'm not sure, but I think: ${x}.`, es: x => `No estoy segura, pero creo que: ${x}.`, fr: x => `Je n’en suis pas sûre, mais je crois : ${x}.`, de: x => `Ich bin mir nicht sicher, aber ich glaube: ${x}.`, nl: x => `Ik weet het niet zeker, maar ik denk: ${x}.`, pt: x => `Não tenho certeza, mas acho que: ${x}.` };
  // il fatto in sé è quasi sempre vero: l'incertezza è se risponde alla domanda
  const CAPITO = { it: x => `Se ho capito bene la domanda: ${x}.`, en: x => `If I understood the question correctly: ${x}.`, es: x => `Si he entendido bien la pregunta: ${x}.`, fr: x => `Si j’ai bien compris la question : ${x}.`, de: x => `Wenn ich die Frage richtig verstehe: ${x}.`, nl: x => `Als ik de vraag goed begrijp: ${x}.`, pt: x => `Se entendi bem a pergunta: ${x}.` };
  // sotto .5 la risposta trovata è giusta circa una volta su quattro: si dice con parole più deboli
  const DEBOLE = { it: x => `Non lo so di preciso. La risposta più probabile che ho trovato: ${x}.`, en: x => `I don't know for certain. The likeliest answer I found: ${x}.`, es: x => `No lo sé con certeza. La respuesta más probable que he encontrado: ${x}.`, fr: x => `Je ne le sais pas précisément. La réponse la plus probable que j’ai trouvée : ${x}.`, de: x => `Genau weiß ich es nicht. Die wahrscheinlichste Antwort, die ich gefunden habe: ${x}.`, nl: x => `Ik weet het niet precies. Het waarschijnlijkste antwoord dat ik vond: ${x}.`, pt: x => `Não sei ao certo. A resposta mais provável que encontrei: ${x}.` };
  const NONSO = { it: 'Non lo so: ho cercato, ma non ho trovato una risposta di cui fidarmi.', en: "I don't know: I searched, but I didn't find an answer I can trust.", es: 'No lo sé: he buscado, pero no he encontrado una respuesta fiable.', fr: 'Je ne sais pas : j’ai cherché, mais je n’ai pas trouvé de réponse fiable.', de: 'Ich weiß es nicht: Ich habe gesucht, aber keine verlässliche Antwort gefunden.', nl: 'Ik weet het niet: ik heb gezocht, maar geen betrouwbaar antwoord gevonden.', pt: 'Não sei: procurei, mas não encontrei uma resposta confiável.' };
  const IN_INGLESE = { it: 'dal testo in inglese', es: 'del texto en inglés', fr: 'du texte anglais', de: 'aus dem englischen Text', nl: 'uit de Engelse tekst', pt: 'do texto em inglês' };
  const blocco = id => root.JoiSFT.blocco(id);
  /** i testi restano nella pagina in base64: si decodifica solo il pezzo che serve, senza copiarli tutti in memoria */
  function testiDi(nodo) { return { leggi: async (a, b) => { const i = Math.floor(a / 3), j = Math.ceil(b / 3), s = atob(nodo.substringData(i * 4, (j - i) * 4)), o = new Uint8Array(b - a), d = a - i * 3; for (let k = 0; k < o.length; k++) o[k] = s.charCodeAt(k + d); return o; } }; }
  let base = null, motore = null; const lingue = {}, letti = new Set(); let K = { sicura: .9, tace: .2 };
  const testo8 = u => JSON.parse(new TextDecoder().decode(u)), passo = async (id, usa) => { if (letti.has(id)) return; await usa(await blocco('j659_' + id)); letti.add(id); };   // se un passo non riesce, alla domanda dopo si riprende da lì
  async function caricaBase() {
    await passo('gettoni', u => { const g = testo8(u); root.JoiGettoni.usa(g.voci, Float32Array.from(g.punti)); }); await passo('grafo', J.usa.grafo); await passo('nomi_en', u => J.usa.nomi('en', u)); await passo('vettori', J.usa.vettori); await passo('teste', J.usa.teste); await passo('confronti', root.JoiConfronti.usa);
    const t = document.getElementById('j659_testi'); if (!t || t.childNodes.length !== 1) throw new Error('testi assenti o divisi'); J.usa.testi(testiDi(t.firstChild));
    await passo('tipi', root.JoiScelta.usaTipi); await passo('scelta', u => { K = testo8(u); root.JoiScelta.usaPesi(K); J.usa.cancello(K.cancello); J.usa.spiegazione(K.spiegazione); });
    if (!motore) { const f = stato.fili = Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 2) - 1)), m = new root.JoiMotore.Motore(f); await m.avvia(root.JoiMotore.scegli(await blocco('j659_motore_r'), await blocco('j659_motore_s'))); motore = m; }
    await passo('trovatore', u => motore.modello('trovatore', u, 64, 1)); await passo('lettore', u => motore.modello('lettore', u, 256)); if (document.getElementById('j659_lettoreg')) await passo('lettoreg', u => motore.modello('lettoreg', u, 256)); J.usa.motore(motore);
  }
  async function prepara(l) {   // un errore non resta in memoria: alla domanda dopo si riprova
    if (!base) base = caricaBase().catch(e => { base = null; throw e; }); await base; if (l !== 'en' && !lingue[l]) lingue[l] = blocco('j659_nomi_' + l).then(u => J.usa.nomi(l, u)).catch(e => { delete lingue[l]; throw e; }); await lingue[l];
  }
  const voci = {}; async function preparaVoci(l) {   // indice per parole e testi delle voci comuni, solo della lingua che serve
    await prepara(l); if (!voci[l]) voci[l] = blocco('j659_voci_' + l).then(u => { const t = document.getElementById('j659_vocit_' + l); if (!t || t.childNodes.length !== 1) throw new Error('voci assenti o divise'); root.JoiVoci.usa(l, u, testiDi(t.firstChild)); }).catch(e => { delete voci[l]; throw e; }); await voci[l];
  }
  const DOMANDA = new Set('chi che cosa cos quale quali what who which whats quien quienes que cual cuales qui quoi quel quelle quels quelles was wer welche welcher welches wat wie welke quem qual quais joi raccontami parlami dimmi spiegami tell explain describe what\'s who\'s cos\'e cos\'era me about e era fu furono erano sono is are was were be es son fue fueron eran est sont etait etaient fut ce c quest ist sind war waren zijn waren sao foi foram eram um uma uno una un il lo la i gli le the a an el los las les l der die das ein eine einen de het een os as o'.split(' '));
  const maiuscola = s => s.replace(/^\p{Ll}/u, c => c.toUpperCase());
  const CHIACCHIERA = .3;   // sotto questa probabilità non è una domanda di conoscenza (validazione: passa il 99,8% delle domande vere, si ferma il 91% delle chiacchiere)
  const SICURO_SAPERE = .7;   // sopra questa probabilità di essere una domanda di conoscenza, se non si trova nulla si dice «non lo so»
  let ultima = null; /** fatti: risposta del modulo dei fatti della 6.5.8 o null; se concorda con la lettura la fiducia sale. La chat può chiederlo due volte per la stessa domanda: si legge una volta sola */
  function rispondi(testo, l, fatti = null, certa = false) { const k = l + '|' + testo + (certa ? '|1' : ''); if (!ultima || ultima.k !== k) { const p = leggiTutto(testo, l, fatti, certa); ultima = { k, p }; p.catch(() => { ultima = null; }); } return ultima.p; }
  // «chi ha dipinto la Gioconda?» → «La Gioconda»: una risposta fatta solo di parole della domanda si scarta, se la domanda non propone una scelta («A o B?», «fra A e B»)
  const SCELTA = /\b(?:o|od|or|ou|oder|of|u|tra|fra|between|entre|zwischen|tussen)\b/i, pulite = t => root.JoiSFT.gettoni(t).map(w => w.replace(/^.{1,5}'(?=..)/, '')).filter(w => !/^(?:the|an?|of|il|la|le|el|los|las|les|der|die|das|den|het|de|di|du|del|della|o|os|as|lo|l|i|gli)$/.test(w));
  function ripete(domanda, t) { if (SCELTA.test(domanda)) return false; const d = new Set(pulite(domanda)), w = pulite(t); return w.length > 0 && w.every(x => d.has(x)); }
  // «chi interpreta il padre in Malcolm?»: il fatto è tutto il cast. Se la lettura indica uno solo di quei nomi lo si dice per primo, poi l'elenco; non quando si chiede proprio l'elenco
  const PIU = /\b(?:quali|chi sono|elenco|lista|attori|interpreti|which (?:are|were|\w+ (?:are|were))|who (?:are|were|starred|all)|what are|actors|cast|list|cu[aá]les|qui[eé]nes|actores|reparto|quels|quelles|qui sont|acteurs|liste|distribution|was sind|wer sind|wer waren|welche \w+ sind|besetzung|wat zijn|wie zijn|welke \w+ zijn|lijst|quais|quem são|atores)\b/iu;
  async function leggiTutto(testo, l, fatti, certa) {   // certa: si sa già che è una domanda di conoscenza
    if (!LINGUE.includes(l) || !testo || testo.length > 220) return null; const t0 = performance.now(), Sc = root.JoiScelta, fine = (t, f, livello) => { stato.ms = performance.now() - t0; stato.ultimo = { t, f, livello }; if (livello === 'tace') stato.taciute++; else { stato.usi++; stato[livello === 'sicura' ? 'sicure' : 'incerte']++; } };
    await prepara(l); const sa = (await J.capisci(testo)).sa, ignota = () => { fine('—', 0, 'tace'); return certa || sa >= SICURO_SAPERE ? { testo: NONSO[l], sentences: [NONSO[l]], titolo: '', tipo: 'ignota', livello: 'ignota', fiducia: 0, s: 0, lingua: l } : null; }; if (!fatti && !certa && sa < CHIACCHIERA) { stato.chiacchiere++; return null; }
    const r = await R.rispondi(testo, l, fatti); let a = r && r.g[0];
    if (fatti) {   // fatti e lettura: parla chi ha più probabilità di aver ragione; se concordano si dà la frase intera del fatto
      const f = Sc.fiduciaFatto(fatti, a && a.t, a ? a.f : 0, r ? r.g.slice(0, 3).map(x => x.t) : []);
      if (!a || f >= a.f || Sc.accordo(fatti, a.t) === 1) { const livello = Sc.sicura(f, K.sicura, fatti.testo, 'fatto') ? 'sicura' : 'incerta', uno = livello !== 'sicura' && a && Sc.quante(fatti.testo) >= Sc.ELENCO && Sc.quante(a.t) === 1 && Sc.accordo(fatti, a.t) === 1 && !PIU.test(testo) && !ripete(testo, a.t), frase = livello === 'sicura' ? fatti.testo : uno ? INCERTA[l](a.t) + ' ' + fatti.testo : CAPITO[l](fatti.testo.replace(/\.$/, '')); fine(fatti.testo, f, livello); return { ...fatti, testo: frase, sentences: [frase], fiducia: f, s: f, livello, risposta: uno ? a.t : fatti.testo }; }
    }
    if (a && ripete(testo, a.t)) a = r.g.find(x => !ripete(testo, x.t));
    if (!a || a.f < K.tace) return ignota(); const p = r.pp[a.m.p], livello = Sc.sicura(a.f, K.sicura, a.t, p.tipo === 'scheda' ? 'fatto' : 'brano') ? 'sicura' : a.f >= .5 ? 'incerta' : 'debole', frammento = l !== 'en' && a.e === undefined && p.tipo !== 'scheda' && /^[a-z' ,-]+$/.test(a.t);
    if (livello === 'debole' && (certa || frammento)) return ignota(); fine(a.t, a.f, livello);      // tre parole poco sicure non sono una spiegazione, e un pezzo di frase inglese poco sicuro non è una risposta
    if (frammento) a.t = `«${a.t}» (${IN_INGLESE[l]})`;
    const scheda = p.tipo === 'scheda', titolo = scheda ? J.nome(p.e, l) : p.t, frase = livello === 'sicura' ? maiuscola(a.t) + '.' : (livello === 'incerta' ? INCERTA : DEBOLE)[l](a.t);
    return { testo: frase, sentences: [frase], titolo, url: scheda ? 'https://www.wikidata.org/wiki/Q' + J.G.qid[p.e] : 'https://en.wikipedia.org/wiki/' + encodeURIComponent(p.t.replace(/ /g, '_')), tipo: scheda ? 'fatto' : 'brano', fiducia: a.f, s: a.f, livello, lingua: l, risposta: a.t, altre: r.g.slice(1, 4).map(x => x.t) };
  }
  /** si chiede proprio dell'argomento di quell'articolo («che cos'è la fotosintesi?»), o qualcosa di più preciso («chi ha scoperto la fotosintesi?»)? */
  function argomento(testo, l, titolo) {
    const T = root.JoiSapere && root.JoiSapere._tavole[l]; if (!T || !titolo) return false; const g = t => root.JoiSFT.gettoni(t).map(w => w.replace(/^.{1,5}'(?=..)/, '')), c = w => w.length > 5 ? w.slice(0, 5) : w, h = new Set(g(titolo).map(c)), w = g(testo).filter(x => !T.vuote.has(x) && !DOMANDA.has(x)); return w.length > 0 && w.every(x => h.has(c(x)));
  }
  /** «chi era Mozart?», «che cos'è una cometa?»: l'inizio della voce di quella cosa, nella lingua di chi chiede; null se si chiede altro o se la voce non c'è */
  const CHI = /^(?:joi )?(?:chi|che cos|che cosa|cosa|cos|who|whats|what|quien|quienes|que|qui|qu|quem|o que|wer|was|wie (?:is|zijn|was|waren) |wat|c est quoi)\b/;
  async function definisci(testo, l) {
    if (!LINGUE.includes(l) || !testo || testo.length > 120 || !CHI.test(root.JoiSFT.gettoni(testo).join(' ').replace(/'/g, ' '))) return null; await prepara(l); const x = J.collega(testo, l).E[0]; if (!x || !argomento(testo, l, J.nome(x.e, l))) return null;
    await preparaVoci(l); const a = root.JoiVoci.I[l].E.indexOf(x.e); if (a < 0) return cartella(x.e, l); const v = await root.JoiVoci.voce(a, l), f = root.JoiVoci.finestre(v)[0]; if (!f) return null; stato.voci++;
    return { testo: f.b, sentences: [f.b], titolo: v.t, url: 'https://' + l + '.wikipedia.org/wiki/' + encodeURIComponent(v.t.replace(/ /g, '_')), tipo: 'voce', fiducia: 1, s: 1, lingua: l };
  }
  /** persone e luoghi noti non hanno una voce nella pagina: i fatti principali, come una scheda */
  async function cartella(e, l) {
    const F = root.JoiFatti; if (!F) return null; await F.prepara(l); const q = J.G.qid[e], k = F._F().qid.indexOf(q); if (k < 0) return null; const pp = F.valori(k, 'P106').length ? ['P106', 'P569', 'P570', 'P800'] : ['P31', 'P17', 'P571'], o = [], nome = F._nomi[l].lab[k];
    for (const p of pp) { if (!F._nomi[l].prop[p] || !F.valori(k, p).length) continue; const r = F.rende({ e: k, p, it: '' }, l); if (r) o.push(r.testo.replace(/\.$/, '').slice(nome.length + 2)); } if (!o.length) return null;
    const t = nome + ' – ' + o.join('; ') + '.'; return { testo: t, sentences: [t], titolo: nome, url: 'https://www.wikidata.org/wiki/Q' + q, tipo: 'fatto', fiducia: 1, s: 1, livello: 'sicura', lingua: l };
  }
  // chi, quando, dove, quanto: si vuole un fatto, qualunque cosa dica la regola addestrata
  const FATTO = { it: /^(?:\S+ )?(?:chi|quando|dov|quant)/, en: /^(?:\S+ )?(?:who|whose|when|where|how (?:many|much|old|long|far|tall|big|high|fast))\b/, es: /^(?:\S+ )?(?:quien|cuand|donde|cuant)/, fr: /^(?:\S+ )?(?:qui |quand|ou |combien)/, de: /^(?:\S+ )?(?:wer|wen|wem|wann|wo|wieviel\w*|wie (?:viel\w*|alt|lang|hoch|gross|schnell))\b/, nl: /^(?!.* (?:uit|voor)$)(?:\S+ )?(?:wie|wanneer|waar|hoeveel|hoe (?:oud|lang|hoog|groot|snel))\b/, pt: /^(?:\S+ )?(?:quem|quando|onde|quant)/ };
  const chiedeFatto = (testo, l) => FATTO[l].test(testo.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().replace(/ß/g, 'ss').replace(/[^\p{L}\p{N}]+/gu, ' ').trim());
  /** «cosa mangiano le mucche?» è senso comune: lo sa il modulo del mondo della 6.4. «Dov'è la Torre Eiffel?» no: nomina una cosa propria. Vero se è una domanda di conoscenza che nomina una cosa propria o è lunga, ed è aperta o a scelta */
  const INTERR = new Set('chi che cosa cos quale quali qual quanto quanta quanti quante dove dov quando cui come what whats which who whom whose where wheres when how que quien quienes cual cuales cuanto cuanta cuantos cuantas donde cuando como quel quelle quels quelles lequel laquelle lesquels qui quoi combien quand ou was wer wem wen welcher welche welches welchem welchen wann wo wie wieviel wat welk welke waar wanneer hoeveel hoe wie qual quais quem quantos quantas onde quando'.split(' '));
  const semplici = t => root.JoiSFT.gettoni(t).map(w => w.replace(/^.{1,5}'(?=..)/, '').normalize('NFD').replace(/\p{M}/gu, ''));
  function proprio(testo, l, sa) {   // il nome più probabile è un nome proprio, e con le stesse parole non si dice anche una cosa comune («pesci»: il segno zodiacale o gli animali)
    const { E } = J.collega(testo, l), x = E[0]; if (!x || !/^[^\p{Ll}]/u.test(J.nome(x.e, 'en'))) return false; if (E.some(y => y.i === x.i && y.j === x.j && /^\p{Ll}/u.test(J.nome(y.e, 'en')))) return false;
    const w = (testo.replace(/[’‘`´]/g, "'").match(/[\p{L}\p{N}\p{M}]+(?:'[\p{L}\p{N}\p{M}]+)*/gu) || []).slice(x.i, x.j); return x.j - x.i > 1 || x.i > 0 && w.some(y => /^(?:\p{L}{1,5}')?\p{Lu}/u.test(y)) || x.n > 40 && sa >= .8;
  }
  async function primaCercare(testo, l) {
    if (!LINGUE.includes(l) || !testo || testo.length > 220) return false; const w = semplici(testo); if (!w.some(x => INTERR.has(x)) && !SCELTA.test(testo)) return false; await prepara(l); const { sa } = await J.capisci(testo); return sa >= .5 && (w.length > 7 || proprio(testo, l, sa));
  }
  const SPIEGAZIONE = .5;   // validazione: sopra questa soglia il 95% delle domande «perché/come» e il 5% di quelle che vogliono un fatto corto
  /** si vuole una spiegazione («cosa fanno i globuli bianchi?») o un fatto corto («chi ha scoperto i globuli bianchi?»)? Prima le parole, poi la regola addestrata; prova: la chat ha ancora altre risposte possibili, quindi niente chiacchiere */
  async function vuoleSpiegazione(testo, l, prova = false) { if (!LINGUE.includes(l) || !testo || testo.length > 220) return false; const c = root.JoiVoci.chiede(testo, l); if (c && !prova) return true; if (!c && chiedeFatto(testo, l)) return false; await prepara(l); const Q = await J.capisci(testo); return c ? Q.sa >= (root.JoiSFT.rivoltaAJoi(testo, l) ? .05 : .02) : Q.sp >= SPIEGAZIONE && Q.sa >= .2; }
  // «perché piango sempre?»: se l'ascolto non si è aperto non si pesca una frase a caso, si dice che non si sa e si chiede. Frasi scritte a mano
  const NON_INDOVINO = { it: 'Non lo so, e non vorrei tirare a indovinare. Da quanto tempo ti succede?', en: "I don't know, and I'd rather not guess. How long has this been happening to you?", es: 'No lo sé, y prefiero no adivinar. ¿Desde cuándo te pasa?', fr: 'Je ne sais pas, et je préfère ne pas deviner. Depuis quand cela t’arrive-t-il ?', de: 'Ich weiß es nicht und möchte nicht raten. Seit wann geht dir das so?', nl: 'Ik weet het niet en wil liever niet gokken. Hoe lang heb je dit al?', pt: 'Não sei, e prefiro não adivinhar. Há quanto tempo isso te acontece?' };
  async function personale(testo, l) { if (!LINGUE.includes(l)) return null; await prepara(l); if ((await J.capisci(testo)).sa >= CHIACCHIERA) return null; return { testo: NON_INDOVINO[l], sentences: [NON_INDOVINO[l]], titolo: '', tipo: 'ascolto', answered: true, lang: l, subject: '', article: '', title: '' }; }
  /** il passo che spiega, dalla voce nella lingua di chi chiede; null se il passo è lontano dalla domanda */
  async function spiega(testo, l) {
    if (!LINGUE.includes(l) || !testo || testo.length > 220) return null; await preparaVoci(l); const r = await root.JoiVoci.spiega(testo, l); if (!r || r.s < root.JoiVoci.P.soglia) return null; stato.voci++;
    return { testo: r.testo, sentences: [r.testo], titolo: r.titolo, url: r.url, tipo: 'voce', fiducia: r.s, s: r.s, lingua: l };
  }
  const n = x => x.toLocaleString('it-IT'), linea = () => (J.G && J.V ? `${n(J.G.F)} fatti, ${n(J.V.n)} brani di ${n(J.V.A)} voci · ${stato.fili} fili` : 'non ancora letti') + ` · sicure ${stato.sicure}, incerte ${stato.incerte}, taciute ${stato.taciute}, chiacchiere ${stato.chiacchiere}, spiegazioni ${stato.voci}` + (stato.ultimo ? ` · ultima: «${stato.ultimo.t}» (${stato.ultimo.f.toFixed(2)}, ${Math.round(stato.ms)} ms)` : '');
  root.JoiCerca = { primaCercare, chiedeFatto, personale, prepara, rispondi, argomento, definisci, vuoleSpiegazione, spiega, linea, stato, testiDi };
})(typeof window !== 'undefined' ? window : globalThis);
