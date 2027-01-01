#!/usr/bin/env python3
# Joi 6.9.1: nella pagina della 6.9 mette il modulo dell'insieme e quello delle riprese nuovi, con le due letture addestrate (cenni; «resta nell'ascolto?»). Il resto della pagina non cambia. GPL-3.0.
# Uso: python3 pagina691.py <pagina 6.9> <uscita.html>      La pagina 6.9 si legge soltanto. Si lavora sui byte: il browser ne accetta 2147483647.
import sys, os, base64, mmap
QUI = os.path.dirname(os.path.abspath(__file__)); LIMITE = 2147483647
sys.path.insert(0, os.path.join(QUI, '..', '..', 'insieme69', 'strumenti')); from innesti_brain690 import rd
nuovo = lambda *p: open(os.path.join(QUI, '..', *p), encoding='utf8').read()
b64 = base64.b64encode(open(os.path.join(QUI, '..', 'dati', 'letture691.bin'), 'rb').read()).decode()
def tutti():
    return [(rd('insieme690.js'), nuovo('js', 'insieme691.js')), (rd('riprese690.js'), nuovo('js', 'riprese691.js')),
    ("/* 6.9: l'insieme legge la frase prima del Brain;", "JoiInsieme.usaPesi691(Uint8Array.from(atob('" + b64 + "'), c => c.charCodeAt(0)));\n/* 6.9: l'insieme legge la frase prima del Brain;"),
    ("<title>Joi 6.9 — ", "<title>Joi 6.9.1 — un «sì, posso provarci» non fa più cadere l’ascolto; "), ("<h1>🧬 Joi 6.9</h1>", "<h1>🧬 Joi 6.9.1</h1>")]
if __name__ == '__main__':
    A, B = sys.argv[1:3]; assert os.path.abspath(A) != os.path.abspath(B)
    with open(A, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        P = []
        for a, b in tutti():
            x = a.encode(); i = m.find(x); assert i >= 0, ('manca', a[:90]); assert m.find(x, i + 1) < 0, ('due volte', a[:90]); P.append((i, i + len(x), b.encode()))
        P.sort(); fine = len(m) + sum(len(b) - (j - i) for i, j, b in P); assert fine <= LIMITE, fine
        with open(B, 'wb') as o:
            q = 0
            for i, j, b in P:
                while q < i: n = min(i - q, 1 << 26); o.write(m[q:q + n]); q += n
                o.write(b); q = j
            while q < len(m): n = min(len(m) - q, 1 << 26); o.write(m[q:q + n]); q += n
    print('scritto', B, os.path.getsize(B), 'byte; restano', LIMITE - os.path.getsize(B))
