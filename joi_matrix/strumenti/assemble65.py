# Joi 6.5 = Joi 6.4 + il corpo (MATRIX), in un solo file HTML:
#  - Aspetto: viso, pelle, occhi e capelli in WebGL2 (pagina/aspetto.html, dati di esporta_pagina.py ed esporta_fili.py);
#  - Corpo in movimento: il corpo completo di MuJoCo 3.17 (joi_cmc.mjb, 416 muscoli) mosso dal maestro CMC e dai riflessi
#    spinali in WebAssembly (motore_c/joi_pagina.c + joi_motore.c), in un Web Worker; pelle e capelli deformati sulla GPU;
#  - Biologia: dal genotipo ai pigmenti e al colore, validazioni di ottica, occhio e pelle, molecole;
#  - Modello fisico: il corpo MuJoCo sorgente (corpo/) e il corpo compilato del test cieco, da scaricare;
#  - nel dialogo: movimenti a parole («fai uno squat», «inchinati», «ti do una spinta») e domande sul corpo;
#  - memoria associativa in tracce HRR da 1024 neuroni con il filtro di Kalman completo (hrr/joi_hrr.c in WebAssembly,
#    joi65/memoria65.js): scritta a ogni turno, letta con l'inferenza bayesiana, consolidata nel sonno; al posto di Wassoc nel Brain.
#  - il sé come modello di predizione al posto di WpredSelf (joi65/previsione65.js): previsione di come sarà accolta la risposta,
#    analizzata e valutata da gnomon-forecast (Python) in Pyodide (WebAssembly; joi65/previsione65.py, joi65/vendor), risultati
#    nella memoria HRR (relazione «risultato_previsione», peso alto) e nello stile della risposta.
# uso: python3 strumenti/assemble65.py Joi_6_4_....html cartella_joi_matrix cartella_dati_pagina_corpo uscita.html
#      (cartella_dati_pagina_corpo = uscita di esporta_pagina_corpo.py)
import sys, os, io, json, gzip, base64, tarfile

SRC, MATRIX, PCORPO, DST = sys.argv[1:5]
R = lambda *p: os.path.join(MATRIX, *p)
rd = lambda f: open(f, encoding='utf-8').read()
rb = lambda f: open(f, 'rb').read()

print('lettura della 6.4…')
h = rd(SRC)


def rep(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, (n, old[:140])
    h = h.replace(old, new)


# ---------------------------------------------------------------- blocchi di dati
blocchi = []


def blocco(id_, dati, gz=False, mime=None):
    if gz:
        dati = gzip.compress(dati, 9, mtime=0)
    attr = ' data-gz="1"' if gz else ''
    if mime:
        attr += ' data-mime="' + mime + '"'
    blocchi.append('<script type="application/octet-stream" id="' + id_ + '"' + attr + '>' + base64.b64encode(dati).decode('ascii') + '</script>\n')
    print(f'  {id_}: {len(dati) / 1e6:.2f} MB' + (' (gzip)' if gz else ''))


def blocco_json(id_, obj):
    t = json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    blocchi.append('<script type="application/json" id="' + id_ + '">' + t + '</script>\n')
    print(f'  {id_}: {len(t) / 1e6:.2f} MB (json)')


print('blocchi del corpo…')
# il sistema motorio: modulo WebAssembly (un file JS col .wasm dentro) e il codice del worker
blocco('j65_motore_js', rb(R('motore_c', 'wasm', 'joi_motore_pagina.js')))
blocco('j65_worker_js', rb(R('joi65', 'worker_motore.js')))
# il corpo completo del test cieco (simulato nella pagina) e il sorgente MuJoCo
blocco('j65_modello_cmc', rb(R('motore_c', 'dati', 'joi_cmc.mjb')), gz=True)
tb = io.BytesIO()
with tarfile.open(fileobj=tb, mode='w') as tar:
    base = R('corpo')
    for rad, dirs, files in os.walk(base):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(rad, f)
            ti = tar.gettarinfo(p, arcname=os.path.join('corpo', os.path.relpath(p, base)))
            ti.mtime = 0; ti.uid = ti.gid = 0; ti.uname = ti.gname = ''
            with open(p, 'rb') as fh:
                tar.addfile(ti, fh)
blocco('j65_modello_corpo', tb.getvalue(), gz=True)
blocco('j65_parametri', rb(R('motore_c', 'dati', 'parametri.bin')))
episodi = json.load(open(R('motore_c', 'dati', 'episodi.json')))
for e in episodi:
    e['spinta'] = e['gruppo'] == 'spinte'
    blocco('j65_ep_%02d' % e['i'], rb(R('motore_c', 'dati', 'episodio_%02d.bin' % e['i'])), gz=True)
# «in piedi» senza spinta: l'episodio 11 (fermo) con la spinta tolta; le spinte della pagina le dà l'utente
fermo = bytearray(rb(R('motore_c', 'dati', 'episodio_11.bin')))
fermo[-48:] = b'\0' * 48
i_fermo = len(episodi)
blocco('j65_ep_%02d' % i_fermo, bytes(fermo), gz=True)
episodi.append(dict(i=i_fermo, nome='fermo', gruppo='in piedi', campioni=episodi[11]['campioni'], spinta=False))
blocco_json('j65_episodi', episodi)
blocco('j65_pelle', rb(os.path.join(PCORPO, 'pelle_pagina.json')), gz=True)
blocco('j65_tex_pelle_corpo', rb(R('corpo', 'pelle_joi.png')), mime='image/png')
blocco('j65_tex_capelli_corpo', rb(R('corpo', 'capelli_joi.png')), mime='image/png')

print('blocchi dell\'aspetto…')
blocco('j65_testa', rb(R('pagina', 'dati', 'testa.json')), gz=True)
blocco_json('j65_fili_json', json.load(open(R('pagina', 'dati', 'fili.json'))))
blocco('j65_fili_bin', rb(R('pagina', 'dati', 'fili.bin')), gz=True)
for n in ('pelle', 'iride', 'sclera'):
    blocco('j65_tex_' + n, rb(R('pagina', 'dati', n + '.png')), mime='image/png')

print('biologia…')
B = R('biologia', 'risultati')
bio = {k: json.load(open(os.path.join(B, k + '.json'))) for k in (
    'ottica', 'validazione_ottica', 'validazione_occhio', 'validazione_pelle', 'molecole', 'proporzioni_viso',
    'confronto_pagina', 'sss_cycles', 'iride_cycles')}
blocco_json('j65_bio', bio)

# le due viste in iframe (srcdoc): aspetto.html con i dati presi dalla pagina madre
asp = rd(R('pagina', 'aspetto.html'))


def rep_a(old, new):
    global asp
    assert asp.count(old) == 1, old[:100]
    asp = asp.replace(old, new)


rep_a("""     Serve un server HTTP locale (fetch dei dati): python3 -m http.server nella cartella pagina. -->""",
      """     In Joi 6.5 gira dentro la pagina di Joi (iframe): i dati li dà la pagina madre (parent.Joi65). -->""")
rep_a("'use strict';\nconst Q = new URLSearchParams(location.search);", "'use strict';\nconst J = parent.Joi65;\nconst Q = new URLSearchParams(location.search);")
rep_a("""  const [testa, fj, fb] = await Promise.all([
    fetch('dati/testa.json').then(r => r.json()),
    fetch('dati/fili.json').then(r => r.json()),
    fetch('dati/fili.bin').then(r => r.arrayBuffer())]);""",
      """  const [testa, fj, fb] = await Promise.all([J.json('j65_testa'), J.json('j65_fili_json'), J.bin('j65_fili_bin')]);""")
rep_a("""    immagine('dati/pelle.png', true), immagine('dati/iride.png', true), immagine('dati/sclera.png', true)]);""",
      """    immagine(J.url('j65_tex_pelle'), true), immagine(J.url('j65_tex_iride'), true), immagine(J.url('j65_tex_sclera'), true)]);""")
blocco('j65_aspetto_html', asp.encode('utf-8'))
blocco('j65_corpo_html', rb(R('joi65', 'corpo.html')))
blocco('j65_hrr_js', rb(R('hrr', 'wasm', 'joi_hrr.js')))
# il sé predittore: Pyodide (CPython in WebAssembly), sqlite3, gnomon-forecast e il modulo di Joi
PY = R('joi65', 'vendor', 'pyodide-0.29.3')
blocco('j65_pyodide_js', rb(os.path.join(PY, 'pyodide.js')), gz=True)
blocco('j65_pyodide_asm_js', rb(os.path.join(PY, 'pyodide.asm.js')), gz=True)
blocco('j65_pyodide_wasm', rb(os.path.join(PY, 'pyodide.asm.wasm')), gz=True)
blocco('j65_pyodide_stdlib', rb(os.path.join(PY, 'python_stdlib.zip')))
blocco('j65_pyodide_lock', rb(os.path.join(PY, 'pyodide-lock.json')), gz=True)
blocco('j65_whl_sqlite3', rb(os.path.join(PY, 'sqlite3-1.0.0-cp313-cp313-pyodide_2025_0_wasm32.whl')))
blocco('j65_whl_gnomon', rb(R('joi65', 'vendor', 'gnomon_forecast-1.4.0-py3-none-any.whl')))
blocco('j65_previsione_py', rb(R('joi65', 'previsione65.py')))

# ---------------------------------------------------------------- testo della pagina
print('modifiche alla pagina…')
rep("<title>Joi 6.4 — risposte dirette sul mondo (programmi probabilistici, pragmatica RSA, fiducia tarata), conversazione amichevole, sonno automatico</title>",
    "<title>Joi 6.5 — il corpo: aspetto (pelle, occhi, capelli), 416 muscoli in movimento (MuJoCo + CMC in WebAssembly), biologia; con il mondo, il dialogo e il sonno della 6.4</title>")
rep("<h1>🧬 Joi 6.4</h1>", "<h1>🧬 Joi 6.5</h1>")
rep("</style>\n</head>", rd(R('joi65', 'joi65.css')) + "</style>\n</head>")
rep(" * - Nessuno script, font o risorsa e' caricato da reti esterne: il file e' autonomo.",
    " * - Joi 6.5 (MATRIX; strumenti nel repository joi_matrix): il corpo. Aspetto di viso, pelle, occhi e capelli in WebGL2 (pelle\n"
    " *   con la diffusione Monte Carlo per canale, occhio di Navarro a raggi, 81.434 fili), tarato e misurato contro Cycles; corpo\n"
    " *   MuJoCo 3.17 (MyoSuite MyoBody, Apache-2.0; forma MakeHuman/MPFB2, CC0) con 416 muscoli, mosso dal maestro CMC e dai riflessi\n"
    " *   spinali in WebAssembly in un Web Worker; biologia dal genotipo ai pigmenti; il dialogo accetta movimenti a parole.\n"
    " * - Nessuno script, font o risorsa e' caricato da reti esterne: il file e' autonomo.")
J65 = rd(R('joi65', 'memoria65.js')) + '\n' + rd(R('joi65', 'joi65.js')) + '\n' + rd(R('joi65', 'previsione65.js'))
rep("function renderDiag(d) {", J65 + "\nfunction renderDiag(d) {")
rep("    ['sonno (6.4: consolidamento automatico)', sonnoLine()],",
    "    ['sonno (6.4: consolidamento automatico)', sonnoLine()],\n    ['corpo (6.5: MuJoCo + CMC in WebAssembly)', corpoLine()],\n"
    "    ['memoria HRR (6.5: tracce olografiche, Kalman completo, lettura bayesiana)', memoriaLine()],\n"
    "    ['il sé predittore (6.5: previsione → gnomon in WebAssembly → memoria HRR e stile)', J65P.linea()],")
rep("try { dlg = joiDialogo().risposta(text, { rispondiDiretto",
    "try { dlg = joiCorpo65(text) || joiMemoria65Risposta(text) || J65P.rispondi(text) || joiDialogo().risposta(text, { rispondiDiretto")
rep("const PERSONA_NOTE = `Joi 6.4: ",
    "const PERSONA_NOTE = `Joi 6.5: Joi ha un corpo. Il pulsante «🧍 Corpo» in alto apre il suo aspetto (viso, pelle, occhi e capelli calcolati dalla fisica della luce), "
    "il corpo in movimento (416 muscoli simulati con MuJoCo, guidati da un controllore e dai riflessi spinali) e la biologia (dal genotipo al colore). "
    "Puoi chiederle a parole di muoversi: «fai uno squat», «inchinati», «salutami con la mano», «apri le braccia», «ti do una spinta». "
    "Joi ricorda in una memoria associativa olografica: ogni turno e ogni fatto che le racconti si spargono su tracce da 1024 neuroni, scritti con un filtro "
    "di Kalman completo e richiamati con l'inferenza bayesiana (con la probabilità di avere ragione). Chiedile «cosa mi piace?», «dove vivo?», "
    "«cosa ricordi di me?», «abbiamo parlato di …?», «com'è fatta la tua memoria?». Nel sonno la memoria si consolida. Dopo ogni risposta Joi prevede come reagirai (se le darai ragione, quante sue parole riprenderai, "
    "quanto scriverai); gnomon, un programma di previsione in Python che gira nella pagina in WebAssembly, confronta la previsione con ciò che succede "
    "davvero, e Joi tiene i risultati nella memoria e li usa per scegliere lo stile. Chiedile «come vanno le tue previsioni?».\\n\\nJoi 6.4: ")
# i blocchi di dati prima dei lessici della 6.4
rep('<script type="application/json" id="kg64ml_en">', ''.join(blocchi) + '<script type="application/json" id="kg64ml_en">')

# srcdoc e worker dai blocchi base64 (testo UTF-8)
assert 'textContent;\n    v.appendChild(f);' in h
h = h.replace("f.srcdoc = document.getElementById(s === 'aspetto' ? 'j65_aspetto_html' : 'j65_corpo_html').textContent;",
              "f.srcdoc = j65Testo(s === 'aspetto' ? 'j65_aspetto_html' : 'j65_corpo_html');")
h = h.replace("wURL = URL.createObjectURL(new Blob([js, '\\n', el('j65_worker_js').textContent], { type: 'text/javascript' }));",
              "wURL = URL.createObjectURL(new Blob([js, '\\n', j65Testo('j65_worker_js')], { type: 'text/javascript' }));")
h = h.replace("const Joi65 = (function () {",
              "function j65Testo(id) { return new TextDecoder().decode(Uint8Array.from(atob(document.getElementById(id).textContent.trim()), c => c.charCodeAt(0))); }\nconst Joi65 = (function () {", 1)
assert "j65Testo('j65_worker_js')" in h and "f.srcdoc = j65Testo(" in h

# memoria HRR: avvio, turni, cervello, sonno, salvataggio
rep("  renderPersonalityEditor();\n",
    "  joiMemoria65Avvio(saved && saved.genome && !genomeMigrated ? saved.memoria65 : null);   // 6.5: in parallelo, non blocca l'avvio\n"
    "  J65P.avvia(saved && saved.genome && !genomeMigrated ? saved.previsione65 : null);   // 6.5: il sé predittore e gnomon (Pyodide), in parallelo\n  renderPersonalityEditor();\n")
rep("    sonno: sonnoStato,", "    sonno: sonnoStato,\n    previsione65: J65P.serializza(),   // 6.5: il sé predittore (lettura V) e il registro di gnomon (SQLite)\n    memoria65: joiMemoria65 ? joiMemoria65.serializza() : j65MemoriaSalvata,   // 6.5: memoria associativa HRR (tracce, fattorizzazione, indice dei simboli)")
rep("if (LS) { try { LS.setItem(STORE_KEY, JSON.stringify(payload)); } catch (ignored) {} }",
    "if (LS) { try { LS.setItem(STORE_KEY, JSON.stringify(Object.assign({}, payload, { memoria65: null, previsione65: null }))); } catch (ignored) {} }")
rep("  const diag = brain.step(vec, reward);\n",
    "  brain.memory.lungo = j65RicordoBrain(text);   // 6.5: il ricordo associativo entra nel termine a lungo termine\n"
    "  const diag = brain.step(vec, reward);\n  brain.memory.lungo = null;\n  const j65Stato = brain.s.slice();\n")
rep("  sonnoDopoTurno();   // 6.4: il sistema decide se e' ora di dormire",
    "  J65P.prevedi(respText, respRegister, smKind);   // 6.5: il sé prevede come sarà accolta la risposta; gnomon registra\n"
    "  j65MemoriaDopoTurno(text, obs && obs.facts, j65Stato);   // 6.5: il turno e i fatti nella memoria HRR\n  sonnoDopoTurno();   // 6.4: il sistema decide se e' ora di dormire")
rep("  const diag = brain.step(textEmbed(text, brain.inputDim), Math.tanh((text.match(/[!?]/g) || []).length * 0.3));\n",
    "  brain.memory.lungo = j65RicordoBrain(text);\n"
    "  const diag = brain.step(textEmbed(text, brain.inputDim), Math.tanh((text.match(/[!?]/g) || []).length * 0.3));\n"
    "  brain.memory.lungo = null;\n  J65P.osserva(text, diag, 0);\n  j65MemoriaDopoTurno(text, [], brain.s.slice());\n")
rep("    this.Wassoc = Array.from({ length: dVal }, () => zeros(dKey));",
    "    // 6.5: il termine a lungo termine non e' piu' Wassoc (mai scritto: era sempre zero) ma il ricordo della memoria HRR,\n"
    "    // messo qui dalla pagina prima di ogni passo sul messaggio dell'utente (null = nessun ricordo)\n    this.lungo = null;")
rep("      const lt = matVec(this.Wassoc, query);\n      return { out: lt, w: [] };",
    "      return { out: this.lungo ? this.lungo.slice() : zeros(this.dVal), w: [] };")
rep("    const longTerm = matVec(this.Wassoc, query);\n    return { out: shortTerm.map((x, j) => x + longTerm[j]), w };",
    "    const longTerm = this.lungo;\n    return { out: longTerm ? shortTerm.map((x, j) => x + longTerm[j]) : shortTerm, w };")
rep("ages: brain.memory.ages, salience: brain.memory.salience, Wassoc: brain.memory.Wassoc,",
    "ages: brain.memory.ages, salience: brain.memory.salience,")
rep("Math.sqrt(this.memory.Wassoc.reduce((s, row) => s + row.reduce((a, x) => a + x * x, 0), 0))) - 0.5);",
    "(typeof joiMemoria65 !== 'undefined' && joiMemoria65 ? joiMemoria65.statistiche().fatti : 0) / 1024) - 0.5);   // 6.5: carico della memoria HRR")
rep("    const T1 = currentPersonality().tratti();",
    "    if (typeof joiMemoria65 !== 'undefined' && joiMemoria65) { try { lines.push(...joiMemoria65.sonno()); } catch (e) { console.warn('memoria HRR', e); } }\n"
    "    const T1 = currentPersonality().tratti();")

# il sé predittore nel turno: valutazione all'inizio, stile nella scelta, previsione alla fine
rep("  const kbIntent = (lastUserIntent === 'domanda' || lastUserIntent === 'richiesta') && !dlg && !mondoR;",
    "  J65P.osserva(text, diag, dlg && dlg.feedbackPrecedente);   // 6.5: la previsione del turno prima incontra i valori reali (gnomon, HRR)\n"
    "  const kbIntent = (lastUserIntent === 'domanda' || lastUserIntent === 'richiesta') && !dlg && !mondoR;")
rep("const regBoost = (preferredRegisters.includes(m.register) ? 1.35 : 1.0) * prior;",
    "const regBoost = (preferredRegisters.includes(m.register) ? 1.35 : 1.0) * prior * J65P.fattoreStile(m.register, m.text);   // 6.5: stile dai risultati delle previsioni (memoria HRR)")
rep("  input.focus();\n  sonnoDopoTurno();\n}",
    "  input.focus();\n  J65P.prevedi(respText, 'naturale', 'estero');   // 6.5: il sé predittore\n  sonnoDopoTurno();\n}")
# WpredSelf tolto: il sé come modello di predizione (previsione65.js) ne prende il posto
rep("    this.WpredSelf = Array.from({ length: this.d }, () => Array.from({ length: this.d }, () => randn() * predScale));\n",
    "    // 6.5: WpredSelf (previsione lineare dello stato successivo, usata solo nella diagnostica) e' tolto: il se' di Joi e' ora un\n"
    "    // modello di predizione di come sara' accolta la sua risposta (previsione65.js), valutato da gnomon; predErrSelf e' il suo errore.\n")
rep("""    // --- predizione dello stato-di-se', fatta PRIMA di calcolarlo per
    // davvero: "mi aspettavo Z" confrontato con "e' diventato Y" ---
    const predictedSelf = matVec(this.WpredSelf, sPrev);
    const predErrSelf = norm(sFinal.map((v, i) => v - predictedSelf[i]));
    for (let i = 0; i < this.d; i++) {
      const e = sFinal[i] - predictedSelf[i];
      for (let j = 0; j < this.d; j++) this.WpredSelf[i][j] += predLr * e * sPrev[j];
    }
""", "")
rep("    this.predErrIn = predErrIn; this.predErrSelf = predErrSelf;", "    this.predErrIn = predErrIn;")
rep("      predErrIn, predErrSelf, attnTemp,", "      predErrIn, predErrSelf: this.predErrSelf, attnTemp,")
rep("      WpredIn: brain.WpredIn, WpredSelf: brain.WpredSelf,", "      WpredIn: brain.WpredIn,")
rep("  if ('WpredSelf' in sb) brain.WpredSelf = sb.WpredSelf;\n", "")
rep("    ['errore auto-predizione', d ? d.predErrSelf.toFixed(3) : '—'],",
    "    ['errore del sé predittore (6.5: media degli errori assoluti nelle quattro serie, scala 0–1)', d && isFinite(d.predErrSelf) ? d.predErrSelf.toFixed(3) : '—'],")
import re as _re
_resto = [m.start() for m in _re.finditer('WpredSelf', h)]
print('  WpredSelf rimasto solo nei commenti:', [h[i - 30:i + 20].replace('\n', ' ') for i in _resto])

print('scrittura…')
open(DST, 'w', encoding='utf-8').write(h)
print(DST, f'{os.path.getsize(DST) / 1e6:.1f} MB')
