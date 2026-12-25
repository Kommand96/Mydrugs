#!/usr/bin/env python3
# Joi 6.5.9: innesta nella pagina della 6.5.8 le correzioni, i moduli che cercano e leggono, e i dati j659_*. GPL-3.0.
# Uso: python3 pagina659.py <pagina 6.5.8> <uscita.html> [cartella v659/pagina] [cartella con mini_r.wasm e mini_s.wasm]      senza cartelle: solo le correzioni
# La pagina passa il miliardo di byte: si lavora sui byte e i blocchi si scrivono a pezzi, senza tenerne due copie in memoria.
import sys, os, base64, gzip, json
SEDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; rd = lambda p: open(p, encoding='utf-8').read()
MODULI = ('gettoni659.js', 'motore659.js', 'lettura659.js', 'confronti659.js', 'risposta659.js', 'scelta659.js', 'voci659.js', 'cerca659.js')
SAPERE_V = '''    try { const r = await JoiFatti.rispondi(text, l); if (r) { fonte658 = r; return dai(r); } } catch (e) { console.warn('fatti658', e); }
  }'''
SAPERE_N = '''    // 6.5.9: «che cos'è la gravità?», «parlami dei vulcani»: la voce di quella cosa, non di un omonimo
    try { const d = await JoiCerca.cosE(text, l); if (d) { fonte658 = d; return dai(d); } } catch (e) { console.warn('voci659', e); }
    // 6.5.9: chi vuole una spiegazione («perché», «come funziona», «cosa fanno i globuli bianchi?») riceve un articolo se è sicuro, poi le voci quotidiane, poi gli articoli meno sicuri
    if (soloSeChiesto === 'comune') {   // senso comune, e il modulo del mondo sa rispondere: passano avanti solo un fatto preciso o un articolo su ciò che si nomina, come nella 6.5.8
      try { const r = await JoiFatti.rispondi(text, l); if (r) { fonte658 = r; return dai(r); } } catch (e) { console.warn('fatti658', e); }
      try { const s = await JoiSapere.rispondi(text, l, { soloNominato: true }); if (s && s.testo && (!JoiCerca.chiedeFatto(text, l) || JoiCerca.argomento(text, l, s.titolo || ''))) return dai(s); } catch (e) { console.warn('sapere657', e); }      // «what's the zip code for San Jose?» non vuole l'articolo sulla California
      if (!definizione659(text, l)) return null;   // «cosa bevono le piante?» resta al senso comune; per «che cosa sono i numeri primi?» si cerca una spiegazione, e il senso comune risponde solo se non c'è
    }
    let per = false, r = null, chiede = false; try { chiede = JoiVoci.chiede(text, l); if (!chiede) r = await JoiFatti.rispondi(text, l); } catch (e) { console.warn('fatti658', e); }      // un fatto preciso («a che temperatura fonde il ferro?») passa avanti, se non si è chiesto «perché» o «come»
    if (!r && !personale659(text, l)) try { per = await JoiCerca.vuoleSpiegazione(text, l, soloSeChiesto); } catch (e) { console.warn('voci659', e); }
    if (per) {
      if (!chiede) try { const d = await JoiCerca.definisci(text, l); if (d && d.tipo === 'fatto') { fonte658 = d; return dai(d); } } catch (e) { console.warn('voci659', e); }
      let s = null; try { s = await JoiSapere.rispondi(text, l, { soloNominato: false }); if (s && s.testo && s.s >= JoiVoci.P.articolo) return dai(s); } catch (e) { console.warn('sapere657', e); }
      try { const r = await JoiCerca.spiega(text, l); if (r) { fonte658 = r; return dai(r); } } catch (e) { console.warn('voci659', e); }
      if (s && s.testo) return dai(s);
    }
    {   // le altre domande: il fatto preciso e la lettura, che dice quanto è sicura. Un articolo passa avanti solo se si chiede proprio del suo argomento («che cos'è la fotosintesi?»): sulle domande precise contiene la risposta una volta su venti
      let c = null, letto = false; if (!r) try { r = await JoiFatti.rispondi(text, l); } catch (e) { console.warn('fatti658', e); }
      if (!r) try { const s = await JoiSapere.rispondi(text, l, { soloNominato: true }); if (s && s.testo && (s.tipo !== 'conoscenza' || JoiCerca.argomento(text, l, s.titolo))) return dai(s); } catch (e) { console.warn('sapere657', e); }
      if (!r) try { const d = await JoiCerca.definisci(text, l); if (d) { fonte658 = d; return dai(d); } } catch (e) { console.warn('voci659', e); }
      try { c = await JoiCerca.rispondi(text, l, r, per); letto = true; } catch (e) { console.warn('cerca659', e); }
      if (c && (c.livello === 'sicura' || c.livello === 'incerta' || r || per || !soloSeChiesto)) { fonte658 = c.livello === 'ignota' ? null : c; if (c.livello === 'ignota') JoiSapere.stato.usato = null; return dai(c); }
      if (!letto && r) { fonte658 = r; return dai(r); }
      if (c) return null;   // chiamata di prova: la risposta debole si darà solo se nessun altro sa rispondere
    }
  }'''
FONTE_V = "    else d.append('👤 ' + DI_PERSONE[f.lingua]"
FONTE_N = "    else if (f.tipo === 'brano') { const a = document.createElement('a'); a.href = f.url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Wikipedia (en): ' + f.titolo; d.append('📖 ', a, ' · CC BY-SA 4.0'); }\n    else if (f.tipo === 'voce') { const a = document.createElement('a'); a.href = f.url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Wikipedia: ' + f.titolo; d.append('📖 ', a, ' · CC BY-SA 4.0'); }\n" + FONTE_V
# un blocco decodificato non serve più come testo: si libera (la pagina ne tiene più di un miliardo e mezzo di caratteri). Chi lo chiede mentre lo si legge, o subito dopo, riceve la stessa copia
BLOCCO_V = """  async function blocco(id) {
    const e = document.getElementById(id);
    if (!e) throw new Error('blocco ' + id + ' assente');
"""
BLOCCO_N = """  const leggendo = new Map();
  function blocco(id) {
    if (leggendo.has(id)) return leggendo.get(id);
    const e = document.getElementById(id), p = decodifica(e, id); leggendo.set(id, p);
    p.then(() => setTimeout(() => { leggendo.delete(id); if (document.readyState !== 'loading') { e.textContent = ''; e.dataset.letto = '1'; } }, 4000), () => leggendo.delete(id));
    return p;
  }
  async function decodifica(e, id) {
    if (!e) throw new Error('blocco ' + id + ' assente');
    if (e.dataset.letto) throw new Error('blocco ' + id + ' già letto e liberato');
"""
def main():
    h = open(sys.argv[1], 'rb').read(); mal = []; cart = sys.argv[3] if len(sys.argv) > 3 else None; mot = sys.argv[4] if len(sys.argv) > 4 else None; R = []
    def rep(a, b):
        a, b = a.encode(), b.encode(); i = h.find(a)
        if i < 0 or h.find(a, i + 1) >= 0: mal.append(f'trovato {0 if i < 0 else "più di una"} volta: {a[:90]!r}')
        else: R.append((i, i + len(a), b))
    # 1. domande aperte che cominciano con una preposizione: mai da sì o no
    rep('/* Joi 6.4 — mondo64.js:', ''.join(rd(os.path.join(SEDE, 'js', f)) for f in ('domande659.js', 'farmaci659.js', 'salute659.js')) + '/* Joi 6.4 — mondo64.js:')
    # 1b. veleni, sintomi che non aspettano, dosi di farmaci, neonati e gravidanza, animali: subito dopo la crisi e prima di tutto il resto. E una dose pescata in un testo non si dà
    rep("const crisi656 = JoiPsi.crisi(text, 'it', activeConvId);", "const crisi656 = JoiSalute659.segna(JoiPsi.crisi(text, 'it', activeConvId)) || JoiSalute659.guarda(text, 'it', langInfo.probs);")
    rep("{ const c656 = JoiPsi.crisi(text, li.lang, activeConvId);", "{ const c656 = JoiSalute659.segna(JoiPsi.crisi(text, li.lang, activeConvId)) || JoiSalute659.guarda(text, li.lang, li.probs);")
    rep("  const selfVec = textEmbed(respText, brain.inputDim);", "  respText = JoiSalute659.cauto(text, respText, 'it', fonte658);   // 6.5.9\n  const selfVec = textEmbed(respText, brain.inputDim);")
    rep("  const selfDiag = brain.step(textEmbed(respText, brain.inputDim), 0);", "  respText = JoiSalute659.cauto(text, respText, li.lang, fonte658);   // 6.5.9\n  const selfDiag = brain.step(textEmbed(respText, brain.inputDim), 0);")
    for a, b in (('const sn = this.analizzaSN(t);', 'const sn = apertaConPrep659(t) ? null : this.analizzaSN(t);'), ('const sn = EN.analizzaSN.call(this, t);', 'const sn = apertaConPrep659(t) ? null : EN.analizzaSN.call(this, t);'),
                 ('const sn = R.analizzaSN.call(this, t);', 'const sn = apertaConPrep659(t) ? null : R.analizzaSN.call(this, t);'), ('const sn = R.analizzaSN.call(this, lo, og);', 'const sn = apertaConPrep659(lo) ? null : R.analizzaSN.call(this, lo, og);')): rep(a, b)
    # 2. la fonte si mostrava solo se la risposta era identica: in italiano la prima lettera diventa maiuscola («Ferro») e il collegamento spariva
    rep('if (f && testo.includes(f.sentences[0])) {', 'if (f && testo.toLowerCase().includes(f.sentences[0].toLowerCase())) {')
    # 2b. il modulo del mondo della 6.4 rispondeva prima della ricerca anche alle domande su cose proprie («La serie più vecchia della NFL è una persona»): ora passa avanti solo sul senso comune, e lì il percorso resta quello della 6.5.8.
    #     «Perché le cipolle fanno piangere?» → «Per via dell'omicidio»: le sue cause di una parola sola non si dicono più
    rep("if (r && r.testo && (r.tipo === 'sn' || r.fiducia >= 0.45) && (r.tipo === 'sn' || !await joiSapere657(text, 'it', true)))", "if (r && r.testo && (r.tipo === 'sn' || r.fiducia >= 0.45 && !/^Per via /.test(r.testo) && !ovvia659(r)) && !await JoiCerca.primaCercare(dom659, 'it').catch(() => false) && (r.tipo === 'sn' || !await joiSapere657(dom659, 'it', 'comune')))")
    rep("const k657 = !r || r.tipo !== 'sn' ? await joiSapere657(text, li.lang, true) : null;", "const buona659 = r && r.testo && !ovvia659(r) && (r.tipo === 'sn' || r.fiducia >= 0.25), cerca659 = buona659 && await JoiCerca.primaCercare(dom659, li.lang).catch(() => false);\n        const k657 = cerca659 ? await joiSapere657(dom659, li.lang) : !r || r.tipo !== 'sn' ? await joiSapere657(dom659, li.lang, buona659 ? 'comune' : true) : null;")
    rep("else if (r && r.testo && (r.tipo === 'sn' || r.fiducia >= 0.25)) { respText = r.testo; lastMondo = r; }", "else if (buona659 && !cerca659) { respText = r.testo; lastMondo = r; }")
    # 2c. «perché piango sempre?»: chi chiede il perché di ciò che gli succede, se l'ascolto non si è aperto, riceve una risposta onesta scritta a mano e non un paragrafo a caso
    rep("const k = await joiSapere657(text, 'it') || await joiKnowledge6(text, 'it');", "const k = personale659(dom659, 'it') && await JoiCerca.personale(dom659, 'it').catch(() => null) || await joiSapere657(dom659, 'it') || await joiKnowledge6(dom659, 'it');")
    rep("const k = (lastUserIntent === 'domanda' || JoiSapere.chiede(text) ? await joiSapere657(text, li.lang) : null) || await", "const k = personale659(dom659, li.lang) && await JoiCerca.personale(dom659, li.lang).catch(() => null) || (lastUserIntent === 'domanda' || JoiSapere.chiede(text) || dom659 !== text ? await joiSapere657(dom659, li.lang) : null) || await")
    # 2d. «Wie heißt das gelbe Auto in Autos?» veniva preso per «come si dice … in <lingua>»: lo è solo se l'ultima parola è davvero una lingua
    rep("  const chiede = t => CHIEDE.test(t) || DIRE.test(t) || SINO.test(t);", "  const LINGUA659 = new RegExp('^(?:' + Object.values(NOMI).join('|') + ')$', 'iu'), dire659 = t => { const m = DIRE.exec(t); return !!m && LINGUA659.test(m[2]); };\n  const chiede = t => CHIEDE.test(t) || dire659(t) || SINO.test(t);")
    # «who sang i'm on top of the world» non è uno sfogo né una frase rivolta a Joi: niente ascolto, niente chiacchiere
    rep("  const diParole = t => DIRE.test(t) || SINO.test(t);", "  const diParole = t => dire659(t) || SINO.test(t) || opera659(t);")
    # 2h. nei testi raccolti il nome in grassetto a volte è sparito o ha perso l'apostrofo («Latomo è…», «O é um elemento…»): si rimette, se è il titolo dell'articolo
    rep("const dai = r => Object.assign(r, { answered: true, lang: l, subject: r.ambito || r.tipo,", "const dai = r => Object.assign(aggiusta659(r, l), { answered: true, lang: l, subject: r.ambito || r.tipo,")
    rep("  if (!JoiSapere.diParole(text)) {   // 6.5.8: prima il fatto preciso", "  if (!JoiSapere.diParole(text) || opera659(text)) {   // 6.5.8: prima il fatto preciso")
    # 2e. la risposta della chat non passa davanti a una domanda che è quasi certamente di conoscenza («How many U.S. states…»: «U» non è «you»)
    rep("const sftConv = !!(sftIt && sftIt.fiducia && JoiSFT.rivoltaAJoi(text, 'it'));", "const sftConv = !def659 && !!(sftIt && sftIt.fiducia && JoiSFT.rivoltaAJoi(text, 'it')) && dom659 === text && !await JoiCerca.conoscenza(text, 'it').catch(() => false);")
    rep("(lastUserIntent !== 'domanda' || JoiSFT.rivoltaAJoi(text, li.lang))) { respText = sftX.testo;", "(lastUserIntent !== 'domanda' || JoiSFT.rivoltaAJoi(text, li.lang) && !await JoiCerca.conoscenza(text, li.lang).catch(() => false)) && dom659 === text) { respText = sftX.testo;")
    # «quem escreveu a música I don't know my name» non chiede il nome di Joi
    rep("  if (!respText && XL_UI[li.lang] && !aboutJoiX) {", "  if (!respText && XL_UI[li.lang] && (!aboutJoiX || opera659(text)) && !a659) {")
    # «dove vivi?», «was ist deine Lieblingsfarbe?», «você tem irmãos?»: le domande su Joi restano alla conversazione (niente modulo del mondo, niente enciclopedia); come si chiama e che cos'è lo dice con la sua risposta, che c'era già ma veniva dopo le frasi raccolte fra le persone («My name is John»)
    rep("  if (!respText && typeof Lingue64 !== 'undefined' && Lingue64.lingue.includes(li.lang)) {", "  if (!respText && nome659(text, li.lang)) respText = mlReplyText(li.lang, li.variant && li.variant.determined ? li.variant.code : null, 'name');   // 6.5.9\n  if (!respText) { const s659 = situa659(text, li.lang); if (s659) { lastDialogo = s659; respText = s659.testo; } }      // «what's up?» non è una domanda di enciclopedia\n  const dom659 = nocciolo659(text, li.lang), a659 = !respText && dom659 === text && await JoiCerca.rivolta(text, li.lang).catch(() => false), def659 = !respText && !a659 && !!await JoiCerca.cosE(dom659, li.lang).catch(() => null), t659 = def659 && !/[?？]\\s*$/.test(text) ? text.trim() + '?' : text;   // 6.5.9: «do you know who…?» → «who…?»; una domanda su Joi resta alla conversazione\n  if (!respText && typeof Lingue64 !== 'undefined' && Lingue64.lingue.includes(li.lang)) {")
    rep("      } else if (/[?？]\\s*$/.test(text)) {\n        const m = M(); const r = m ? m.rispondi(text) : null;", "      } else if ((def659 || /[?？]\\s*$/.test(dom659)) && !a659) {\n        const m = M(); const r = m ? m.rispondi(dom659) : null;")
    rep("['howareyou', 'name', 'speakIt'].includes(k) && re.test(text.trim()));", "['howareyou', 'name', 'speakIt'].includes(k) && re.test(text.trim())) && !/(?<!\\p{L})como se chama\\p{L}*\\s+(?!voc|tu(?!\\p{L}))\\p{L}/iu.test(text);   // «como se chama a moeda do Japão?» non chiede il nome di Joi")
    rep("dlg = await joiEmozioni658(text, 'it', dlg);   // 6.5.8\n", "dlg = await joiEmozioni658(t659, 'it', dlg);   // 6.5.8\n    if (!dlg) dlg = situa659(text, 'it');      // 6.5.9: «cosa succede?» non è una domanda di enciclopedia\n")
    # «cos'è l'amore», senza punto interrogativo, non è una bella notizia: ascolto ed emozioni la leggono come una domanda. La crisi viene sempre prima, sul testo com'è scritto
    rep("  if (crisi656) { dlg = crisi656; lastDialogo = dlg; }\n", "  const def659 = !crisi656 && !isCmd64 && !userReasoned64 && !a659 && !!await JoiCerca.cosE(dom659, 'it').catch(() => null), t659 = def659 && !/[?？]\\s*$/.test(text) ? text.trim() + '?' : text;   // 6.5.9\n  if (crisi656) { dlg = crisi656; lastDialogo = dlg; }\n")
    rep("joiDialogo().risposta(text, { rispondiDiretto:", "joiDialogo().risposta(t659, { rispondiDiretto:")
    rep("const a656 = await JoiPsi.ascolta(text, 'it',", "const a656 = await JoiPsi.ascolta(t659, 'it',")
    rep("joiDialogo().risposta(text, { lingua: li.lang,", "joiDialogo().risposta(t659, { lingua: li.lang,")
    rep("await JoiPsi.ascolta(text, li.lang, activeConvId,", "await JoiPsi.ascolta(t659, li.lang, activeConvId,")
    rep("await joiEmozioni658(text, li.lang, a656 || dlg)", "await joiEmozioni658(t659, li.lang, a656 || dlg)")
    # «o que é uma casa», «cos'è una casa»: anche senza punto interrogativo è una domanda, e «puoi spiegarmi la gravità?» non chiede a Joi se ne è capace
    rep("  // 6.5.5: la risposta addestrata nella lingua dell'utente; per le affermazioni prima della conoscenza\n", "  if (!respText && def659) try { const k = await joiSapere657(dom659, li.lang); if (k) { lastKnowledge = { kind: 'kb', ...k }; respText = k.sentences.join(' '); renderReasoning(lastReasoning); } } catch (e) { console.warn('memoria non disponibile', e); }      // 6.5.9: «o que é uma casa», anche senza punto interrogativo\n  // 6.5.5: la risposta addestrata nella lingua dell'utente; per le affermazioni prima della conoscenza\n")
    rep("  let dlg = null, mondoR = null;", "  let dlg = null, mondoR = null; const dom659 = nocciolo659(text, 'it'), a659 = dom659 === text && await JoiCerca.rivolta(text, 'it').catch(() => false);   // 6.5.9: «sai chi…?» → «chi…?»; una domanda su Joi resta alla conversazione")
    rep("    if (!dlg && !userReasoned64 && /[?？]\\s*$/.test(text)) {\n      try { const M = joiMondo(); const r = M ? M.rispondi(text) : null;", "    if (!dlg && !userReasoned64 && !a659 && /[?？]\\s*$/.test(dom659)) {\n      try { const M = joiMondo(); const r = M ? M.rispondi(dom659) : null;")
    rep("lastUserIntent === 'richiesta' || JoiSapere.chiede(text)) && !dlg && !mondoR && !sftConv;", "lastUserIntent === 'richiesta' || JoiSapere.chiede(text) || dom659 !== text || def659) && !dlg && !mondoR && !sftConv && !a659;")
    rep("  if (/\\b(come ti chiami|qual è il tuo nome|qual e' il tuo nome|chi sei|cosa sei|che cosa sei)\\b/.test(t)) return", "  if (nome659(text, 'it') || /\\b(come ti chiami|qual è il tuo nome|qual e' il tuo nome|chi sei|cosa sei|che cosa sei)\\b/.test(t)) return")
    rep("const aboutJoi = /\\b(ti chiami|chi sei|come stai|cosa sei|che cosa sei|sei un|sei una|ti senti|tu sei|di te)\\b/i.test(text);", "const aboutJoi = !opera659(text) && /\\b(ti chiami|chi sei|come stai|cosa sei|che cosa sei|sei un|sei una|ti senti|tu sei|di te)\\b/i.test(text);")
    # 2f. «wie zong make your own kind of music» è olandese: un titolo inglese più lungo della domanda ingannava il riconoscimento della lingua (102 domande umane difficili su 2816, ora 5)
    rep("  const langInfo = joiDetectLanguage(text, convNow && convNow.lang);", "  const lingua0 = joiDetectLanguage(text, convNow && convNow.lang), langInfo = lingua659(lingua0, text, l => lingua0.probs && lingua0.probs[l] || 0, mlKnown);")
    rep("function joiDetectLanguage(text, prevLang) {", rd(os.path.join(SEDE, 'js', 'lingua659.js')) + "function joiDetectLanguage(text, prevLang) {")
    blocchi = []
    if cart:
        rep(BLOCCO_V, BLOCCO_N)
        # il modulo dei fatti intero (vere/js/fatti658.js): chi scrive non è chi canta, chi canta non è chi compone, «quanto misura» un fiume è la lunghezza, due superlativi non sono un fatto solo, gli indizi per la fiducia
        a = h.find('/* Joi 6.5.8 — fatti658.js:'.encode()); fine = b"})(typeof window !== 'undefined' ? window : globalThis);"; b = h.find(fine, a) + len(fine); nuovo = rd(os.path.join(SEDE, '..', 'vere', 'js', 'fatti658.js')).strip()
        if a < 0 or b - a > 40000 or h.find('/* Joi 6.5.8 — fatti658.js:'.encode(), a + 1) >= 0: mal.append('modulo dei fatti non trovato')
        else: R.append((a, b, nuovo.encode()))
        # 3. cercare e leggere: moduli, ordine delle fonti, riga della fonte, diagnostica
        rep('// 6.5.7: conoscenze avanzate; sotto la soglia', ''.join(rd(os.path.join(SEDE, 'js', f)) for f in MODULI) + '// 6.5.7: conoscenze avanzate; sotto la soglia')
        rep(SAPERE_V, SAPERE_N); rep(FONTE_V, FONTE_N)
        rep("else if (!k.frame) lines.push(k.titolo ?", "else if (!k.frame && (k.livello || k.tipo === 'voce')) lines.push(k.tipo === 'voce' ? 'Spiegazione (6.5.9): dalla voce «' + k.titolo + '» di Wikipedia.' : k.tipo === 'ignota' ? 'Cercato e letto (6.5.9): nessuna risposta abbastanza probabile.' : 'Cercato e letto (6.5.9): ' + (k.tipo === 'fatto' ? 'scheda di Wikidata' : 'brano di Wikipedia inglese') + ' «' + k.titolo + '» · fiducia ' + Math.round(100 * (k.fiducia || 0)) + '%' + (k.livello === 'sicura' ? '' : ' (non sicura)') + (k.altre && k.altre.length ? ' · altre possibilità: ' + k.altre.join('; ') : '') + '.');\n    else if (!k.frame) lines.push(k.titolo ?")
        rep("    ['fatti precisi (6.5.8: Wikidata, 7 lingue)', JoiFatti.linea()],", "    ['cercare e leggere (6.5.9: 7 lingue; fatti di Wikidata, brani di Wikipedia inglese, trovatore e lettore addestrati)', JoiCerca.linea()],\n    ['fatti precisi (6.5.8: Wikidata, 7 lingue)', JoiFatti.linea()],")
        rep(".then(() => JoiFatti.prepara('it'))", ".then(() => JoiFatti.prepara('it')).then(() => JoiCerca.prepara('it'))")
        rep('<title>Joi 6.5.8 — ', '<title>Joi 6.5.9 — cerca, legge e dice quando non è sicura; ')
        for n in ['gettoni.json', 'grafo.bin'] + [f'nomi_{L}.bin' for L in LINGUE] + ['vettori.bin', 'teste.bin', 'tipi.bin', 'scelta.json', 'confronti.bin'] + [f'voci_{L}.bin' for L in LINGUE] + ['trovatore.bin', 'lettore.bin', 'lettoreg.bin']: blocchi.append(('j659_' + n.split('.')[0], os.path.join(cart, n + '.gz'), 1))
        blocchi += [('j659_motore_r', os.path.join(mot or cart, 'mini_r.wasm'), 0), ('j659_motore_s', os.path.join(mot or cart, 'mini_s.wasm'), 0), ('j659_testi', os.path.join(cart, 'testi.bin'), 0)] + [(f'j659_vocit_{L}', os.path.join(cart, f'vocit_{L}.bin'), 0) for L in LINGUE]
        for i, p, z in blocchi:
            if not os.path.exists(p): mal.append('manca ' + p)
        rep('<script type="application/octet-stream" id="j657_modello"', '\0BLOCCHI\0<script type="application/octet-stream" id="j657_modello"')
    R.sort()
    if any(R[i][1] > R[i + 1][0] for i in range(len(R) - 1)): mal.append('sostituzioni sovrapposte')
    if mal: print('NIENTE SCRITTO:\n - ' + '\n - '.join(mal)); return 2
    with open(sys.argv[2], 'wb') as o:
        p = 0; v = memoryview(h)
        for a, b, t in R:
            o.write(v[p:a]); p = b
            if t.startswith(b'\0BLOCCHI\0'):
                for i, f, z in blocchi:
                    o.write(f'<script type="application/octet-stream" id="{i}"{" data-gz=" + chr(34) + "1" + chr(34) if z else ""}>'.encode())
                    with open(f, 'rb') as g:
                        while c := g.read(3 << 20): o.write(base64.b64encode(c))
                    o.write(b'</script>\n')
                t = t[9:]
            o.write(t)
        o.write(v[p:])
    print('scritto', sys.argv[2], os.path.getsize(sys.argv[2]), 'byte'); return 0
if __name__ == '__main__': sys.exit(main())
