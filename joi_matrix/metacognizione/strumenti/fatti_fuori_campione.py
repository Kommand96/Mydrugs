# Joi 6.6: le risposte del modulo dei fatti con la loro fiducia fuori campione (dieci gruppi di domande), per l'esperienza della metacognizione. GPL-3.0.
# Uso: python3 fatti_fuori_campione.py <buone3.jsonl> <uscita.jsonl>      stessi dati e stesse regole di lettore/strumenti/fiducia_fatti2.py; fuori le mie domande facili e ciò che cambia nel tempo (la chiave ha il numero di anni fa)
import sys, os, json, zlib, collections, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lettore', 'strumenti')); import fiducia_fatti2 as Z
DATATI = {'eta', 'popolazione', 'capo_stato', 'capo_governo', 'stagioni', 'episodi', 'moneta', 'simbolo', 'atomico', 'formula', 'fusione', 'ebollizione', 'densita'}
R = [json.loads(l) for l in open(sys.argv[1])]; R = [r for r in R if r['ok'] is not None and r['ins'] != 'facili' and r['i'] not in DATATI and not Z.difettosa(r)]
for r in R:
    if not r['ok'] and Z.altra_unita(r): r['ok'] = 1
per = collections.defaultdict(set); [per[r['i']].add(r['id']) for r in R]; T = sorted(k for k, v in per.items() if len(v) >= Z.MINIMO); X = np.array([Z.indizi(r) + [float(r['i'] == k) for k in T] for r in R], float); y = np.array([r['ok'] for r in R], float); g = np.array([zlib.crc32(r['id'].encode()) % 10 for r in R]); p = np.zeros(len(R))
for k in range(10): p[g == k] = Z.fid(Z.tara(X[g != k], y[g != k], Z.FRENO), X[g == k])
with open(sys.argv[2], 'w') as o:
    for r, q in zip(R, p): o.write(json.dumps({'id': r['id'], 'L': r['L'], 'ins': r['ins'], 'ok': int(r['ok']), 'ff': round(float(q), 4), 'g': [{'f': x['f'], 'pr': x['pr'], 'a': x['a']} for x in r['g']]}) + '\n')
print(len(R), 'giuste', y.mean().round(3), 'brier', ((p - y) ** 2).mean().round(4))
