# Fase 6.5.7 — esportazione per la pagina: modello, tavole dei concetti, banche e vettori. Pesi della ricerca e soglie tarati SOLO sulla validazione (taratura.json).
# Uso: python3 esporta_sapere.py <modello.npz> <cartella>
import os, sys, json, gzip, struct, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import dati_sapere as S, addestra_sapere as A
def scrivi(p, b): open(p, 'wb').write(gzip.compress(b, 9, mtime=0))
def j(o): return json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()
def lingua(a):
    L, mod, cart = a; import pickle
    m = A.Modello.carica(mod); con = bool(m.meta['args']['concetti']); P = pickle.load(open(os.path.join(S.V, f'pronti_{L}.pkl'), 'rb'))['M']; V = m.a(P['Aa'] if con else P['Aa'][:2])
    scrivi(os.path.join(cart, f'vettori_{L}.bin.gz'), np.clip(np.round(V * 127), -127, 127).astype(np.int8).tobytes())
    scrivi(os.path.join(cart, f'parole_{L}.json.gz'), gzip.open(os.path.join(S.V, f'parole_{L}.json.gz')).read())
    B = S.banca(L); scrivi(os.path.join(cart, f'banca_{L}.json.gz'), j({'a': [[b['t'], b['d'], b['f']] for b in B]}))
    scrivi(os.path.join(cart, f'concetti_{L}.json.gz'), j({'vuote': sorted(S.vuote(L)), 'vuoteC': sorted(S.vuote_domanda(L)), 't': S.tavola(L)})); return L, len(B), {n: os.path.getsize(os.path.join(cart, f'{n}_{L}.{e}.gz')) for n, e in (('vettori', 'bin'), ('banca', 'json'), ('concetti', 'json'))}
def main():
    mod, cart = sys.argv[1:3]; os.makedirs(cart, exist_ok=True); m = A.Modello.carica(mod); t = json.load(open(os.path.join(os.environ.get('JOI_RIS') or os.path.join(QUI, '..', 'risultati'), 'taratura.json')))
    sc = np.maximum(np.abs(m.E).max(1), 1e-9) / 127; E = np.clip(np.round(m.E / sc[:, None]), -127, 127).astype(np.int8)
    meta = {'d': m.E.shape[1], 'k': 192, 'concetti': bool(m.meta['args']['concetti']), 'pesi': t['pesi'], 'soglie': t['soglie']}; G = np.load(os.path.join(S.V, 'cancello.npz')); meta['cancello'] = {k: float(G[k]) for k in ('sc', 'b', 's')}; h = json.dumps(meta).encode(); b = struct.pack('<I', len(h)) + h; b += b'\0' * (-len(b) % 4)
    for x in (E, sc.astype('<f4'), *(m.W[n].astype('<f4') for n in ('Wq', 'Wk', 'Wl', 'Wkl'))): b += x.tobytes()
    b += G['W'].tobytes(); scrivi(os.path.join(cart, 'modello.bin.gz'), b)
    with mp.get_context('fork').Pool(3) as p: r = p.map(lingua, [(L, mod, cart) for L in S.LINGUE], chunksize=1)
    print(r); print('totale MB', sum(os.path.getsize(os.path.join(cart, f)) for f in os.listdir(cart)) / 1e6)
if __name__ == '__main__': main()
