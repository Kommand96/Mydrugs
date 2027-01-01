# Joi 6.5.2, parte 1: la vista compressa dello stato del Brain per il sé predittore (GPL-3.0).
# Sostituisce nella pagina il blocco J65P (joi65/previsione65.js della 6.5.1) con quello attuale di joi65/previsione65.js.
# Uso: python3 se652.py pagina_6_5_1.html previsione65_6_5_1.js previsione65.js uscita.html
import sys
# Aggiorna anche titolo, intestazione e commento di licenza (6.5.1 -> 6.5.2).
pag, vecchio, nuovo, out = sys.argv[1:5]
t = open(pag, encoding='utf-8').read()
corpo = lambda f: (lambda s: s[s.index('const J65P'):].rstrip())(open(f, encoding='utf-8').read())
a, b = corpo(vecchio), corpo(nuovo)
if t.count(a) != 1: raise SystemExit('blocco J65P della 6.5.1 non trovato una sola volta')
t = t.replace(a, b)
def sost(t, x, y):
    if t.count(x) != 1: raise SystemExit('testo non trovato una sola volta: ' + x[:60])
    return t.replace(x, y)
# versione
t = sost(t, "<title>Joi 6.5.1 — il Brain a 512 neuroni; il corpo:", "<title>Joi 6.5.2 — il Brain a 512 neuroni, il sé con la vista compressa; il corpo:")
t = sost(t, "<h1>🧬 Joi 6.5.1</h1>", "<h1>🧬 Joi 6.5.2</h1>")
t = sost(t, " * - Nessuno script, font o risorsa e' caricato da reti esterne: il file e' autonomo.",
         " * - Joi 6.5.2: il se' predittore legge lo stato del Brain attraverso una proiezione casuale fissa a 8 dimensioni invece\n"
         " *   che per intero (512): meno rumore, previsione dell'esito migliore anche della 6.5 (validazione cieca).\n"
         " * - Nessuno script, font o risorsa e' caricato da reti esterne: il file e' autonomo.")
open(out, 'w', encoding='utf-8').write(t)
print('scritto', out)
