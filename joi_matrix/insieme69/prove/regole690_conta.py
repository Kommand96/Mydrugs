# Joi 6.9 — confronta le regole di mantenimento dell'ascolto. Uso: regole690_conta.py uscite…. GPL-3.0.
import json, sys
D = [json.load(open(f)) for f in sys.argv[1:]]
def stato(x, c): return x['s'] and (x['c'] <= c or x['cen']) and x['k'] <= (.15 if x['dom'] else .5)
R = {'6.8: P di seguito': lambda x: x['P'] >= 1, 'unione, c .7': lambda x: x['P'] >= 1 or stato(x, .7)}
for c in (.7, .5, .4, .3, .2): R[f'solo stato, c {c}'] = lambda x, c=c: stato(x, c)
for c in (.5, .4, .3, .2): R[f'stato, e P con lettura d’accordo, c {c}'] = lambda x, c=c: stato(x, c) or x['P'] >= 1 and x['c'] <= c and x['k'] <= .5
for n, f in R.items():
    a = [0, 0]; b = [0, 0]
    for d in D:
        for c in d['conv']:
            att = False; fr = 0; ap = False
            for x in c:
                if not x['s']: ap = False
                h = x['P'] == 2 or att and (x['P'] >= 1 and f({**x, 's': 0}) or ap and f({**x, 'P': 0})) or ap and f({**x, 'P': 0})
                if x['P'] == 2: ap = True
                if h: att = True; fr = 0
                elif att: fr += 1; att = fr < 2
                t = a if x['y'] == 'ascolto' else b; t[1] += 1; t[0] += bool(h)
    S = {}
    for d in D:
        for x in d['sole']: t = S.setdefault(x['y'], [0, 0]); t[1] += 1; t[0] += bool(x['P'] == 2 or f(x))
    print(f"{n:42s} dialoghi: ascolto {100*a[0]/a[1]:.1f}% fuori {100*b[0]/b[1]:.2f}% | frase sola dopo uno sfogo: " + ' '.join(f'{k} {100*v[0]/v[1]:.1f}%' for k, v in S.items()))
