# estrae da una pagina 6.6 il codice del Brain e vi applica gli innesti della 6.7: python3 brano670.py pagina_6.6.html uscita.js. GPL-3.0.
import mmap, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from innesti_brain670 import innesti, INGRESSO
f = open(sys.argv[1], 'rb'); h = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
a = h.find('\n// core.js — porting compatto'.encode()); b = h.find('\n// ---- generatore linguistico locale'.encode(), a); i = h.find(b'\nfunction textEmbed(', b); j = h.find(b'\n}\n', i) + 2
t = (h[a:b] + b'\n' + h[i:j]).decode(); open(sys.argv[2] + '.66', 'w').write(t)
for x, y in innesti() + INGRESSO:
    if t.count(x) != 1: sys.exit(f'{t.count(x)} volte: {x[:80]!r}')
    t = t.replace(x, y)
open(sys.argv[2], 'w').write(t); print('scritto', sys.argv[2], len(t))
