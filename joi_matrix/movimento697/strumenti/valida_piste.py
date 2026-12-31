#!/usr/bin/env python3
# percorsi a caso MAI usati per tarare il cammino (seme dato): quanti arrivano in piedi. uso: valida_piste.py <seme> <quanti> <processi> <taraP.json|-> [migliore|media] [altri PARS]
import sys, json, os, subprocess, random, math
from concurrent.futures import ThreadPoolExecutor
S, N, K, F = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; quale = sys.argv[5] if len(sys.argv) > 5 else 'migliore'
r = random.Random(S); P = []
for i in range(N):
    if i % 3 == 2: g = r.choice([0, 0, r.uniform(-.2, .2)]); L = r.uniform(.05, .3) * (1 - 2.5 * abs(g)); P.append((f'c {r.randint(2, 20)} {L:.3f} {g:.3f}', r.uniform(-3.1, 3.1)))
    else: d, a = r.uniform(.7, 4), r.uniform(-math.pi, math.pi); P.append((f'{d * math.sin(a):.2f} {-d * math.cos(a):.2f} .22 .2', r.uniform(-3.1, 3.1)))
amb = {}
if F != '-':
    d = json.load(open(F)); x = d[quale]; amb = {k: f'{v:.5g}' for k, v in zip(d['nomi'], x) if not k.isdigit()}; amb['PARS'] = ','.join(f'{k}={v:.5g}' for k, v in zip(d['nomi'], x) if k.isdigit())
def corri(p):
    e = dict(os.environ, GIRO=f'{p[1]:.2f}', **{k: str(v) for k, v in amb.items()}); o = subprocess.run(['/dev/shm/tmp/pista', p[0]], capture_output=True, text=True, env=e); return [float(v) for v in o.stdout.split()] + [o.stderr.strip()]
if __name__ == '__main__':
    with ThreadPoolExecutor(K) as ex: R = []; [(R.append(q), print(p[0], p[1].__round__(2), q, flush=True)) for p, q in zip(P, ex.map(corri, P))]
    ok = sum(int(q[1]) for q in R); print(f'{quale} seme {S}: in piedi {ok}/{N}; cadono: ' + '; '.join(p[0] for p, q in zip(P, R) if not q[1]))
