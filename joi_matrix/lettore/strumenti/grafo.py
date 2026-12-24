# Il grafo compatto dei fatti: vettori numpy al posto di milioni di oggetti. GPL-3.0.
# Uso: python3 grafo.py  (da v659/fatti/*.jsonl.gz)  -> v659/grafo.npz, v659/grafo_testi.pkl
# Per ogni fatto: soggetto, relazione, genere del valore (0 entità, 1 quantità, 2 data, 3 testo), valore, anno d'inizio, anno di fine, nota (ruolo, opera, ordine)
import os, sys, re, json, gzip, glob, pickle, collections, multiprocessing as mp
import numpy as np
V = os.environ.get('JOI_V659', '/home/user/v659')
ATT = set('P35 P6 P169 P488 P36 P38 P1308 P17 P37 P159 P127 P131 P30 P85 P286'.split())     # se c'è un valore senza data di fine, vince quello (gli altri restano solo per P6 P35 P169 P286 P488)
STORIA = {'P6', 'P35', 'P169', 'P286', 'P488'}
UNO = set('P2046 P2044 P2048 P2043 P4511 P2225 P569 P570 P571 P585 P582 P2101 P2102 P2054 P2067 P2052 P2250 P3063 P2076 P2146 P2120 P2386 P2583 P1113 P575 P246 P1086 P274 P225 P19 P20 P22 P25 P1120 P1101 P2049 P1181 P474 P2147 P2130 P2142 P2769 P1128'.split())
FUORI = set('P2349 P2152 P1995 P3095 P1589 P2050 P1103 P195 P1057 P1622 P1557 P163 P237 P94 P1546 P1906 P1313 P194 P122 P2184'.split())
TANTI = {'P161': 25, 'P527': 20, 'P674': 20, 'P166': 25, 'P1411': 20, 'P54': 20, 'P39': 16, 'P710': 16, 'P1923': 16, 'P800': 12, 'P1346': 12, 'P6': 12, 'P35': 12, 'P47': 14, 'P40': 14, 'P726': 10, 'P991': 6, 'P355': 10, 'P1344': 10}
an = lambda s: int(s[:s.index('-', 1)]) if s and s[0] in '+-' and '-' in s[1:] else None
def dati(d):
    y = int(d[0][:d[0].index('-', 1)]); m, g = d[0][d[0].index('-', 1) + 1:].split('T')[0].split('-')[:2]; return y, int(m), int(g), d[1] or 9
def pezzo(p):
    S, P, K, X, A, B, N, O = [], [], [], [], [], [], [], []; T = {}; tx = lambda s: T.setdefault(s, len(T)); cur, D = None, {}
    def chiudi():
        if cur is None: return
        s = int(cur[1:])
        for pr, vv in D.items():
            if pr in ATT:
                a = [x for x in vv if not x[2].get('P582')]
                if a and pr not in STORIA: vv = a
                if pr in STORIA: vv = sorted(vv, key=lambda x: (bool(x[2].get('P582')), -(an(x[2].get('P580') if isinstance(x[2].get('P580'), str) else '') or 0)))
            if any(x[1] == 2 for x in vv) and pr not in STORIA and pr not in ('P166', 'P1411', 'P54', 'P39', 'P161', 'P527'): vv = [x for x in vv if x[1] == 2]
            if pr == 'P37': vv = [x for x in vv if not x[2].get('P518')] or vv[:1]
            if pr in ('P1082', 'P2046'): vv = sorted(vv, key=lambda x: str(x[2].get('P585') or ''), reverse=True)[:1]
            elif isinstance(vv[0][0], list) and len(vv[0][0]) == 3:
                m = max(min(x[0][1] or 0, 11) for x in vv); vv = [x for x in vv if min(x[0][1] or 0, 11) == m]
                if pr in ('P577', 'P580', 'P1619'): vv = sorted(vv, key=lambda x: x[0][0])[:1]
                elif pr == 'P582': vv = sorted(vv, key=lambda x: x[0][0])[-1:]
            vis = set(); n = 0
            for v, r, q in vv:
                if isinstance(v, str) and re.fullmatch(r'Q\d+', v): k, x = 0, int(v[1:])
                elif isinstance(v, list) and len(v) == 2:
                    try: k, x = 1, tx(('q', float(v[0]), int(v[1][1:]) if v[1][:1] == 'Q' else 0))
                    except ValueError: continue
                elif isinstance(v, list): 
                    try: k, x = 2, tx(('t',) + dati(v))
                    except (ValueError, IndexError): continue
                elif isinstance(v, str) and len(v) < 90: k, x = 3, tx(v)
                else: continue
                g = lambda c: next(iter(q[c])) if isinstance(q.get(c), list) else q.get(c)
                a = an(g('P580') or '') or (an(g('P585') or '')); b = an(g('P582') or ''); b = a if b is None and not g('P580') else b; no = -1; o = 0
                if pr in ('P161', 'P175', 'P725') and (g('P453') or g('P4633')): z = g('P453') or g('P4633'); no, o = (int(z[1:]), 1) if re.fullmatch(r'Q\d+', z) else (tx(z[:60]), 2)
                elif g('P1686'): no, o = int(g('P1686')[1:]), 3
                elif g('P1545'): no, o = tx(str(g('P1545'))[:12]), 4
                elif g('P642') and re.fullmatch(r'Q\d+', g('P642')): no, o = int(g('P642')[1:]), 5
                c = (k, x, a, no)
                if c in vis: continue
                vis.add(c); S.append(s); P.append(int(pr[1:])); K.append(k); X.append(x); A.append(-32768 if a is None else max(-32000, min(32000, a))); B.append(-32768 if b is None else max(-32000, min(32000, b))); N.append(no); O.append(o); n += 1
                if n >= (1 if pr in UNO else TANTI.get(pr, 8)): break
    for l in gzip.open(p, 'rt'):
        s, pr, v, r, q = json.loads(l)
        if s != cur: chiudi(); cur, D = s, {}
        if pr not in FUORI: D.setdefault(pr, []).append((v, r, q))
    chiudi(); return [np.array(S, np.int64), np.array(P, np.int16), np.array(K, np.int8), np.array(X, np.int64), np.array(A, np.int16), np.array(B, np.int16), np.array(N, np.int64), np.array(O, np.int8)], list(T)
def costruisci():
    pp = sorted(glob.glob(os.path.join(V, 'fatti', '*.jsonl.gz'))); G, T = {}, []; R = []
    with mp.get_context('fork').Pool(int(os.environ.get('JOI_P', 3))) as po:
        for a, t in po.imap(pezzo, pp):
            m = np.array([G.setdefault(x, len(G)) for x in t] or [0], np.int64); k, x, n, o = a[2], a[3], a[6], a[7]; i = k > 0; x[i] = m[x[i]]; i = (o == 2) | (o == 4); n[i] = m[n[i]]; R.append(a)
    A = [np.concatenate(z) for z in zip(*R)]; o = np.lexsort((np.arange(len(A[0])), A[1], A[0])); A = [z[o] for z in A]
    np.savez(os.path.join(V, 'grafo.npz'), **dict(zip('s p k x a b n o'.split(), A))); pickle.dump(list(G), open(os.path.join(V, 'grafo_testi.pkl'), 'wb'), 4); print('fatti', len(A[0]), 'soggetti', len(np.unique(A[0])), 'testi', len(G)); c = collections.Counter(A[1].tolist()); print(c.most_common(80))
if __name__ == '__main__': costruisci()
