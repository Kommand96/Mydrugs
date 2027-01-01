#!/usr/bin/env python3
# Joi 6.9.8: dalla pagina della 6.9.6 con tutte le modifiche della 6.9.7, più il suolo di ogni forma e il rialzarsi. Il resto della pagina non cambia. GPL-3.0.
# Uso: python3 pagina698.py <pagina 6.9.6> <uscita.html>      La pagina 6.9.6 si legge soltanto.
import sys, os
QUI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(QUI, '..', '..', 'movimento697', 'strumenti'); sys.path.insert(0, S)
p = os.path.join(S, 'pagina697.py'); t = open(p, encoding='utf-8').read()
def cambia(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
cambia("'<h1>🧬 Joi 6.9.7</h1>'", "'<h1>🧬 Joi 6.9.8</h1>'")
cambia("'Joi 6.9.7 — si muove da sola e vede; '", "'Joi 6.9.8 — si muove da sola, vede, sta su ogni terreno e si rialza; '")
cambia("${v.cadute} cadute${v.ultimo", "${v.cadute} cadute, ${v.rialzate || 0} volte si è rialzata da sola${v.ultimo")
exec(compile(t, p, 'exec'), {'__name__': '__main__', '__file__': p})
