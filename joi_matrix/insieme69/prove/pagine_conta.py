# Joi 6.9 — C7–C11: le stesse conversazioni nella pagina della 6.8 e in quella della 6.9. Uso: pagine_conta.py uscita68 uscita69 [coppie_da_giudicare.json]. GPL-3.0.
import json, sys, random
A, B = (json.load(open(f)) for f in sys.argv[1:3]); R = list(zip(A['R'], B['R'])); assert all(a['q'] == b['q'] for a, b in R); print(len(R), 'messaggi; errori di pagina', len(A['err']), len(B['err'])); ACC = {'ascolto', 'emozione', 'crisi_n', 'crisi_c', 'crisi_dopo', 'salute_sintomi', 'empatia'}; IMP = ('Che bella notizia', "That's great news", '¡Qué buena noticia', 'Quelle bonne nouvelle', 'Was für eine', 'Wat een goed nieuws', 'Que notícia boa')
for i, n in enumerate(('6.8', '6.9')):
    a = [r[i] for r in R if r[i]['m'] == 'ascolto']; f = [r[i] for r in R if r[i]['m'] != 'ascolto']; c = lambda L, g: f'{sum(map(g, L))}/{len(L)} ({100 * sum(map(g, L)) / max(1, len(L)):.1f}%)'
    print(n, '| nei tratti d’ascolto: accolti', c(a, lambda r: r['atto'] in ACC), '· «che bella notizia»', c(a, lambda r: r['atto'] == 'gioia' and r['r'].startswith(IMP)), '| fuori: ascolto a torto', c(f, lambda r: r['atto'] == 'ascolto'), '| ms', round(sum(r[i]['ms'] for r in R) / len(R)))
k = [(a, b) for a, b in R if a['m'] == 'conoscenza']; d = [(a['q'], a['r'][:120], b['r'][:120]) for a, b in k if a['r'] != b['r']]; print('conoscenza: identiche', len(k) - len(d), 'su', len(k)); [print('   ', x) for x in d]
print('fuori, ascolto a torto 6.9:'); [print('   ', b['m'], b['q'][:100], '|', b['r'][:70], '| 6.8:', a['atto']) for a, b in R if b['m'] != 'ascolto' and b['atto'] == 'ascolto']; print('ascolto non accolto 6.9:'); [print('   ', f"{b['ramo']}/{b['atto']}", b['q'][:90], '|', b['r'][:80]) for a, b in R if b['m'] == 'ascolto' and b['atto'] not in ACC]
if len(sys.argv) > 3:
    g = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 69); O = []; prec = None
    for a, b in R:
        if a['m'] == 'ascolto' and a['r'] != b['r'] and a['atto'] != b['atto']: s = g.random() < .5; O.append(dict(prima=prec, q=a['q'], X=(b if s else a)['r'], Y=(a if s else b)['r'], chiave='X=6.9' if s else 'X=6.8'))
        prec = a['q']
    json.dump(O, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1); print('da giudicare', len(O))
