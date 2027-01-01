#!/usr/bin/env python3
# Joi 6.5.3 — mette le risorse del corpo (resources/ e io/) in un solo file JS. GPL-3.0.
#
# La pagina di Joi e' un unico HTML: non puo' leggere una cartella. Il runtime di OpenModelica
# pero' apre davvero dei file (JoiCorpo_init.bin, i jacobiani, JoiCorpo_info.json, io/input.txt),
# quindi vanno scritti nel MEMFS di Emscripten prima di creare l'FMU.
#
# JoiCorpo_info.json pesa 53 MB e NON si puo' togliere: senza, il modulo va in «memory access out
# of bounds» appena parte. Compresso pero' scende a 2,9 MB, e il resto a 0,6 MB.
#
# Formato: [uint32 LE lunghezza dell'indice][indice JSON][byte dei file di seguito], il tutto
# compresso con gzip e messo in base64. Lo apre `installaRisorse` in js/corpo.js.
import sys, os, json, gzip, base64

def raccogli(radice, prefisso, salta=()):
    v = []
    for nome in sorted(os.listdir(radice)):
        p = os.path.join(radice, nome)
        if os.path.isdir(p) or nome in salta:
            continue
        v.append((prefisso + '/' + nome, open(p, 'rb').read()))
    return v

def main():
    if len(sys.argv) < 3:
        print('uso: impacchetta_risorse.py <cartella del corpo> <uscita.js>'); return 1
    corpo, uscita = sys.argv[1], sys.argv[2]
    file = (raccogli(os.path.join(corpo, '556.fmutmp/resources'), '/risorse')
            + raccogli(os.path.join(corpo, 'io'), '/io', salta=('default_conversion.xlsx',)))
    indice = [{'n': n, 'l': len(b)} for n, b in file]
    testa = json.dumps(indice, separators=(',', ':')).encode()
    grezzo = len(testa).to_bytes(4, 'little') + testa + b''.join(b for _, b in file)
    compresso = gzip.compress(grezzo, 9)
    b64 = base64.b64encode(compresso).decode()
    with open(uscita, 'w') as f:
        f.write('// Joi 6.5.3 — risorse del corpo Physiomodel, gzip+base64. Generato, non modificare. GPL-3.0.\n')
        f.write('(function(g){g.JoiRisorseCorpo="')
        for i in range(0, len(b64), 120):
            f.write(b64[i:i + 120])
        f.write('";})(typeof self!=="undefined"?self:globalThis);\n')
    print(f'{len(file)} file, {len(grezzo)/1e6:.1f} MB -> {len(compresso)/1e6:.2f} MB compressi '
          f'-> {os.path.getsize(uscita)/1e6:.2f} MB di JS')
    return 0

sys.exit(main())
