#!/usr/bin/env python3
# Joi 6.6: innesta nella pagina della 6.5.9 la metacognizione (MAC di js/mac2.js, usato com'è) e l'esperienza da cui parte. GPL-3.0.
# Uso: python3 pagina660.py <pagina 6.5.9> <uscita.html> <esperienza.bin.gz>
# La pagina passa i due miliardi di byte e il browser ne accetta 2147483647: si lavora sui byte, si scrive a pezzi e alla fine si controlla la grandezza.
import sys, os, base64, json, mmap
SEDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); rd = lambda *p: open(os.path.join(SEDE, *p), encoding='utf-8').read(); LIMITE = 2147483647
def main():
    f = open(sys.argv[1], 'rb'); h = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ); mal = []; R = []
    def rep(a, b):
        a, b = a.encode(), b.encode(); i = h.find(a)
        if i < 0 or h.find(a, i + 1) >= 0: mal.append(f'trovato {0 if i < 0 else "più di una"} volta: {a[:90]!r}')
        else: R.append((i, i + len(a), b))
    # 1. i moduli, prima di quello che cerca. mac2.js resta un file CommonJS intero: gira dentro una funzione, così i suoi nomi (mean, clamp, VERSION…) non toccano quelli della pagina
    mac = '/* Joi 6.6 — mac2.js: il file originale, senza modifiche */\nconst JoiMAC = (function () { const module = { exports: {} };\n' + rd('js', 'mac2.js') + '\nreturn module.exports; })(); globalThis.JoiMAC = JoiMAC;\n'
    rep('/* Joi 6.5.9 — cerca659.js:', mac + rd('js', 'meta660.js') + rd('js', 'parla660.js') + '/* Joi 6.5.9 — cerca659.js:')
    for k, v in json.loads(rd('strumenti', 'innesti660.json')).items():
        for a, b in v: rep(a, b)
    # 2. subito dopo la crisi e la salute: «sbagliato», «sei sicura?», «dove sbagli di più?»
    rep("  if (crisi656) { dlg = crisi656; lastDialogo = dlg; }\n", "  const meta660 = !crisi656 && !isCmd64 ? await JoiMeta.parla(text, 'it', activeConvId).catch(e => { console.warn('meta660', e); return null; }) : null;   // 6.6\n  if (crisi656) { dlg = crisi656; lastDialogo = dlg; }\n  else if (meta660) { dlg = meta660; lastDialogo = dlg; }\n")
    rep("  if (!respText) { const r654 = Joi654.inGioco()", "  if (!respText) { const m660 = await JoiMeta.parla(text, li.lang, activeConvId).catch(e => { console.warn('meta660', e); return null; }); if (m660) { lastDialogo = m660; respText = m660.testo; } }   // 6.6\n  if (!respText) { const r654 = Joi654.inGioco()")
    # 3. quale risposta è stata detta davvero: solo di quella si può dire «sbagliato»
    rep("  const f = fonte658; fonte658 = null;\n", "  const f = fonte658; fonte658 = null; JoiMeta.detta(f && testo.toLowerCase().includes(f.sentences[0].toLowerCase()) ? f : null, activeConvId);   // 6.6\n")
    # 4. si salvano solo numeri; diagnostica; titolo
    rep("    previsione65: J65P.serializza(),", "    meta660: JoiMeta.serializza(),   // 6.6: gli esiti detti da chi parla con lei (stime dei componenti, genere, giusto o sbagliato; nessuna parola)\n    previsione65: J65P.serializza(),")
    rep("  J65P.avvia(saved && saved.genome && !genomeMigrated ? saved.previsione65 : null);", "  JoiMeta.avvia(saved && saved.meta660);   // 6.6\n  J65P.avvia(saved && saved.genome && !genomeMigrated ? saved.previsione65 : null);")
    rep("    ['cercare e leggere (6.5.9:", "    ['metacognizione (6.6: MAC, nove componenti che confrontano le loro stime)', JoiMeta.linea()],\n    ['cercare e leggere (6.5.9:")
    rep(".then(() => JoiCerca.prepara('it'))", ".then(() => JoiCerca.prepara('it')).then(() => JoiMeta.prepara())")
    rep('<title>Joi 6.5.9 — ', '<title>Joi 6.6 — metacognizione: controlla quanto fidarsi di sé e impara dai propri errori; ')
    rep('<script type="application/octet-stream" id="j657_modello"', '<script type="application/octet-stream" id="j660_esperienza" data-gz="1">' + base64.b64encode(open(sys.argv[3], 'rb').read()).decode() + '</script>\n<script type="application/octet-stream" id="j657_modello"')
    R.sort()
    if any(R[i][1] > R[i + 1][0] for i in range(len(R) - 1)): mal.append('sostituzioni sovrapposte')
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
