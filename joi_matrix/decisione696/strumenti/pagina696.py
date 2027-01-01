#!/usr/bin/env python3
# Joi 6.9.6: dalla pagina della 6.9.5, le scelte con RL-ARD (Miletić e altri 2021): il sé, l'iniziativa in chat, le risposte quasi pari. Il resto della pagina non cambia. GPL-3.0.
# Uso: python3 pagina696.py <pagina 6.9.5> <uscita.html>      La pagina 6.9.5 si legge soltanto.
import sys, os, base64, gzip, mmap
QUI = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(QUI, '..', '..'); sys.path[:0] = [os.path.join(V, 'moduli693', 'strumenti'), os.path.join(V, 'corpo695', 'strumenti')]
import pagina693 as P3, pagina695 as P5
leggi, una, gz, LIMITE, prima, dopo = P5.leggi, P3.una, P5.gz, P5.LIMITE, P5.prima, P5.dopo
def blocco(id, b): return f'<script type="application/octet-stream" id="{id}" data-gz="1">'.encode() + gz(b) + b'</script>\n'
def operaio():      # il worker del corpo: l'agente sceglie con RL-ARD
    w = P3.operaio(leggi('omeostasi', 'js', 'worker_omeostasi.js'))
    w = una(w, "agente = M693 ? new JoiCTCS693.AgenteCTCS693(M693, { ...opz693, gamma: m.gamma || 0.95, seme: Date.now() % 1e6, fermo: !!m.pesi693 })", "const D696 = M693 && m.pesi693 && m.wasm696 && self.JoiDecisione696 ? await JoiDecisione696({ wasmBinary: m.wasm696 }).catch(() => null) : null;   // 6.9.6\n      const o693 = { ...opz693, gamma: m.gamma || 0.95, seme: Date.now() % 1e6, fermo: !!m.pesi693 };\n      agente = D696 ? new JoiARD696.AgenteARD696(M693, D696, o693) : M693 ? new JoiCTCS693.AgenteCTCS693(M693, o693)")
    w = una(w, "      rapporto('pronto', {", "      if (agente.ricorda && m.pesiAgente && m.pesiAgente.ard) agente.ricorda(m.pesiAgente.ard);   // 6.9.6: ciò che ha imparato delle proprie azioni\n      rapporto('pronto', {")
    w = una(w, "  disturbato = false;\n", "  let ard696 = null; if (agente.dopo) { if (disturbato) agente.ultima = null; else ard696 = agente.dopo(z); }   // 6.9.6: sollievo vero contro atteso (regola delta)\n  disturbato = false;\n")
    return una(w, "    scelta: agire.nomi[scelta.azione], esplora: !!scelta.esplora,\n", "    scelta: agire.nomi[scelta.azione], esplora: !!scelta.esplora,\n    ard: scelta.tempo === undefined ? null : { tempo: scelta.tempo, migliore: agire.nomi[scelta.migliore], appreso: ard696 },\n")
TESTI = [
    ('<h1>🧬 Joi 6.9.5</h1>', '<h1>🧬 Joi 6.9.6</h1>'),
    prima("/* 6.9: l'insieme legge la frase prima del Brain;", '/* Joi 6.9.6 — RL-ARD compilato con Emscripten (codice di Joi, GPL-3.0; glue di Emscripten, licenza MIT). */\n' + leggi('decisione696', 'dati', 'joidecisione696.js') + "\nif (typeof window !== 'undefined') window.JoiDecisione696 = JoiDecisione696;\n" + leggi('decisione696', 'js', 'decisione696.js')),
    prima('<script type="application/octet-stream" id="j655_modello"', (blocco('j696_wasm', open(os.path.join(V, 'decisione696', 'dati', 'joidecisione696.wasm'), 'rb').read()) + blocco('j696_js', (leggi('decisione696', 'dati', 'joidecisione696.js') + '\nself.JoiDecisione696 = JoiDecisione696;\n' + leggi('decisione696', 'js', 'ard696.js')).encode())).decode()),
    # --- il sé
    dopo("      if (c693) parti.splice(2, 0, await testoBlocco('j693_js'));\n", "      const c696 = c693 ? await JoiSFT.blocco('j696_wasm').catch(() => null) : null; if (c696) parti.splice(3, 0, await testoBlocco('j696_js'));   // 6.9.6: sceglie con RL-ARD\n"),
    ("pesi693: c693 && c693.pesi\n", "pesi693: c693 && c693.pesi, wasm696: c696\n"),
    ("      S.setPoint = m.setPoint; S.peso = m.peso; S.erroreSeMedio = m.erroreSeMedio;\n", "      S.setPoint = m.setPoint; S.peso = m.peso; S.erroreSeMedio = m.erroreSeMedio; S.ard = m.ard; if (m.ard && m.scelta !== m.ard.migliore) S.altre696 = (S.altre696 || 0) + 1;   // 6.9.6\n"),
    ("      (fuori.length ? `; fuori posto: ${fuori.join(', ')}` : '; tutto a posto');\n", "      (fuori.length ? `; fuori posto: ${fuori.join(', ')}` : '; tutto a posto') + (S.ard ? `; ultima scelta con RL-ARD in ${S.ard.tempo.toFixed(2)} s, diversa dalla prevista ${S.altre696 || 0} volte su ${S.decisioni}` : '');\n"),
    # --- la chat: si carica insieme agli altri moduli
    ("const [w, p] = await Promise.all([root.JoiSFT.blocco('j693_wasm'),", "if (root.JoiDecide) await root.JoiDecide.carica().catch(e => console.warn('decisione696', e)); const [w, p] = await Promise.all([root.JoiSFT.blocco('j693_wasm'),"),
    ("    if (d.tace) { S.risposta = 0; S.att = -1;", "    if (d.tace) { if (root.JoiDecide) root.JoiDecide.salta(); S.risposta = 0; S.att = -1;"),
    ("if (CFG.forza && am >> CFG.forza & 1) a = CFG.forza;", "const p696 = c('a_punti') >> 2, d696 = root.JoiDecide ? root.JoiDecide.iniziativa(Array.from(M.HEAPF32.subarray(p696, p696 + 3)), am, c('a_spinta', ag), c('a_valore', ag)) : null; if (d696) a = d696.scelta;   // 6.9.6: RL-ARD\n    if (CFG.forza && am >> CFG.forza & 1) a = CFG.forza;"),
    ("out.push({ tipo: 5, testo: s, domanda: true }); }", "out.push({ tipo: 5, testo: s, domanda: true, tempo: d696 ? d696.tempo : 0 }); }"),
    ("dici('pensierouno', l, { a: p.a }), domanda: true }); }", "dici('pensierouno', l, { a: p.a }), domanda: true, tempo: d696 ? d696.tempo : 0 }); }"),
    ("async function dopo693(text, risposta, lang, grave) {\n  base693 = risposta; try {", "async function dopo693(text, risposta, lang, grave) {\n  const invio696 = document.getElementById('btnSend'); invio696.disabled = true;   // 6.9.6: finché decide se aggiungere qualcosa\n  base693 = risposta; try {"),
    ("    for (const r of R) { addMsg('ai', r.testo); if (r.domanda) lastJoiAnswer = r.testo; }\n  } catch (e) { console.warn('moduli693', e); }\n", "    for (const r of R) { if (r.tempo) await JoiDecide.pausa(r.tempo, Date.now()); addMsg('ai', r.testo); if (r.domanda) lastJoiAnswer = r.testo; }\n  } catch (e) { console.warn('moduli693', e); } finally { invio696.disabled = false; }\n"),
    # --- la risposta fra quelle quasi pari
    ("      const ris = { testo: vicine[k].testo, cos: vicine[k].cos,", "      const d696 = root.JoiDecide ? root.JoiDecide.risposta(vicine, w.map(x => Math.log(x))) : null; if (d696) k = d696.scelta;   // 6.9.6: RL-ARD al posto della lotteria soft-max\n      const ris = { tempo: d696 ? d696.tempo : 0, testo: vicine[k].testo, cos: vicine[k].cos,"),
    ("  function usata(ris) { if (!ris) return; if (root.JoiModuli) root.JoiModuli.detta(ris.testo);", "  function usata(ris) { if (!ris) return; if (root.JoiDecide) root.JoiDecide.usata(ris); if (root.JoiModuli) root.JoiModuli.detta(ris.testo);"),
    dopo("JoiModuli.giudica(text, value);", " JoiDecide.giudica(text, value);"),
    prima("  await JoiModuli.carica().catch(e => console.warn('moduli693', e));   // 6.9.3\n", "  JoiDecide.ritmo(text);   // 6.9.6\n"),
    ("  renderReasoning(lastReasoning);\n\n  addMsg('ai', respText); mostraFonte657(respText);", "  renderReasoning(lastReasoning);\n\n  await JoiDecide.pausa(JoiDecide.tempoDi(respText));   // 6.9.6: il tempo della decisione\n  addMsg('ai', respText); mostraFonte657(respText);"),
    ("  renderDiag(selfDiag);\n  addMsg('ai', respText); mostraFonte657(respText);", "  renderDiag(selfDiag);\n  await JoiDecide.pausa(JoiDecide.tempoDi(respText));   // 6.9.6\n  addMsg('ai', respText); mostraFonte657(respText);"),
    # --- memoria, diagnostica
    dopo("  JoiModuli.dimentica();   // 6.9.3: promemoria, domande, pensieri\n", "  JoiDecide.dimentica();   // 6.9.6: che cosa ha imparato dei gusti della persona\n"),
    dopo("    ...JoiModuli.linee(),\n", "    ...JoiDecide.linee(),\n"),
    dopo("    moduli693: JoiModuli.serializza(),\n", "    decisione696: JoiDecide.serializza(),\n"),
    dopo("JoiModuli.avvia(saved ? saved.moduli693 : null);", " JoiDecide.avvia(saved ? saved.decisione696 : null);"),
]
if __name__ == '__main__':
    A, B = sys.argv[1:3]; assert os.path.abspath(A) != os.path.abspath(B)
    with open(A, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        i = m.find(b'<title>'); t = m[i:m.find(b'</title>', i)].decode(); assert 'Joi 6.9.5 — ' in t; P, err = [], []
        for a, b in TESTI + [(t, t.replace('Joi 6.9.5 — ', 'Joi 6.9.6 — le scelte sono una gara (RL-ARD); '))]:
            x = a.encode(); i = m.find(x); n = 0 if i < 0 else 1 + (m.find(x, i + 1) >= 0)
            if n != 1: err.append((n, a[:110])); continue
            P.append((i, i + len(x), b.encode()))
        assert not err, err
        i, j, c = P5.blocco(m, 'j653_worker_js'); P.append((i, j, gz(operaio().encode()) if c else base64.b64encode(operaio().encode())))
        P.sort(); assert all(P[k][1] <= P[k + 1][0] for k in range(len(P) - 1)), 'si sovrappongono'
        fine = len(m) + sum(len(b) - (j - i) for i, j, b in P); assert fine <= LIMITE, ('troppo grande', fine - LIMITE)
        with open(B, 'wb') as o:
            q = 0
            for i, j, b in P + [(len(m), len(m), b'')]:
                while q < i: n = min(i - q, 1 << 26); o.write(m[q:q + n]); q += n
                o.write(b); q = j
    print('scritto', B, os.path.getsize(B), 'byte; restano', LIMITE - os.path.getsize(B))
