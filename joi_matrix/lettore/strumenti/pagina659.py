#!/usr/bin/env python3
# Joi 6.5.9: innesta nella pagina della 6.5.8 le correzioni e i moduli nuovi. GPL-3.0.  Uso: python3 pagina659.py <pagina 6.5.8> <uscita.html> [--solo-correzioni]
import sys, os, re
SEDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); rd = lambda p: open(p, encoding='utf-8').read()
def main():
    h = rd(sys.argv[1]); mal = []
    def rep(a, b):
        nonlocal h
        n = h.count(a)
        if n != 1: mal.append(f'trovato {n} volte: {a[:90]!r}')
        else: h = h.replace(a, b)
    # 1. domande aperte che cominciano con una preposizione: mai da sì o no
    rep("/* Joi 6.4 — mondo64.js:", rd(os.path.join(SEDE, 'js', 'domande659.js')) + "/* Joi 6.4 — mondo64.js:")
    for a, b in (('const sn = this.analizzaSN(t);', 'const sn = apertaConPrep659(t) ? null : this.analizzaSN(t);'), ('const sn = EN.analizzaSN.call(this, t);', 'const sn = apertaConPrep659(t) ? null : EN.analizzaSN.call(this, t);'),
                 ('const sn = R.analizzaSN.call(this, t);', 'const sn = apertaConPrep659(t) ? null : R.analizzaSN.call(this, t);'), ('const sn = R.analizzaSN.call(this, lo, og);', 'const sn = apertaConPrep659(lo) ? null : R.analizzaSN.call(this, lo, og);')): rep(a, b)
    # 2. la fonte si mostrava solo se la risposta era identica: in italiano la prima lettera diventa maiuscola («Ferro») e il collegamento spariva
    rep('if (f && testo.includes(f.sentences[0])) {', 'if (f && testo.toLowerCase().includes(f.sentences[0].toLowerCase())) {')
    if mal: print('NIENTE SCRITTO:\n - ' + '\n - '.join(mal)); return 2
    open(sys.argv[2], 'w', encoding='utf-8').write(h); print('scritto', sys.argv[2], len(h.encode()), 'byte'); return 0
sys.exit(main())
