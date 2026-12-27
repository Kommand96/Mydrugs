# Joi 6.9 — frasi brevi e di fonti diverse per le letture dei moduli: difficoltà (counselchat, MentalChat16K, CACTUS, battute intere e frasi singole), chiacchiere (dati della 6.5.5), domande di conoscenza (Mintaka). Divisioni originali: «train» per addestrare, «val» per tarare, «test» per la prova cieca. GPL-3.0.
# Con i soli dialoghi interi le letture imparavano lo stile delle raccolte: «mio nonno è morto» era chiacchiera.   Uso: python3 vario_dati.py cartella lingua [train|val|test…]
import sys, os, json, ast, random
QUI = os.path.dirname(os.path.abspath(__file__)); U = sys.argv[1]; sys.path[:0] = [os.path.join(QUI, '../../psico/strumenti'), os.path.join(QUI, '../../sft/strumenti')]
import esporta_psi as X
MK = {s: json.load(open(f'/home/user/vere/mintaka/{f}.json')) for s, f in (('train', 'train'), ('val', 'dev'), ('test', 'test'))}; N = {'train': (1600, 1600, 800), 'val': (300, 300, 150), 'test': (300, 300, 150)}
def uno(l):
    for s0 in sys.argv[3:] or ('train', 'val'):
        s = 'test' if s0 == 'test2' else s0; gia = {c[0]['q'] for c in json.load(open(f'{U}/vario_test_{l}.json'))} if s0 == 'test2' else set()      # test2: altre frasi di «test», mai estratte prima
        E = X.esempi(l, (s,), 6000, 69); V = {1: {}, 0: {}}
        for t, d, _, en in E:
            if t not in gia and d in V and en and 2 <= len(t.split()) <= 60: V[d][t] = 1
        def meta(L, n, g):      # metà frasi corte, metà come vengono
            c = [t for t in L if len(t.split()) <= 12]; g.shuffle(c); L = list(L); g.shuffle(L); return list(dict.fromkeys(c[:n // 2] + L))[:n]
        g = random.Random(690); K = []
        for x in MK[s]:
            t = x['question'] if l == 'en' else (x['translations'] if isinstance(x['translations'], dict) else ast.literal_eval(x['translations'])).get(l)
            if t and t not in gia: K.append(t)
        g.shuffle(K); a, b, c = N[s]; O = [dict(m='ascolto', q=t) for t in meta(V[1], a, g)] + [dict(m='chiacchiera', q=t) for t in meta(V[0], b, g)] + [dict(m='conoscenza', q=t) for t in K[:c]]
        json.dump([[o] for o in O], open(f'{U}/vario_{s0}_{l}.json', 'w'), ensure_ascii=False); print(l, s0, len(O), {m: sum(o['m'] == m for o in O) for m in ('ascolto', 'chiacchiera', 'conoscenza')}, flush=True)
if __name__ == '__main__': uno(sys.argv[2])
