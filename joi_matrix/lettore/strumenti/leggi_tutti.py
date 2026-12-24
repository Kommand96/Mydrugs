# Fa leggere al lettore (pesi interi, in blocco) i brani scelti da prove/brani_val.js: le stesse campate che darebbe js/risposta659.js. GPL-3.0.
# Uso: python3 leggi_tutti.py <lettore.pt | -> <brani.jsonl[,altri]> <uscita.jsonl> [quante domande] [quanti brani per domanda] [letti.jsonl di un lettore più piccolo: si rileggono solo i suoi brani migliori]
#      JOI_BASE=…/base768 per il lettore grande; «-» = pesi di partenza, senza addestramento nostro (il punteggio del brano è allora «nessuna risposta» di SQuAD 2)
#      <lettore.bin> (uscita di esporta_modelli.py): legge il motore a 8 bit della pagina, compilato in nativo: più lento ma identico a ciò che la pagina calcola
import os, sys, json, time, torch
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', 'motore')]
from addestra_lettore import Lettore, Dati, tok, nuovo
LUNGA, PER, TOP = 18, 4, 12
def campate(s, e, o, n):
    s, e = s[o:o + n], e[o:o + n]; k = min(TOP, n); vs, fs = s.topk(k); ve, fe = e.topk(k); z = [(float(vs[i] + ve[j]), int(fs[i]), int(fe[j])) for i in range(k) for j in range(k) if fs[i] <= fe[j] < fs[i] + LUNGA]; z.sort(key=lambda x: -x[0]); return z[:PER]
if __name__ == '__main__':
    ba = os.environ.get('JOI_BASE'); zero = sys.argv[1] == '-'; otto = sys.argv[1].endswith('.bin')
    if otto: import mini; m = mini.Mini(sys.argv[1], int(os.environ.get('JOI_FILI', 4)))
    else: m = nuovo(ba) if zero else Lettore(ba) if ba else Lettore(); zero or m.load_state_dict(torch.load(sys.argv[1], weights_only=True)); m.eval()
    PR = {(x['id'], x['L']): x['c'] for x in map(json.loads, open(sys.argv[6]))} if len(sys.argv) > 6 else None; torch.set_num_threads(int(os.environ.get('JOI_FILI', 4))); T = tok(); n = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9; mb = int(sys.argv[5]) if len(sys.argv) > 5 else 99; F = [open(f) for f in sys.argv[2].split(',')]; gia = {(x['id'], x['L']) for x in map(json.loads, open(sys.argv[3]))} if os.path.exists(sys.argv[3]) else set(); o = open(sys.argv[3], 'a');      # si riprende da dove si era arrivati
    t0 = time.time(); D = Dati(T); fatti = nb = 0
    def righe():
        while F:
            for f in list(F):
                l = f.readline()
                if l: yield l
                else: F.remove(f)
    def blocco(R):
        global nb
        X = [];
        for i, r in enumerate(R):
            ns = sum(p['k'] for p in r['pp']); r['c'] = []
            if PR is None: J = range(min(mb, len(r['pp'])))
            else:
                me = {}
                for c in PR[r['d']['id'], r['d']['L']]: me[c[2]] = max(me.get(c[2], -1e9), c[0] + c[1])
                J = sorted(me, key=lambda j: -me[j])[:mb]
            for j in J:
                p = r['pp'][j]
                q = r['q']; x = D.codifica(q, p['t'], p['b'], []); X.append((len(x[0]), i, j, x[0], x[1], x[2]))
        X.sort(key=lambda x: x[0]); nb += len(X)
        for a in range(0, len(X), 32):
            Y = X[a:a + 32]; L = Y[-1][0]; ids = torch.ones(len(Y), L, dtype=torch.long); ma = torch.zeros(len(Y), L, dtype=torch.long)
            if otto:
                Z = [torch.from_numpy(z) for z in m.tanti([y[3] for y in Y])]; s, e = ([z[:, k] for z in Z] for k in (0, 1)); h = torch.stack([z[0, 2] for z in Z])
            else:
                for u, y in enumerate(Y): ids[u, :y[0]] = torch.tensor(y[3]); ma[u, :y[0]] = 1
                with torch.no_grad(), torch.autocast('cpu', torch.bfloat16): s, e, h = m(ids, ma, torch.zeros_like(ids))
            s, e, h = (s, e, h) if otto else (s.float(), e.float(), h.float()); h = -(s[:, 0] + e[:, 0]) if zero else h
            for u, (_, i, j, _, oo, k) in enumerate(Y):
                if k:
                    b = R[i]['pp'][j]['b']; of = T.encode(b, add_special_tokens=False).offsets
                    for v, x, z in campate(s[u], e[u], oo, k): R[i]['c'].append([round(v, 3), round(float(h[u]), 3), j, of[x][0], of[z][1]])
        for r in R: o.write(json.dumps({'id': r['d']['id'], 'L': r['d']['L'], 'c': r['c']}) + '\n')
    B = []
    for l in righe():
        r = json.loads(l)
        if (r['d']['id'], r['d']['L']) in gia: continue
        B.append(r); fatti += 1
        if len(B) == 24: blocco(B); B = []; (fatti % 240 == 0) and print(fatti, round(nb / (time.time() - t0), 1), 'brani/s', flush=True)
        if fatti >= n: break
    if B: blocco(B)
    print('fine', fatti, nb, round(time.time() - t0), 's')
