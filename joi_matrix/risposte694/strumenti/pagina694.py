#!/usr/bin/env python3
# Joi 6.9.4: dalla pagina della 6.9.2, con gli stessi collegamenti della 6.9.3 (moduli693/strumenti/pagina693.py), i moduli C++ senza vg, le risposte per argomento, la banca di frasi ripulita, le altre frasi fisse e i promemoria mai in anticipo. GPL-3.0.
# Uso: python3 pagina694.py <pagina 6.9.2> <uscita.html> <cartella>      La pagina 6.9.2 si legge soltanto. In <cartella>: joimoduli694.js e .wasm, risposte694.bin.gz, banca/{relazione694.bin.gz, banca_xx.json.gz, vett_xx.bin.gz}
import sys, os, base64, mmap, gzip
QUI = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(QUI, '..', '..', 'moduli693'); sys.path.insert(0, os.path.join(V, 'strumenti'))
import pagina693 as P3
LIMITE = 2147483647; LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; una = P3.una; b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode(); nuovo = lambda *p: open(os.path.join(QUI, '..', *p), encoding='utf8').read()
SEDUTA = "{ const s = JoiPsi._sedute.get(activeConvId); return !!(s && s.attiva); }"
def js693(t):      # moduli693.js: il minuto cominciato conta, e niente vg
    t = una(t, "  function leggiPesi(u8)", "  const oraf = (d = Date.now()) => (d - new Date(d).getTimezoneOffset() * 6e4) / 6e4;      // 6.9.4: con i secondi, per non arrivare in anticipo\n  function leggiPesi(u8)")
    t = una(t, "const E = t('p_leggi', testo, l, o).split", "const E = t('p_leggi', testo, l, oraf()).split"); t = una(t, " · testi e legami sul grafo di variazione di vg (varianti.hpp; vgteam/vg, MIT)", " · testi con alternative (varianti.hpp)"); return una(t, "(grafo di vg)", "(cammino nel grafo dei ricordi)")
def blocco(m, id):      # (inizio, fine) del contenuto di un blocco della pagina
    a = f'<script type="application/octet-stream" id="{id}"'.encode(); i = m.find(a); assert i >= 0 and m.find(a, i + 1) < 0, id; k = m.find(b'>', i) + 1; assert b'data-gz="1"' in m[i:k], id; return k, m.find(b'</script>', k)
def tutti(m, D):
    vecchio = P3.nuovo; P3.nuovo = lambda *p: js693(vecchio(*p)) if p[-1] == 'moduli693.js' else 'Joi 6.9.4 e i suoi moduli in WebAssembly sono sotto GPL-3.0. Compilati con Emscripten (licenza MIT), che vi aggiunge parti di musl (MIT) e di libc++ (Apache 2.0 con eccezione LLVM).\n' if p[-1] == 'LICENZE.txt' else vecchio(*p)
    q0, q1 = P3.tutti(m, os.path.join(D, 'joimoduli694.js'), os.path.join(V, 'dati', 'pesi693.bin.gz')); P3.nuovo = vecchio; o = []
    for a, b in q0 + q1:
        if a.startswith("/* 6.9: l'insieme legge"):
            i, j = b.index('/* Joi 6.9.3 — il modulo dei moduli C++'), b.index('*/') + 2; b = b[:i] + '/* Joi 6.9.4 — i moduli C++ compilati con Emscripten; licenze nel blocco j693_licenze. */' + b[j:]
            b = b.replace(a, nuovo('js', 'risposte694.js') + "/** 6.9.4: l'ultima frase di Joi in questa conversazione */\nfunction prima694() { const v = document.querySelectorAll('#chat .msg.ai'), u = v[v.length - 1]; return u && u.firstChild ? u.firstChild.textContent : ''; }\n/** l'ascolto cominciato per sbaglio in questo turno non resta aperto (mai dopo una crisi) */\nfunction chiudi694(prima) { const s = !prima && JoiPsi._sedute.get(activeConvId); if (s && s.attiva && !s.volteCrisi && !s.crisi) s.attiva = false; }\n" + a)
        elif a.startswith('async function sendForeignMessage'): b = una(b, "fisso: /promemoria", "fisso: !!(lastDialogo && lastDialogo.mossa) || /promemoria")      # le domande le fa già la risposta
        elif a.startswith('<title>'): b = '<title>Joi 6.9.4 — risponde a quello che le dici, senza fingersi una persona e senza inventare fatti su di te; '
        elif a.startswith('<h1>'): b = '<h1>🧬 Joi 6.9.4</h1>'
        elif a.startswith('<script type="application/octet-stream" id="j655_modello"'): b = b.replace(a, '<script type="application/octet-stream" id="j694_risposte" data-gz="1">' + b64(os.path.join(D, 'risposte694.bin.gz')) + '</script>\n' + a)
        elif a.startswith("function scordaUtente692"): b += '  JoiRisposte.dimentica();   // 6.9.4: argomento in corso e frasi già dette\n'
        elif a.startswith('    relazione692: JoiRelazione'): b += '\n    risposte694: JoiRisposte.serializza(),   // 6.9.4'
        elif a.startswith('  JoiRelazione.avvia(saved'): b += ' JoiRisposte.avvia(saved ? saved.risposte694 : null);'
        elif a.startswith("    ['relazione (6.9.2)'"): b = b.replace(a, "    ['risposte per argomento (6.9.4)', JoiRisposte.linea()],\n" + a)
        elif a.startswith('const preSFT ='): b = una(b, "JoiModuli.carica().then(() => JoiModuli.battito())", "JoiModuli.carica().then(() => { JoiModuli.battito(); return JoiRisposte.carica(); })")
        o.append((a, b))
    prima = lambda a, b: (a, b + a)
    o += [
    # italiano: il ramo è già scelto; le risposte per argomento prendono il posto soltanto dei rami deboli
    prima("  respText = JoiSalute659.cauto(text, respText, 'it', fonte658);   // 6.5.9", """  if (!(lastKnowledge && lastKnowledge.kind !== 'kb') && JoiSalute659.cauto(text, respText, 'it', fonte658) === respText) {   // 6.9.4: le risposte per argomento (mai sopra crisi, salute, relazione, ricordi, promemoria, comandi e conti)
    const r694 = await JoiRisposte.scrivi(text, 'it', { risposta: respText, tipo: smKind, atto: dlg && dlg.atto, seduta: seduta694, minore: JoiRelazione._S.minore, prima: prima694(), fonte: smKind === 'sft' ? sftIt.fonte : '', cos: smKind === 'sft' ? sftIt.cos : 0 }).catch(e => { console.warn('risposte694', e); return null; });
    if (r694) { respText = r694.testo; smKind = lastSmKind = 'argomento'; respRegister = 'naturale'; lastDialogo = r694; lastKnowledge = null; if (mondoR) { mondoR = null; lastMondo = null; } chiudi694(seduta694); }
  }
"""),
    prima("  const isCmd64 = !!(lastReasoning && lastReasoning.isJoiCommand);", "  const seduta694 = (() => " + SEDUTA + ")();   // 6.9.4: l'ascolto era già cominciato prima di questo messaggio\n"),
    # altre lingue
    prima("  respText = JoiSalute659.cauto(text, respText, li.lang, fonte658);   // 6.5.9", """  if (Lingue64 && Lingue64.lingue.includes(li.lang) && JoiSalute659.cauto(text, respText, li.lang, fonte658) === respText) {   // 6.9.4
    const vuota = respText.includes(mlReplyText(li.lang, li.variant && li.variant.determined ? li.variant.code : null, 'lead')), banca = !!sftX && respText === sftX.testo;
    const tipo = lastDialogo ? 'dialogo' : lastKnowledge && lastKnowledge.kind === 'kb' ? 'knowledge' : lastMondo670 !== lastMondo && lastMondo ? 'mondo' : banca ? 'sft' : vuota ? 'debole' : 'altro';
    const r694 = await JoiRisposte.scrivi(text, li.lang, { risposta: respText, tipo, atto: lastDialogo && lastDialogo.atto, seduta: seduta694, minore: JoiRelazione._S.minore, prima: prima694(), fonte: banca ? sftX.fonte : '', cos: banca ? sftX.cos : 0 }).catch(e => { console.warn('risposte694', e); return null; });
    if (r694) { respText = r694.testo; lastDialogo = r694; lastKnowledge = null; lastMondo = lastMondo670; chiudi694(seduta694); }
  }
"""),
    prima("  const lastMondo670 = lastMondo;", "  const seduta694 = (() => " + SEDUTA + ")();   // 6.9.4\n"),
    # «Adoro la musica per pianoforte» in una chiacchierata italiana non è spagnolo: decidono le parole conosciute
    ("langInfo = lingua659(lingua0, text, l => lingua0.probs && lingua0.probs[l] || 0, mlKnown);", "langInfo = lingua694(lingua659(lingua0, text, l => lingua0.probs && lingua0.probs[l] || 0, mlKnown), convNow && convNow.lang, text);"),
    prima("let lingua655Prec = null;   // 6.5.5: lingua del turno precedente", """/** 6.9.4: si resta nella lingua della conversazione se ne conosce (quasi) tutte le parole e l'altra ne conosce di meno */
function lingua694(li, prec, testo) {
  if (!prec || li.lang === prec || /^comando/.test(li.reason || '')) return li; const w = mlWords(testo); if (w.length < 3 || w.length > 12) return li;
  const quante = l => w.filter(x => mlKnown(l, x)).length, a = quante(prec), sicura = (li.probs && li.probs[prec] || 0) >= .95 && a >= quante(li.lang) - 1; if (!sicura && (a < .6 * w.length || a <= quante(li.lang))) return li;
  return { ...li, lang: prec, name: ML_LANG_NAMES[prec], confidence: Math.max(.5, li.probs && li.probs[prec] || 0), reason: 'lettere e parole sono della lingua della conversazione', variant: joiDetectVariant(testo, prec) };
}
"""),
    # «come stai?»: il corpo è simulato, e si dice
    ("    if (!S.pronto || !S.z) return 'Il mio corpo si sta ancora accendendo.';", "    if (!S.pronto || !S.z) return 'Bene, grazie. Il mio corpo è solo simulato, e si sta ancora accendendo. E tu, come stai?';"),
    ("return `Sto bene: ${che}. (pulsione ${S.spinta.toFixed(2)}, ${(S.t / 3600).toFixed(1)} ore di vita)`;", "return `Sto bene, grazie! Il mio corpo è solo simulato: in questo momento ${che}. E tu, come stai?`;"),
    ("return `${v.join(', ')}. Per questo ${che}.`;", "return `Il mio corpo è solo simulato, ma adesso dice: ${v.join(', ')}. Per questo ${che}. E tu, come stai?`;"),
    # «di la musica» → «della musica», «de el yoga» → «del yoga», «em a praia» → «na praia»; e la cosa che piace si ridice dal punto di vista di Joi («il mio gatto» → «il tuo gatto»)
    *[(k + ": cosa => " + x + q + " ' + cosa", k + ": (c, cosa = cosa694('" + l + "', c)) => " + x + (q + " ' + cosa" if l == 'en' else "' + unita694('" + l + "', '" + q + "', cosa)")) for k, l, q, x in (
        ('interesse', 'it', 'di', "['Che bello! Cosa ti piace di più "), ('nonPiace', 'it', 'di', "'Capisco. Cosa non ti piace "), ('interesse', 'es', 'de', "['¡Qué bien! ¿Qué es lo que más te gusta "), ('nonPiace', 'es', 'de', "'Entiendo. ¿Qué no te gusta "),
        ('interesse', 'pt', 'em', "['Que legal! Do que você mais gosta "), ('nonPiace', 'pt', 'em', "'Entendo. O que você não gosta "), ('interesse', 'en', 'about', "['How nice! What do you like most "), ('nonPiace', 'en', 'about', "'I see. What don\\'t you like "))],
    ("'Que bom! Há quanto tempo você gosta de ' + cosa", "'Que bom! Há quanto tempo você gosta ' + unita694('pt', 'de', cosa)"),
    prima("function lingua659(li, testo, p, nota) {", """/** 6.9.4: quello che piace all'utente, ridetto da Joi: senza «molto», senza la spiegazione che segue, «mio» diventa «tuo»; se resta troppo lungo, «questo» */
function cosa694(l, cosa) {
  const F = { it: [/^(?:molto|tanto|tantissimo|davvero|un sacco|proprio)\\s+/iu, /\\s+(?:perch[eé]'?|ma|però|anche se|quando|e (?:voglio|vorrei|ho|sono|mi))(?![\\p{L}]).*$/iu, 'questo', { mio: 'tuo', mia: 'tua', miei: 'tuoi', mie: 'tue', me: 'te' }],
    en: [/^(?:really|so much|very much)\\s+/iu, /\\s+(?:because|but|although|when|and i(?:'m|'ve)?)(?![\\p{L}]).*$/iu, 'this', { my: 'your', mine: 'yours', me: 'you', our: 'your' }],
    es: [/^(?:mucho|muchísimo|un montón)\\s+/iu, /\\s+(?:porque|pero|aunque|cuando|y (?:quiero|tengo|soy|me))(?![\\p{L}]).*$/iu, 'esto', { mi: 'tu', mis: 'tus', 'mí': 'ti' }],
    pt: [/^(?:muito|imenso|bastante)\\s+(?:de\\s+)?/iu, /\\s+(?:porque|mas|embora|quando|e (?:quero|tenho|sou))(?![\\p{L}]).*$/iu, 'isso', { meu: 'seu', minha: 'sua', meus: 'seus', minhas: 'suas', mim: 'você' }] }[l]; if (!F) return cosa;
  const t = String(cosa).replace(F[0], '').replace(F[1], '').replace(/\\p{L}+/gu, w => Object.hasOwn(F[3], w.toLowerCase()) ? F[3][w.toLowerCase()] : w).trim(); return !t || t.length > 48 ? F[2] : t;
}
/** 6.9.4: preposizione e articolo si fondono come nella lingua parlata */
function unita694(l, p, cosa) {
  const m = String(cosa).match(l === 'it' ? /^(?:(il|lo|la|i|gli|le)\\s+|(l)['’])(.+)$/iu : l === 'es' ? /^(el)\\s+(.+)$/u : /^(os?|as?)\\s+(.+)$/iu); if (!m) return p + ' ' + cosa;
  if (l === 'it') return m[2] ? "dell'" + m[3] : { il: 'del', lo: 'dello', la: 'della', i: 'dei', gli: 'degli', le: 'delle' }[m[1].toLowerCase()] + ' ' + m[3];
  return (l === 'es' ? 'del' : (p === 'em' ? 'n' : 'd') + m[1].toLowerCase()) + ' ' + m[2];
}
"""),
    # le frasi fisse: quando il mazzo ricomincia, non si ripete l'ultima detta
    ("if (!u.length) { S.usate = S.usate.filter(x => !x.startsWith(l + k)); u = I; }", "if (!u.length) { const mia = x => x.startsWith(l + k) && /^\\d+$/.test(x.slice((l + k).length)), q = S.usate.filter(mia).pop(); S.usate = S.usate.filter(x => !mia(x)); u = I.length > 1 ? I.filter(i => l + k + i !== q) : I; } /* 6.9.4: mai due volte di fila */"),
    ("if (S.usate.length > 120) S.usate.splice(0, 40);", "if (S.usate.length > 240) S.usate.splice(0, 80);")]
    B = []; sostituisci = lambda id, p: B.append((*blocco(m, id), b64(p).encode(), id)); sostituisci('j692_relazione', os.path.join(D, 'banca', 'relazione694.bin.gz'))
    for l in LG: sostituisci('j655_banca_' + l, os.path.join(D, 'banca', f'banca_{l}.json.gz')); sostituisci('j655_vett_' + l, os.path.join(D, 'banca', f'vett_{l}.bin.gz'))
    return o, B
if __name__ == '__main__':
    A, B, D = sys.argv[1:4]; assert os.path.abspath(A) != os.path.abspath(B)
    with open(A, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        q, P = tutti(m, D); err = []
        for a, b in q:
            x = a.encode(); i = m.find(x); n = 0 if i < 0 else 1 + (m.find(x, i + 1) >= 0)
            if n != 1: err.append((n, a[:110])); continue
            P.append((i, i + len(x), b.encode(), a))
        assert not err, err
        P.sort(key=lambda p: (p[0], p[1])); U = []
        for i, j, b, a in P:      # più aggiunte sullo stesso punto si uniscono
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
