#!/usr/bin/env python3
# Joi 6.7: innesta nella pagina della 6.6 il Brain a 4096 neuroni, la rete di contesto accanto a quella a impulsi e il filo del discorso (domande di seguito). GPL-3.0.
# Uso: python3 pagina670.py <pagina 6.6> <uscita.html> <filo670.bin.gz>
# Come per la 6.6 si lavora sui byte: la pagina passa i due miliardi di byte e il browser ne accetta 2147483647.
import sys, os, base64, mmap; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from innesti_brain670 import innesti, innesti_pagina, innesti_contesto, rd; LIMITE = 2147483647
def tutti(filo):
    I = innesti() + innesti_pagina() + innesti_contesto()
    # se la domanda è stata completata è di conoscenza: né dialogo, né ascolto, né emozioni («quando è morto?» non è un lutto)
    dp = lambda s, n=1: (s, s.replace('JoiSapere.diParole(text)', '(JoiFilo.CFG.ultimo || JoiSapere.diParole(text))', 1))
    I += [dp("dlg = JoiSapere.diParole(text) ? null : Joi654.rispondi(text)"), dp("if (!JoiSapere.diParole(text) && (!dlg || dlg.atto === 'empatia')) {"), dp("if (!JoiSapere.diParole(text)) dlg = await joiEmozioni658(t659, 'it', dlg);"),
        dp("const dlg = JoiSapere.diParole(text) ? null : joiDialogo()"), dp("const a656 = !JoiSapere.diParole(text) &&"), dp("const e658 = !JoiSapere.diParole(text) &&")]
    # il filo del discorso: dopo la ricerca, che gli serve per capire se la domanda è rivolta a Joi
    I += [
    ("/* Joi 6.5.9 — salute659.js", rd('js', 'filo670.js') + "/* Joi 6.5.9 — salute659.js"),
    ("  let dlg = null, mondoR = null; const dom659 = nocciolo659(text, 'it'), a659 =", "  // 6.7: una domanda di seguito («e dov'è nato?») si completa con ciò di cui si parlava; un comando no\n  let dlg = null, mondoR = null; const dom659 = await JoiFilo.completa(nocciolo659(text, 'it'), 'it', activeConvId, !!(lastReasoning && lastReasoning.isJoiCommand)), a659 ="),
    ("  const dom659 = nocciolo659(text, li.lang), a659 =", "  const dom659 = respText ? nocciolo659(text, li.lang) : await JoiFilo.completa(nocciolo659(text, li.lang), li.lang, activeConvId), a659 ="),
    ("  J65P.prevedi(respText, respRegister, smKind);", "  JoiFilo.osserva(activeConvId, text, respText, 'it', !!(mondoR || lastKnowledge && lastKnowledge.kind === 'kb' && smKind === 'knowledge'));   // 6.7\n  J65P.prevedi(respText, respRegister, smKind);"),
    ("  J65P.prevedi(respText, 'naturale', 'estero');", "  JoiFilo.osserva(activeConvId, text, respText, li.lang, !!(lastKnowledge && lastKnowledge.kind === 'kb' || lastMondo670 !== lastMondo && lastMondo));   // 6.7\n  J65P.prevedi(respText, 'naturale', 'estero');"),
    ("  const tagger = mlTaggers[li.lang];\n  lastPOSResult = tagger", "  const lastMondo670 = lastMondo;   // 6.7: per sapere se la risposta è venuta dalle domande sul mondo\n  const tagger = mlTaggers[li.lang];\n  lastPOSResult = tagger"),
    ("    meta660: JoiMeta.serializza(),", "    filo670: JoiFilo.serializza(),   // 6.7: di che cosa si parlava, conversazione per conversazione\n    meta660: JoiMeta.serializza(),"),
    ("  JoiMeta.avvia(saved && saved.meta660);   // 6.6\n", "  JoiMeta.avvia(saved && saved.meta660);   // 6.6\n  JoiFilo.ripristina(saved && saved.filo670);   // 6.7\n"),
    (".then(() => JoiMeta.prepara())", ".then(() => JoiMeta.prepara()).then(() => JoiFilo.prepara())"),
    ("    ['metacognizione (6.6: MAC,", "    ['filo del discorso (6.7: domande di seguito)', JoiFilo.linea()],\n    ['metacognizione (6.6: MAC,"),
    ("<title>Joi 6.6 — ", "<title>Joi 6.7 — un Brain di 4096 neuroni che ricorda i turni di prima, e il filo del discorso; "),
    ('<script type="application/octet-stream" id="j660_esperienza"', '<script type="application/octet-stream" id="j670_filo" data-gz="1">' + base64.b64encode(open(sys.argv[3], 'rb').read()).decode() + '</script>\n<script type="application/octet-stream" id="j660_esperienza"'),
    ]
    return I
def main():
    f = open(sys.argv[1], 'rb'); h = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ); mal = []; R = []
    for a, b in tutti(sys.argv[3]):
        a, b = a.encode(), b.encode(); i = h.find(a)
        if i < 0 or h.find(a, i + 1) >= 0: mal.append(f'trovato {0 if i < 0 else "più di una"} volta: {a[:100]!r}')
        else: R.append((i, i + len(a), b))
    R.sort()
    for x, y in zip(R, R[1:]):
        if x[1] > y[0]: mal.append(f'sostituzioni sovrapposte: {x[2][:80]!r} e {y[2][:80]!r}')
    n = len(h) + sum(len(t) - (b - a) for a, b, t in R)
    if n > LIMITE: mal.append(f'troppo grande: {n}')
    if mal: print('NIENTE SCRITTO:\n - ' + '\n - '.join(mal)); return 2
    with open(sys.argv[2], 'wb') as o:
        p = 0
        for a, b, t in R + [(len(h), len(h), b'')]:
            while p < a: c = h[p:min(a, p + (8 << 20))]; o.write(c); p += len(c)
            p = b; o.write(t)
    print('scritto', sys.argv[2], n, 'byte; restano', LIMITE - n); return 0 if os.path.getsize(sys.argv[2]) == n else 3
if __name__ == '__main__': sys.exit(main())
