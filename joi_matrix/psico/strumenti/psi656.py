#!/usr/bin/env python3
# Joi 6.5.6: l'ambito psicologico (ascolto in sette lingue) e le risposte alle crisi. GPL-3.0.
# Innesta nella pagina della 6.5.5: js/crisi656.js, js/apri656.js, js/psi656.js, i dati j656_* e i punti d'ingresso nei due rami
# (italiano e altre lingue). Ordine: crisi prima di tutto; ascolto dopo il gioco/corpo/dialogo, ma al posto della frase
# d'empatia fissa della 6.4 e prima di mondo, conoscenza e conversazione della 6.5.5.
# Uso: python3 psi656.py <pagina 6.5.5> <cartella esportata> <uscita.html>
import sys, os, base64, gzip, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from informale import maiuscole
SEDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
rd = lambda p: open(p, encoding='utf-8').read()
def blocco(i, p): return f'<script type="application/octet-stream" id="{i}" data-gz="1">{base64.b64encode(open(p, "rb").read()).decode()}</script>\n'

def main():
    h, cart, usc = rd(sys.argv[1]), sys.argv[2], sys.argv[3]; mal = []
    def rep(a, b):
        nonlocal h
        n = h.count(a)
        if n != 1: mal.append(f'trovato {n} volte: {a[:90]!r}')
        else: h = h.replace(a, b)
    # 1. moduli e ciò che serve di JoiSFT
    rep("  root.JoiSFT = { LINGUE,", "  root.JoiSFT = { Hvec, blocco, LINGUE,")
    rep('function renderDiag(d) {', rd(os.path.join(SEDE, 'js', 'crisi656.js')) + rd(os.path.join(SEDE, 'js', 'apri656.js')) + rd(os.path.join(SEDE, 'js', 'psi656.js')) + '''
// 6.5.6: la voce di Joi (personalità, valenza, feedback) pesa anche le risposte d'ascolto
function psi656Molt(it) { const p = it ? currentPersonality() : null, g = p ? p.gamma() : 0;
  return t => (p ? p.moltiplicatore(t, g) : 1) * Math.max(0.05, 1 + 0.4 * (valence.get(t) || 0)) * Math.max(0.25, 1 + 0.25 * (externalFeedback.get(t) || 0)); }
function renderDiag(d) {''')
    rep("    ['le conversazioni (6.5.5: risposta addestrata SFT, 7 lingue)', JoiSFT.linea()],",
        "    ['le conversazioni (6.5.5: risposta addestrata SFT, 7 lingue)', JoiSFT.linea()],\n    ['ascolto (6.5.6: ambito psicologico e crisi, 7 lingue)', JoiPsi.linea()],")
    # 2. ramo italiano
    rep("  let dlg = null, mondoR = null;\n", "  let dlg = null, mondoR = null;\n  const crisi656 = JoiPsi.crisi(text, 'it', activeConvId);   // 6.5.6: prima di tutto, anche dei comandi\n")
    rep("  if (!isCmd64) {\n    try { dlg = Joi654.rispondi(text)", "  if (crisi656) { dlg = crisi656; lastDialogo = dlg; }\n  else if (!isCmd64) {\n    try { dlg = Joi654.rispondi(text)")
    rep("    lastDialogo = dlg;\n    if (dlg && dlg.feedbackPrecedente", "    if (!dlg || dlg.atto === 'empatia') {   // 6.5.6: ascolto al posto della frase fissa\n      try { const a656 = await JoiPsi.ascolta(text, 'it', activeConvId, { moltiplicatore: psi656Molt(true), emozione: !!dlg }); if (a656) dlg = a656; } catch (e) { console.warn('psi656', e); }\n    }\n    lastDialogo = dlg;\n    if (dlg && dlg.feedbackPrecedente")
    # 3. altre lingue
    rep("  { const r654 = Joi654.inGioco()", "  { const c656 = JoiPsi.crisi(text, li.lang, activeConvId); if (c656) { lastDialogo = c656; respText = c656.testo; } }   // 6.5.6: prima di tutto\n  if (!respText) { const r654 = Joi654.inGioco()")
    rep("seme: brain.t | 0 });\n      if (dlg) {\n        lastDialogo = dlg;", "seme: brain.t | 0 });\n      const a656 = !dlg || dlg.atto === 'empatia' ? await JoiPsi.ascolta(text, li.lang, activeConvId, { moltiplicatore: psi656Molt(false), emozione: !!dlg }).catch(e => { console.warn('psi656', e); return null; }) : null;   // 6.5.6\n      if (a656) { lastDialogo = a656; respText = a656.testo; }\n      else if (dlg) {\n        lastDialogo = dlg;")
    # 4. banca italiana in anticipo, dopo quella della 6.5.5
    rep("JoiSFT.banca('it').catch(e => console.warn('sft655', e)); }, 3000);", "JoiSFT.banca('it').then(() => JoiPsi.banca('it')).catch(e => console.warn('sft655/psi656', e)); }, 3000);")
    # le banche della 6.5.5 con maiuscole accentate perse («⁇ s vezes»): si corregge il testo, i vettori restano quelli
    for L in LINGUE:
        m = re.search(r'(<script type="application/octet-stream" id="j655_banca_' + L + r'"[^>]*>)([^<]*)(</script>)', h)
        if not m: mal.append('banca 6.5.5 assente: ' + L); continue
        t = gzip.decompress(base64.b64decode(m.group(2))).decode()
        if '\u2047' not in t: continue
        cont = [0]
        def giro(o):
            if isinstance(o, str): cont[0] += '\u2047' in o; return maiuscole(o)
            if isinstance(o, list): return [giro(x) for x in o]
            if isinstance(o, dict): return {k: giro(v) for k, v in o.items()}
            return o
        n = json.dumps(giro(json.loads(t)), ensure_ascii=False, separators=(',', ':'))
        h = h[:m.start(2)] + base64.b64encode(gzip.compress(n.encode(), 9, mtime=0)).decode() + h[m.end(2):]; print('banca 6.5.5', L, 'risposte corrette', cont[0])
    # 5. dati
    dati = blocco('j656_modello', os.path.join(cart, 'modello.bin.gz'))
    for L in LINGUE: dati += blocco('j656_banca_' + L, os.path.join(cart, f'banca_{L}.json.gz')) + blocco('j656_vett_' + L, os.path.join(cart, f'vettori_{L}.bin.gz'))
    rep('<script type="application/octet-stream" id="j655_modello"', dati + '<script type="application/octet-stream" id="j655_modello"')
    if mal: print('NIENTE SCRITTO:\n - ' + '\n - '.join(mal)); return 2
    open(usc, 'w', encoding='utf-8').write(h); print('scritto', usc, len(h.encode()), 'byte'); return 0
sys.exit(main())
