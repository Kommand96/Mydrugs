#!/usr/bin/env python3
"""Joi — divide la pagina in parti sotto i 400 MiB e scrive la pagina che le riunisce. GPL-3.0.
Uso: python3 consegna.py <pagina.html> <cartella> <nome breve, es. Joi_6_5_9> <titolo, es. «Joi 6.5.9»>
Le parti, una dopo l'altra, sono un normale archivio zip (7-Zip e simili aprono la .001; `cat nome.zip.0* > nome.zip` altrove)."""
import sys, os, struct, zlib, json, hashlib
pagina, cartella, nome, titolo = sys.argv[1:]; PARTE = 390 * 1024 * 1024; file = os.path.basename(pagina); fb = file.encode(); os.makedirs(cartella, exist_ok=True)
class Parti:
    def __init__(s): s.i = 0; s.f = None; s.n = 0; s.tot = 0
    def write(s, b):
        b = memoryview(b)
        while len(b):
            if s.f is None or s.n == PARTE:
                if s.f: s.f.close()
                s.i += 1; s.f = open(os.path.join(cartella, f'{nome}.zip.{s.i:03d}'), 'wb'); s.n = 0
            k = min(len(b), PARTE - s.n); s.f.write(b[:k]); s.n += k; s.tot += k; b = b[k:]
testa = lambda crc, nz, n: struct.pack('<IHHHHHIIIHH', 0x04034b50, 20, 0x800, 8, 0, 0x5D98, crc, nz, n, len(fb), 0) + fb
P = Parti(); P.write(testa(0, 0, 0)); c = zlib.compressobj(6, zlib.DEFLATED, -15); crc = n = 0; h = hashlib.sha256(); da = P.tot
with open(pagina, 'rb') as f:
    while b := f.read(1 << 22): crc = zlib.crc32(b, crc); n += len(b); h.update(b); P.write(c.compress(b))
P.write(c.flush()); nz = P.tot - da; assert max(n, P.tot) < 2**32; cd = P.tot
P.write(struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, 20, 20, 0x800, 8, 0, 0x5D98, crc, nz, n, len(fb), 0, 0, 0, 0, 0, 0) + fb); P.write(struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, 1, 1, P.tot - cd, cd, 0)); P.f.close()
with open(os.path.join(cartella, f'{nome}.zip.001'), 'r+b') as f: f.write(testa(crc, nz, n))
pesi = [os.path.getsize(os.path.join(cartella, f'{nome}.zip.{i + 1:03d}')) for i in range(P.i)]
m = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'riunisci.html'), encoding='utf-8').read()
for a, b in (('@TITOLO@', titolo), ('@NOME@', nome), ('@PESI@', json.dumps(pesi)), ('@FILE@', file), ('@QUANTE@', str(P.i)), ('@GB@', f'{n / 1e9:.2f}'.replace('.', ','))): m = m.replace(a, b)
open(os.path.join(cartella, f'{nome}_riunisci.html'), 'w', encoding='utf-8').write(m); print(json.dumps(dict(byte=n, sha256=h.hexdigest(), crc=crc, zip=P.tot, parti=pesi), indent=1))
