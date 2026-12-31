#!/usr/bin/env python3
# Joi 6.9.7: compone la scheda del corpo (corpo.html con i file che include) e, per le prove, una pagina piccola con il solo corpo. GPL-3.0.
# uso: python3 componi697.py <pagina 6.9.6 o 6.9.7> <uscita.html> [rete della previsione]
import sys, os, re, base64, gzip, mmap
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
def leggi(*p): return open(os.path.join(V, *p), encoding='utf-8').read()
def corpo():
    s = leggi('joi65', 'corpo.html')
    def metti(m):
        t = leggi(*m.group(1).split('/')); t = re.sub(r"^'use strict';\n", '', t, flags=re.M); assert '</script' not in t, m.group(1); return t
    s, n = re.subn(r'/\*@@([a-z0-9_/.]+)@@\*/', metti, s); assert n == 4, n; return s
def b64(b): return base64.b64encode(b)
def grezzo(id, b): return f'<script type="application/octet-stream" id="{id}">'.encode() + b64(b) + b'</script>\n'
def gz(id, b): return f'<script type="application/octet-stream" id="{id}" data-gz="1">'.encode() + b64(gzip.compress(b, 9, mtime=0)) + b'</script>\n'
def binario(*p): return open(os.path.join(V, *p), 'rb').read()
def nuovi(rete):      # i blocchi nuovi della 6.9.7
    return (grezzo('j697_motore_veloce_js', binario('motore_c', 'wasm', 'joi_motore_veloce.js')) + grezzo('j697_occhi_js', binario('occhi697', 'dati', 'joiocchi697.js')) + grezzo('j697_operaio_occhi', leggi('occhi697', 'js', 'operaio_occhi697.js').encode()).replace(b64(leggi('occhi697', 'js', 'operaio_occhi697.js').encode()), leggi('occhi697', 'js', 'operaio_occhi697.js').encode())
            + gz('j697_occhi_wasm', binario('occhi697', 'dati', 'joiocchi697.wasm')) + gz('j697_vista', binario('occhi697', 'dati', 'pesi697.bin')) + gz('j697_previsione', open(rete, 'rb').read()))
if __name__ == '__main__':
    P, U = sys.argv[1:3]; rete = sys.argv[3] if len(sys.argv) > 3 else os.path.join(V, 'movimento697', 'dati', 'previsione697.bin')
    with open(P, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m, open(U, 'wb') as o:
        o.write('<!doctype html><meta charset="utf-8"><title>Joi 6.9.7 — prova del solo corpo</title><style>html,body{margin:0;height:100%;background:#111}iframe{border:0;width:100%;height:100%}</style><body>\n'.encode())
        for x in re.finditer(rb'<script[^>]{0,200}id="(j65_(?:modello_cmc|parametri|ep_\d\d|episodi|pelle|tex_pelle_corpo|tex_capelli_corpo))"[^>]*>', m): o.write(m[x.start():m.find(b'</script>', x.end()) + 9] + b'\n')
        o.write(grezzo('j65_motore_js', binario('motore_c', 'wasm', 'joi_motore_pagina.js')) + b'<script type="text/plain" id="j65_worker_js">' + leggi('joi65', 'worker_motore.js').encode() + b'</script>\n' + nuovi(rete) + grezzo('j65_corpo_html', corpo().encode()))
        t = leggi('joi65', 'joi65.js'); o.write(b'<script>\n' + t[:t.index('const J65_INFO')].encode() + b"const f = document.createElement('iframe'); f.srcdoc = new TextDecoder().decode(Uint8Array.from(atob(document.getElementById('j65_corpo_html').textContent), c => c.charCodeAt(0))); document.body.appendChild(f);\n</script>\n")
    print('scritto', U, os.path.getsize(U))
