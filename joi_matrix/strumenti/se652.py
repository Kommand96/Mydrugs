# Joi 6.5.2, parte 1: la vista compressa dello stato del Brain per il sé predittore (GPL-3.0).
# Sostituisce nella pagina il blocco J65P (joi65/previsione65.js della 6.5.1) con quello attuale di joi65/previsione65.js.
# Uso: python3 se652.py pagina_6_5_1.html previsione65_6_5_1.js previsione65.js uscita.html
import sys
pag, vecchio, nuovo, out = sys.argv[1:5]
t = open(pag, encoding='utf-8').read()
corpo = lambda f: (lambda s: s[s.index('const J65P'):].rstrip())(open(f, encoding='utf-8').read())
a, b = corpo(vecchio), corpo(nuovo)
if t.count(a) != 1: raise SystemExit('blocco J65P della 6.5.1 non trovato una sola volta')
t = t.replace(a, b)
open(out, 'w', encoding='utf-8').write(t)
print('scritto', out)
