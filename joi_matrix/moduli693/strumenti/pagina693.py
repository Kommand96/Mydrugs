#!/usr/bin/env python3
# Joi 6.9.3: nella pagina della 6.9.2 mette i moduli C++ (WebAssembly) e li collega: impegni, curiosità, iniziativa, corpo fungiforme, sonno, agente CTCS-HRRL del corpo. Il resto della pagina non cambia. GPL-3.0.
# Uso: python3 pagina693.py <pagina 6.9.2> <uscita.html> <joimoduli693.js> <pesi693.bin.gz>      La pagina 6.9.2 si legge soltanto. Si lavora sui byte: il browser ne accetta 2147483647.
import sys, os, base64, mmap, gzip
QUI = os.path.dirname(os.path.abspath(__file__)); LIMITE = 2147483647; nuovo = lambda *p: open(os.path.join(QUI, '..', *p), encoding='utf8').read(); gz = lambda b: base64.b64encode(gzip.compress(b, 9, mtime=0)).decode()
def una(s, a, b): assert s.count(a) == 1, (s.count(a), a[:90]); return s.replace(a, b)
def operaio(w):      # il codice del worker del corpo: agente in C++ se il modulo si carica, quello in JavaScript altrimenti
    w = una(w, "      agente = new JoiCTCS.AgenteCTCS({", "      const M693 = m.wasm693 && self.JoiModuli693 ? await JoiModuli693({ wasmBinary: m.wasm693 }).catch(() => null) : null;   // 6.9.3\n      const opz693 = {")
    w = una(w, "        eps: m.eps === undefined ? 0.30 : m.eps, esponente: m.esponente || 1\n      });\n      if (m.pesiAgente) agente.carica(m.pesiAgente);", "        eps: m.eps === undefined ? 0.30 : m.eps, esponente: m.esponente || 1\n      };\n      agente = M693 ? new JoiCTCS693.AgenteCTCS693(M693, { ...opz693, gamma: m.gamma || 0.95, seme: Date.now() % 1e6, fermo: !!m.pesi693 }) : new JoiCTCS.AgenteCTCS(opz693);\n      { const p = M693 ? m.pesi693 || m.pesiAgente : m.pesiAgente && !m.pesiAgente.cpp ? m.pesiAgente : null; if (p) agente.carica(p); }")
    return una(w, "  // 3. allostasi:", "  if (zPrima && agente.ripassa && /dorm/.test(agire.nomi[azionePrima])) agente.ripassa(100);   // 6.9.3: dormendo ripassa le esperienze\n  // 3. allostasi:")
def tutti(m, J, W):
    a, b = b'<script type="application/octet-stream" id="j653_worker_js"', b'</script>'; i = m.find(a); assert i >= 0 and m.find(a, i + 1) < 0; k = m.find(b'>', i) + 1; f = m.find(b, k); testa = m[i:k].decode(); testo = base64.b64decode(m[k:f].strip()); testo = (gzip.decompress(testo) if 'data-gz="1"' in testa else testo).decode('utf8')
    glue = open(J, encoding='utf8').read().strip(); prima = lambda a, b: (a, b + a); dopo = lambda a, b: (a, a + b); blocco = lambda id, b64: '<script type="application/octet-stream" id="' + id + '" data-gz="1">' + b64 + '</script>\n'; assert '</script' not in glue
    return [(m[i:f].decode(), '<script type="application/octet-stream" id="j653_worker_js" data-gz="1">' + gz(operaio(testo).encode('utf8')))], [
    prima("/* 6.9: l'insieme legge la frase prima del Brain;", '/* Joi 6.9.3 — il modulo dei moduli C++, compilato con Emscripten. Contiene parti di vg (vgteam/vg), libhandlegraph, libbdsg (licenza MIT), structures (Apache 2.0) e sparsepp (BSD): testi in moduli693/LICENZE.txt e nel blocco j693_licenze. */\n' + glue + '\nif (typeof window !== \'undefined\') window.JoiModuli693 = JoiModuli693;\n' + nuovo('js', 'moduli693.js')),
    prima('<script type="application/octet-stream" id="j655_modello"', blocco('j693_wasm', gz(open(J[:-2] + 'wasm', 'rb').read())) + blocco('j693_pesi', base64.b64encode(open(W, 'rb').read()).decode()) + blocco('j693_js', gz((glue + '\nself.JoiModuli693 = JoiModuli693;\n' + nuovo('js', 'ctcs693.js')).encode('utf8'))) + blocco('j693_licenze', gz(nuovo('LICENZE.txt').encode('utf8')))),
    # il corpo
    ("                                       testoBlocco('j653_worker_js')]);\n", "                                       testoBlocco('j653_worker_js')]), c693 = await JoiModuli.perCorpo();   // 6.9.3: l'agente del corpo in C++\n      if (c693) parti.splice(2, 0, await testoBlocco('j693_js'));\n"),
    ("        pesiAgente: salvato && salvato.pesiAgente ? salvato.pesiAgente : null\n", "        pesiAgente: salvato && salvato.pesiAgente ? salvato.pesiAgente : null, wasm693: c693 && c693.wasm, pesi693: c693 && c693.pesi\n"),
    # la risposta: prima le crisi e la salute, poi gli impegni
    dopo("  addMsg('user', text, describeLangInfo(langInfo));\n", "  await JoiModuli.carica().catch(e => console.warn('moduli693', e));   // 6.9.3\n"),
    prima("  const meta660 = !crisi656 && !isCmd64 && !rel692 ?", "  const pm693 = !crisi656 && !isCmd64 && !Joi654.inGioco() ? JoiModuli.prima(text, 'it', rel692) : null;   // 6.9.3: «ricordami…», «che cosa devo fare?», «basta domande»\n"),
    ("  const meta660 = !crisi656 && !isCmd64 && !rel692 ?", "  const meta660 = !crisi656 && !isCmd64 && !rel692 && !pm693 ?"),
    ("  else if (rel692) { dlg = rel692; lastDialogo = dlg; }\n", "  else if (pm693) { dlg = pm693; lastDialogo = dlg; }\n  else if (rel692) { dlg = rel692; lastDialogo = dlg; }\n"),
    prima("  JoiFilo.osserva(activeConvId, text, respText, 'it',", "  await dopo693(text, respText, 'it', !!crisi656);   // 6.9.3\n"),
    ("if (c656) { lastDialogo = c656; respText = c656.testo; } }   // 6.5.6: prima di tutto\n", "if (c656) { lastDialogo = c656; respText = c656.testo; } }   // 6.5.6: prima di tutto\n  const grave693 = !!respText;   // 6.9.3\n"),
    ("if (r692) { lastDialogo = r692; respText = r692.testo; } }   // 6.9.2", "const pm693 = JoiModuli.prima(text, li.lang, r692), q693 = pm693 || r692; if (q693) { lastDialogo = q693; respText = q693.testo; } }   // 6.9.2; 6.9.3"),
    prima("  JoiFilo.osserva(activeConvId, text, respText, li.lang,", "  await dopo693(text, respText, li.lang, grave693);   // 6.9.3\n"),
    prima("async function sendForeignMessage(text, li) {", """// 6.9.3: dopo la risposta, in un messaggio a parte: un promemoria scaduto, una domanda, un pensiero. Mai nei turni di crisi e di salute.
async function dopo693(text, risposta, lang, grave) {
  base693 = risposta; try {
    const a = lastDialogo && lastDialogo.atto || '', u = JoiEmozioni.stato && JoiEmozioni.stato.ultimo; if (grave) zitta693 = Date.now() + 6e5;
    const R = await JoiModuli.dopo(text, risposta, lang, { tace: grave || Joi654.inGioco(), triste: /ascolto|empatia|crisi/.test(a) || a === 'emozione' && !(u && u.buona), fisso: /promemoria|minore|salute|congedo|scorda|crisi/.test(a) || JoiSalute659.cauto(text, '§', lang, null) !== '§' || !!lastKnowledge || !!(lastMondo && lastMondo.testo === risposta) });   // a chi chiede un'informazione si risponde e basta
    for (const r of R) { addMsg('ai', r.testo); if (r.domanda) lastJoiAnswer = r.testo; }
  } catch (e) { console.warn('moduli693', e); }
}
let zitta693 = 0, base693 = ''; window.joiNome693 = () => joiDialogo().nome;
JoiModuli.collega(() => !document.getElementById('btnSend').disabled && Date.now() > zitta693, R => { for (const r of R) addMsg('ai', r.testo); });
"""),
    ("  if (!respText) respText = composeForeignReply(text, li, lastPOSResult);", "  if (!respText) respText = JoiModuli.evento(li.lang) || composeForeignReply(text, li, lastPOSResult);"),
    # il corpo fungiforme nella scelta delle risposte e nei pollici
    ("out.push({ testo: t, cos: s - B.lw[B.fonti[i]], punti: s, fonte: B.F[B.fonti[i]] });", "out.push({ testo: t, cos: s - B.lw[B.fonti[i]], punti: s, fonte: B.F[B.fonti[i]], i });"),
    ("      const fiducia = cand[0].cos >= soglia(lingua);\n", "      const fiducia = cand[0].cos >= soglia(lingua), primo693 = cand[0].cos; if (root.JoiModuli) root.JoiModuli.mosca(lingua, cand);   // 6.9.3: novità e giudizio dal corpo fungiforme\n"),
    ("* Math.max(0.05, molt(c.testo)));\n      const tot", "* Math.max(0.05, molt(c.testo)) * (c.m693 || 1));\n      const tot"),
    ("cos: vicine[k].cos, primo: cand[0].cos, fiducia,", "cos: vicine[k].cos, primo: primo693, fiducia,"),
    ("  function usata(ris) { if (!ris) return;", "  function usata(ris) { if (!ris) return; if (root.JoiModuli) root.JoiModuli.detta(ris.testo);"),
    dopo("        semanticMemory.feedback(responseIntent || lastUserIntent, value);\n", "        JoiModuli.giudica(text, value);   // 6.9.3: vale anche per le frasi simili\n"),
    # il sonno
    dopo("{ try { lines.push(...joiMemoria65.sonno()); } catch (e) { console.warn('memoria HRR', e); } }\n", "    try { lines.push(...JoiModuli.sonno()); } catch (e) { console.warn('sonno693', e); }   // 6.9.3\n"),
    # stato
    dopo("    relazione692: JoiRelazione.serializza(),", "\n    moduli693: JoiModuli.serializza(),"),
    dopo("  JoiRelazione.avvia(saved ? saved.relazione692 : null);", " JoiModuli.avvia(saved ? saved.moduli693 : null);"),
    ("const preSFT = () => setTimeout(() => { JoiSFT.banca('it')", "const preSFT = () => setTimeout(() => { JoiModuli.carica().then(() => JoiModuli.battito()).catch(e => console.warn('moduli693', e)); JoiSFT.banca('it')"),
    dopo("function scordaUtente692() {\n", "  JoiModuli.dimentica();   // 6.9.3: promemoria, domande, pensieri\n"),
    ("associazioni semantiche e ciò che hai raccontato di te? Il genoma", "associazioni semantiche, promemoria e ciò che hai raccontato di te? Il genoma"),
    prima("    ['relazione (6.9.2)', JoiRelazione.linea()],\n", "    ...JoiModuli.linee(),\n"),
    ("<title>Joi 6.9.2 — ", "<title>Joi 6.9.3 — si ricorda gli impegni e te li dice al momento giusto, fa domande per conoscerti, ripensa a ciò che le racconti; "), ("<h1>🧬 Joi 6.9.2</h1>", "<h1>🧬 Joi 6.9.3</h1>")]
if __name__ == '__main__':
    A, B, J, W = sys.argv[1:5]; assert os.path.abspath(A) != os.path.abspath(B)
    with open(A, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        P = []; q0, q1 = tutti(m, J, W); C = {}; err = []
        for a, b in q0 + q1:
            x = a.encode(); i = m.find(x); n = 0 if i < 0 else 1 + (m.find(x, i + 1) >= 0)
            if n != 1: err.append((n, a[:110])); continue
            P.append((i, i + len(x), b.encode(), a))
        assert not err, err
        # più aggiunte sullo stesso punto si uniscono
        P.sort(key=lambda p: (p[0], p[1])); U = []
        for i, j, b, a in P:
            if U and U[-1][0] == i and U[-1][1] == j and U[-1][2].endswith(a.encode()): U[-1] = (i, j, U[-1][2][:-len(a.encode())] + b); continue
            assert not U or U[-1][1] <= i, ('si sovrappongono', a[:90]); U.append((i, j, b))
        fine = len(m) + sum(len(b) - (j - i) for i, j, b in U); assert fine <= LIMITE, ('troppo grande', fine - LIMITE)
        with open(B, 'wb') as o:
            q = 0
            for i, j, b in U:
                while q < i: n = min(i - q, 1 << 26); o.write(m[q:q + n]); q += n
                o.write(b); q = j
            while q < len(m): n = min(len(m) - q, 1 << 26); o.write(m[q:q + n]); q += n
    print('scritto', B, os.path.getsize(B), 'byte; restano', LIMITE - os.path.getsize(B))
