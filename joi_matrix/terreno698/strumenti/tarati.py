# tarati.py <tarata_intera.json> <uscita.h> [joi_alzata.cpp: solo le manopole che esistono]: i valori trovati dalla ricerca diventano una tabella del codice (arrotondati come nelle prove). GPL-3.0.
import json, re, sys
r = json.load(open(sys.argv[1])); o = ['// Joi 6.9.8 — i valori del rialzarsi trovati dalla ricerca (taraA.py … taraD.py), scritti da tarati.py. GPL-3.0. Non si modificano a mano.', 'static const struct { const char* n; double v; } TARATI[] = {']
nomi = set(re.findall(r'PROVA_\((\w+),', open(sys.argv[3]).read())) if len(sys.argv) > 3 else None; v = sorted((k, x) for k, x in r['par'].items() if nomi is None or k in nomi or re.sub(r'_\d$', '', k) in nomi); riga = ''
for k, x in v:
    riga += '{"%s", %s}, ' % (k, repr(float('%.4f' % x)))
    if len(riga) > 170: o.append('  ' + riga.rstrip()); riga = ''
if riga: o.append('  ' + riga.rstrip())
o.append('};'); D = [[float('%.3f' % z) for z in list(q) + [0] * (10 - len(q))] for q in r['dp']]
o.append('// correzioni delle pose: bacino x y z (gradi), baricentro x y z (cm), gamba che va avanti: anca (flessione, adduzione), ginocchio, caviglia (gradi)')
o.append('static double CORR[32][10] = {'); o += ['  {' + ', '.join(repr(z) for z in q) + '},' for q in D]; o.append('};'); open(sys.argv[2], 'w').write('\n'.join(o) + '\n'); print(len(v), 'valori,', len(D), 'pose')
