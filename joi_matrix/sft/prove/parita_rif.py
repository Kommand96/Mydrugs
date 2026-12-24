# Riferimento Python per la prova di parità: stessi pesi quantizzati della pagina.
# Uso: python3 parita_rif.py <cartella esportata> <lingue> <uscita.json>
import sys, os, json, gzip, struct, random
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'strumenti'))
import caratteristiche as C, addestra as A

def carica(p):
    b = gzip.open(p).read()
    lh = struct.unpack('<I', b[:4])[0]; meta = json.loads(b[4:4 + lh]); o = (4 + lh + 3) & ~3
    d, k = meta['d'], meta['k']; D = C.D
    q = np.frombuffer(b, np.int8, D * d, o).reshape(D, d); o += D * d
    f = lambda n: np.frombuffer(b, '<f4', n, o)
    sc = f(D); o += 4 * D
    W = []
    for _ in range(3): W.append(f(d * k).reshape(d, k)); o += 4 * d * k
    return meta, q.astype(np.float32) * sc[:, None], W

def main():
    cart, lingue, out = sys.argv[1], sys.argv[2].split(','), sys.argv[3]
    meta, E, (Wu, Wp, Wr) = carica(os.path.join(cart, 'modello.bin.gz'))
    rnd = random.Random(7); casi = []
    strani = ["Ciao! Com'è andata? 😘😘", "Straße ÄÖÜ naïve café", "I’m fine… really?!", "", "   ", "😂😂😂", "1,5 km — ok", "l'été à Paris", "não sei, coração"]
    for L in lingue:
        dati = A.coppie([L], parti=('val',))[L]
        sel = rnd.sample(dati, min(300, len(dati)))
        banca = json.loads(gzip.open(os.path.join(cart, f'banca_{L}.json.gz')).read())
        vb = gzip.open(os.path.join(cart, f'vettori_{L}.bin.gz')).read()
        N, k = struct.unpack('<II', vb[:8]); rs = np.frombuffer(vb, '<f4', N, 8); rq = np.frombuffer(vb, np.int8, N * k, 8 + 4 * N).reshape(N, k)
        Rb = rq.astype(np.float32) * rs[:, None]                     # gli stessi vettori int8 della pagina
        Rf = C.matrice(banca['testi'][:300]) @ E @ Wr; Rf /= np.maximum(np.linalg.norm(Rf, axis=1, keepdims=True), 1e-6)
        rif_r = {'L': L, 'r': [[round(float(v), 6) for v in row] for row in Rf[:300:30]], 'idx': list(range(0, 300, 30))}
        for x in sel + [{'u': s, 'p': strani[(i + 1) % len(strani)]} for i, s in enumerate(strani)]:
            c = C.matrice([x['u']]) @ E @ Wu + C.matrice([x['p']]) @ E @ Wp
            c = c / max(np.linalg.norm(c), 1e-6)
            s = (Rb @ c.T).ravel(); o = np.argsort(-s, kind='stable')[:5]
            g = meta.get('cancello') or {}
            pg = None
            if g.get('tipo') == 'rete':
                h = np.maximum(c.ravel() @ np.array(g['W1']) + np.array(g['b1']), 0)
                pg = float(1 / (1 + np.exp(-(h @ np.array(g['w2']) + g['b2']))))
            casi.append({'L': L, 'pg': pg, 'rif_r': rif_r, 'u': x['u'], 'p': x['p'], 'feat': sorted(C.caratteristiche(x['u'])), 'c': [round(float(v), 6) for v in c.ravel()],
                         'top': [int(i) for i in o], 'cos': [float(s[i]) for i in o]})
    json.dump(casi, open(out, 'w'), ensure_ascii=False)
    print(len(casi), 'casi')

if __name__ == '__main__':
    main()
