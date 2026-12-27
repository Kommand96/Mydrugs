#!/usr/bin/env python3
# Joi 6.9: innesta nella pagina della 6.8 la dinamica dell'insieme (motore690 in WebAssembly, insieme690.js, riprese690.js), l'attenzione e l'energia del Brain corrette e l'ascolto tenuto dallo stato comune. GPL-3.0.
# Uso: python3 pagina690.py <pagina 6.8> <uscita.html>      La pagina 6.8 si legge soltanto. Si lavora sui byte: il browser ne accetta 2147483647.
import sys, os, base64, mmap, json
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI); from innesti_brain690 import BRAIN, rd
D = lambda *p: os.path.join(QUI, '..', *p); LIMITE = 2147483647; b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
def tutti():
    din = lambda f: open(D('..', 'dinamica', 'js', f), encoding='utf8').read(); FIL = "!(JoiFilo.CFG.ultimo || JoiSapere.diParole(text))"
    modulo = din('dinamica690.js') + rd('insieme690.js') + rd('riprese690.js') + "JoiDinamica.avvia('" + din('motore690.b64').strip() + "'); JoiInsieme.usaPesi(Uint8Array.from(atob('" + b64(D('dati', 'letture690.bin')) + "'), c => c.charCodeAt(0)));\n" \
      "/* 6.9: l'insieme legge la frase prima del Brain; un cambio di modo della conversazione alza l'attenzione */\nasync function insieme690(text, l) { try { const r = await JoiInsieme.turno(text, l, activeConvId); if (r && brain && brain.corpo690) brain.corpo690.novita = r.novita; } catch (e) { console.warn('insieme690', e); } }\n"
    return BRAIN + [
    ("/* Joi 6.5.9 — salute659.js", modulo + "/* Joi 6.5.9 — salute659.js"),
    # il Brain: salvataggi e riposo
    ("'identityAnchor', 'continuity', 'normStat']) b[k] = sb[k];", "'identityAnchor', 'continuity', 'normStat']) b[k] = sb[k]; migra690(b, sb);"),
    ("  if (sb.normStat && typeof sb.normStat.n === 'number') brain.normStat = sb.normStat;\n}", "  if (sb.normStat && typeof sb.normStat.n === 'number') brain.normStat = sb.normStat;\n  migra690(brain, sb);\n}"),
    ("    if (brainRicreato651 || genomeMigrated) ripassa680(brain, conversations, activeConvId);", "    if (brainRicreato651 || genomeMigrated) { ripassa680(brain, conversations, activeConvId); brain.energy = 1; }"),
    ("    const epi = brain.reproduce({ esperienza: f }) || [];\n", "    const epi = brain.reproduce({ esperienza: f }) || [];\n    brain.energy = clip(brain.energy + CORPO690.sonno * (1 - brain.energy), 0, 1);   // 6.9: dormire riposa\n"),
    # il messaggio della persona passa dall'insieme
    ("  const vec = textEmbed(text, brain.inputDim);\n  const reward = Math.tanh(", "  await insieme690(text, 'it');   // 6.9\n  const vec = textEmbed(text, brain.inputDim);\n  const reward = Math.tanh("),
    ("  brain.memory.lungo = j65RicordoBrain(text);\n  const diag = brain.step(textEmbed(text, brain.inputDim), ", "  await insieme690(text, li.lang);   // 6.9\n  brain.memory.lungo = j65RicordoBrain(text);\n  const diag = brain.step(textEmbed(text, brain.inputDim), "),
    # italiano: l'ascolto tenuto dallo stato comune
    ("    if (" + FIL + " && (!dlg || dlg.atto === 'empatia')) {   // 6.5.6", "    let ced690 = null; if (" + FIL + " && JoiRiprese.cede(dlg, t659, 'it', activeConvId)) { ced690 = dlg; dlg = null; }   // 6.9: «che bella notizia» non si dice a chi racconta una difficoltà\n    if (" + FIL + " && (!dlg || dlg.atto === 'empatia')) {   // 6.5.6"),
    ("{ moltiplicatore: psi656Molt(true), emozione: !!dlg }); if (a656) dlg = a656; }", "{ moltiplicatore: psi656Molt(true), emozione: !!dlg, insieme: await JoiRiprese.resta(t659, 'it', activeConvId), frena: JoiRiprese.frena(activeConvId) }); if (a656) dlg = a656; }"),
    ("    if (" + FIL + ") dlg = await joiEmozioni658(t659, 'it', dlg);", "    if (!dlg && ced690) dlg = ced690;\n    if (" + FIL + ") dlg = await joiEmozioni658(t659, 'it', dlg);"),
    # le altre sei lingue
    ("      const dlg = (JoiFilo.CFG.ultimo || JoiSapere.diParole(text)) ? null : joiDialogo().risposta(t659, { lingua: li.lang,", "      const dlg690 = (JoiFilo.CFG.ultimo || JoiSapere.diParole(text)) ? null : joiDialogo().risposta(t659, { lingua: li.lang,"),
    ("      const a656 = " + FIL + " && (!dlg || dlg.atto === 'empatia') ? await JoiPsi.ascolta(t659, li.lang, activeConvId, { moltiplicatore: psi656Molt(false), emozione: !!dlg })", "      const ced690 = " + FIL + " && JoiRiprese.cede(dlg690, t659, li.lang, activeConvId);   // 6.9\n      const a656 = " + FIL + " && (!dlg690 || dlg690.atto === 'empatia' || ced690) ? await JoiPsi.ascolta(t659, li.lang, activeConvId, { moltiplicatore: psi656Molt(false), emozione: !!dlg690 && !ced690, insieme: await JoiRiprese.resta(t659, li.lang, activeConvId), frena: JoiRiprese.frena(activeConvId) })"),
    ("      const e658 = " + FIL + " && (!dlg ||", "      const dlg = ced690 && a656 ? null : dlg690, e658 = " + FIL + " && (!dlg ||"),
    # psi656: lo stato comune tiene aperto l'ascolto
    ("segue = s.attiva && (P[0] >= m.soglia_seguito[L] || s.lutto === 1 && IO[L].test(testo));", "segue = s.attiva && (P[0] >= m.soglia_seguito[L] && !opz.frena || s.lutto === 1 && IO[L].test(testo)) || !!opz.insieme;   // 6.9: o lo stato comune dei moduli\n    if (aperta && root.JoiInsieme) root.JoiInsieme.apri(id);"),
    ("      const g = AP && aperta ? AP.testi('aperta', L) : []; if (s.generiche >= g.length) return null;", "      const g = AP && aperta ? AP.testi('aperta', L) : []; if (s.generiche >= g.length) { const r = opz.insieme && root.JoiRiprese ? root.JoiRiprese.ripresa(testo, L, id) : null; if (!r) return null; s.temi = temi; stato.tenute = (stato.tenute || 0) + 1; return mano(r, 'ripresa: ascolto tenuto dallo stato comune'); }"),
    ("daBuffer, usaModello, _bancaDa: bancaDa, _sedute: sedute, soloSapere, apre };", "daBuffer, usaModello, _bancaDa: bancaDa, _sedute: sedute, soloSapere, apre, meta: () => M && M.meta };"),
    ("const e = await JoiEmozioni.rispondi(text, l, activeConvId, {}); if (!e) return dlg;", "const e = await JoiEmozioni.rispondi(text, l, activeConvId, dlg.atto === 'ascolto' ? { solo: 'difficili' } : {}); if (!e) { if (dlg.atto === 'ascolto' && dlg.fonte !== 'mano' && JoiEmozioni.stato.ultimo && JoiEmozioni.stato.ultimo.buona && JoiRiprese.T[l]) { dlg.testo = JoiRiprese.apertura(l); dlg.fonte = 'mano'; const s = JoiPsi._sedute.get(activeConvId); if (s) s.ultima = dlg.testo; } return dlg; }   // 6.9: a uno sfogo non si risponde con un'emozione bella"),
    # avvio, salvataggio, diagnostica, licenze, titolo
    (".then(() => JoiGrafo.prepara())", ".then(() => JoiGrafo.prepara()).then(() => JoiInsieme.accendi())"),
    ("    conversations, activeConvId,\n  };\n}", "    insieme690: JoiInsieme.salva(),   // 6.9: lo stato comune di ogni conversazione\n    conversations, activeConvId,\n  };\n}"),
    ("  JoiFilo.ripristina(saved && saved.filo670);   // 6.7\n", "  JoiFilo.ripristina(saved && saved.filo670);   // 6.7\n  JoiInsieme.riprendi(saved && saved.insieme690);   // 6.9\n"),
    ("    ['metacognizione (6.6: MAC, nove componenti che confrontano le loro stime)', JoiMeta.linea()],\n", "    ['dinamica dell\\'insieme (6.9: cinque moduli che si influenzano)', JoiInsieme.linea()],\n    ['metacognizione (6.6: MAC, nove componenti che confrontano le loro stime)', JoiMeta.linea()],\n"),
    ("<title>Joi 6.8 — ", "<title>Joi 6.9 — i moduli si influenzano e tengono insieme il filo dell’ascolto; attenzione ed energia che cambiano davvero; "),
    ("<h1>🧬 Joi 6.5.4</h1>", "<h1>🧬 Joi 6.9</h1>")]
def main():
    f = open(sys.argv[1], 'rb'); h = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ); mal = []; R = []
    for a, b in tutti():
        a, b = a.encode(), b.encode(); i = h.find(a)
        if i < 0 or h.find(a, i + 1) >= 0: mal.append(f'trovato {0 if i < 0 else "più di una"} volta: {a.decode()[:140]!r}')
        else: R.append((i, i + len(a), b))
    R.sort()
    for x, y in zip(R, R[1:]):
        if x[1] > y[0]: mal.append(f'sostituzioni sovrapposte: {x[2][:80]!r} e {y[2][:80]!r}')
    n = len(h) + sum(len(t) - (b - a) for a, b, t in R)
    if n > LIMITE: mal.append(f'troppo grande: {n}')
    if mal: print('NIENTE SCRITTO:\n - ' + '\n - '.join(mal)); return 2
    if '--prova' in sys.argv: print('tutto a posto', len(R), 'innesti;', n, 'byte'); return 0
    with open(sys.argv[2], 'wb') as o:
        p = 0
        for a, b, t in R + [(len(h), len(h), b'')]:
            while p < a: c = h[p:min(a, p + (8 << 20))]; o.write(c); p += len(c)
            p = b; o.write(t)
    print('scritto', sys.argv[2], n, 'byte; restano', LIMITE - n); return 0 if os.path.getsize(sys.argv[2]) == n else 3
if __name__ == '__main__': sys.exit(main())
