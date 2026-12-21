#!/usr/bin/env python3
# Joi 6.5.5: la scelta della risposta addestrata su conversazioni (SFT), nelle sette lingue di Joi. GPL-3.0.
# Innesta nella pagina della 6.5.4:
#   * sft/js/sft655.js (JoiSFT) accanto agli altri moduli;
#   * i dati: modello quantizzato e banche delle risposte (it, en, es, fr, de, nl, pt) in blocchi
#     <script type="application/octet-stream" id="j655_…" data-gz="1">, letti solo quando servono;
#   * ramo italiano: dopo dialogo, mondo, conoscenza, calcoli, comandi, ragionamenti, conversazione breve e conferme,
#     se la risposta addestrata è sicura (coseno sopra la soglia tarata sulla validazione) parla lei, scegliendo fra le
#     prime sei con i moltiplicatori di Joi (personalità, valenza, feedback dell'utente); altrimenti tutto come prima;
#   * ramo delle altre lingue: per le affermazioni prima della conoscenza, per le domande dopo; sempre prima del
#     ripiego «non parlo bene questa lingua»;
#   * la diagnostica e il caricamento delle banche dopo l'avvio.
# Il calcolo è un prodotto di matrici piccolo (192 numeri per risposta): niente WebAssembly.
#
# Uso: python3 sft655.py <pagina 6.5.4> <cartella esportata> <uscita.html>
import sys, os, base64

QUI = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.join(os.path.dirname(QUI), 'sft')
LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']


def rd(p):
    return open(p, encoding='utf-8').read()


def blocco(id_, p):
    b = base64.b64encode(open(p, 'rb').read()).decode('ascii')
    return f'<script type="application/octet-stream" id="{id_}" data-gz="1">{b}</script>\n'


def main():
    if len(sys.argv) < 4:
        print('uso: sft655.py <pagina 6.5.4> <cartella esportata> <uscita.html>')
        return 1
    h = rd(sys.argv[1]); cart = sys.argv[2]
    mancanti = []

    def rep(vecchio, nuovo):
        nonlocal h
        n = h.count(vecchio)
        if n != 1:
            mancanti.append(f'trovato {n} volte invece di 1: {vecchio[:100]!r}')
            return
        h = h.replace(vecchio, nuovo)

    # 1. il modulo
    rep('function renderDiag(d) {', rd(os.path.join(SFT, 'js', 'sft655.js')) + '\nfunction renderDiag(d) {')

    # 2. la diagnostica
    rep("    ['la pragmatica (6.5.4: il modello Rational Speech Acts)', Joi654.linea()],",
        "    ['la pragmatica (6.5.4: il modello Rational Speech Acts)', Joi654.linea()],\n"
        "    ['le conversazioni (6.5.5: risposta addestrata SFT, 7 lingue)', JoiSFT.linea()],")

    # 3. ramo italiano: la risposta addestrata si prepara dopo la pausa (la prima volta carica modello e banca)
    rep("  await new Promise(r => setTimeout(r, 150 + Math.random() * 250)); // pausa cosmetica, nessuna attesa di rete\n",
        "  await new Promise(r => setTimeout(r, 150 + Math.random() * 250)); // pausa cosmetica, nessuna attesa di rete\n"
        "  // 6.5.5: la risposta addestrata su conversazioni (SFT); i moltiplicatori di Joi decidono fra le prime sei\n"
        "  let sftIt = null;\n"
        "  try {\n"
        "    await JoiSFT.banca('it');\n"
        "    const persS = currentPersonality(), gS = persS.gamma();\n"
        "    sftIt = JoiSFT.scegli('it', text, lastJoiAnswer, { escludi: [lastJoiAnswer], moltiplicatore: t => persS.moltiplicatore(t, gS)\n"
        "      * Math.max(0.05, 1 + 0.4 * (valence.get(t) || 0)) * Math.max(0.25, 1 + 0.25 * (externalFeedback.get(t) || 0)) });\n"
        "  } catch (e) { console.warn('sft655', e); }\n")

    # 4. dove prima c'erano la frase di riserva e il recupero per parole: la risposta addestrata, se sicura
    rep("  } else if (!diag.admit) {\n    smKind = 'stub';",
        "  } else if (sftIt && sftIt.fiducia) {\n"
        "    smKind = 'sft'; respRegister = 'conversazionale';\n"
        "    respText = sftIt.testo; JoiSFT.usata(sftIt);\n"
        "  } else if (!diag.admit) {\n    smKind = 'stub';")

    # 5. la risposta addestrata resta com'è (è una battuta umana intera)
    rep("  if (smKind === 'mondo' || smKind === 'dialogo') respText = kbRawText;",
        "  if (smKind === 'mondo' || smKind === 'dialogo' || smKind === 'sft') respText = kbRawText;")

    # 6. ramo delle altre lingue
    rep("  const aboutJoiX = Object.entries(ML_INTENTS)",
        "  // 6.5.5: la risposta addestrata nella lingua dell'utente; per le affermazioni prima della conoscenza\n"
        "  let sftX = null;\n"
        "  if (!respText && JoiSFT.LINGUE.includes(li.lang)) {\n"
        "    try { await JoiSFT.banca(li.lang); sftX = JoiSFT.scegli(li.lang, text, lastJoiAnswer, { escludi: [lastJoiAnswer],\n"
        "      moltiplicatore: t => Math.max(0.05, 1 + 0.4 * (valence.get(t) || 0)) * Math.max(0.25, 1 + 0.25 * (externalFeedback.get(t) || 0)) }); }\n"
        "    catch (e) { console.warn('sft655 ' + li.lang, e); }\n"
        "    if (sftX && sftX.fiducia && lastUserIntent !== 'domanda') { respText = sftX.testo; JoiSFT.usata(sftX); }\n"
        "  }\n"
        "  const aboutJoiX = Object.entries(ML_INTENTS)")
    rep("  if (!respText) respText = composeForeignReply(text, li, lastPOSResult);",
        "  if (!respText && sftX && sftX.fiducia) { respText = sftX.testo; JoiSFT.usata(sftX); }   // 6.5.5: le domande, dopo la conoscenza\n"
        "  if (!respText) respText = composeForeignReply(text, li, lastPOSResult);")

    # 7. dopo l'avvio: modello e banca italiana in anticipo, a pagina ferma
    rep("  Joi654.avvia(saved ? saved.rsa654 : null);",
        "  setTimeout(() => { JoiSFT.banca('it').catch(e => console.warn('sft655', e)); }, 5000);   // 6.5.5: modello e banca italiana\n"
        "  Joi654.avvia(saved ? saved.rsa654 : null);")

    # 8. i dati, accanto agli altri blocchi
    dati = blocco('j655_modello', os.path.join(cart, 'modello.bin.gz'))
    for L in LINGUE:
        dati += blocco('j655_banca_' + L, os.path.join(cart, f'banca_{L}.json.gz'))
    rep('<script type="application/octet-stream" id="j653_js"', dati + '<script type="application/octet-stream" id="j653_js"')

    if mancanti:
        print('NIENTE SCRITTO. Ancoraggi mancanti o doppi:')
        for m in mancanti: print('  -', m)
        return 2
    open(sys.argv[3], 'w', encoding='utf-8').write(h)
    print('scritto', sys.argv[3], len(h.encode()), 'byte')
    return 0


if __name__ == '__main__':
    sys.exit(main())
