#!/usr/bin/env python3
# Set-F1 come in PM-Bench: TP = detto al momento giusto, FP = detto quando non serviva, FN = non detto. Uso: scene_punti.py A|B <programma> [v]    GPL-3.0.
import sys, subprocess, unicodedata; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import scene693 as S
pi = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c)); Q = [(l, p, a) for l, X in (S.A if sys.argv[1] == 'A' else S.B).items() for p, a in X]
out = subprocess.run([sys.argv[2]], input='\n'.join('\t'.join([str(i), l] + p) for i, (l, p, a) in enumerate(Q)), capture_output=True, text=True).stdout.split('\n'); D = {i: [] for i in range(len(Q))}; PA = {i: [] for i in D}
for r in out:
    r = r.split('\t')
    if len(r) > 3: (D if r[1] == 'dice' else PA)[int(r[0])].append(r[2:])
C = {}
for i, (l, p, a) in enumerate(Q):
    tp = 0; resto = list(D[i])
    for (k, g, m), w in a:
        for x in resto:
            t, q, et = int(x[0]), int(x[1]), pi(x[1 + 1] + ' ' + x[3]); ok = w in et.replace(' ', '') or w[:5] in et
            if k == 'ora': ok = ok and t == 0 and abs(q - (g * 1440 + m)) <= 1
            elif k == 'dopo': ok = ok and t == 1 and g * 1440 + 720 <= q <= (g + (8 if g == 6 else 1)) * 1440 + 1440
            else: ok = ok and t == (2 if k == 'sessione' else 3)
            if ok: tp += 1; resto.remove(x); break
    c = C.setdefault(l, [0, 0, 0]); c[0] += tp; c[1] += len(resto); c[2] += len(a) - tp
    if (resto or len(a) > tp) and len(sys.argv) > 3: print(l, p, '\n    attesi', a, '\n    detti', D[i], '\n    passi', [x[:2] for x in PA[i]])
T = [sum(c[j] for c in C.values()) for j in range(3)]; f = lambda c: 2 * c[0] / max(1, 2 * c[0] + c[1] + c[2]); print(' '.join(f'{l} {f(c):.2f}' for l, c in C.items()), '| totale Set-F1 %.3f (giusti %d, di troppo %d, mancati %d)' % (f(T), *T))
