# Domande di validazione e prova per il codice della pagina, più le domande SENZA risposta in banca (astensione, M5). Uso: python3 prove_dati.py
#   fuori = opere, luoghi, squadre (articoli scartati dal filtro) nei modelli di domanda + domande di conversazione della 6.5.5 rivolte a Joi
import os, sys, re, json, gzip, pickle, random, multiprocessing as mp
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import dati_sapere as S, banca as B
H = '/home/user/hannah/sft'
def lingua(L):
    g = random.Random(6570); P = pickle.load(open(os.path.join(S.V, f'pronti_{L}.pkl'), 'rb')); tit = {S.chiave(S.Q.PAR.sub('', t)) for t in P['tit']}; T = S.tavola(L); O = {'va': [], 'te': []}
    f = 'wiki-1' if L == 'en' else 'multi-wiki-5'; n = 0
    for l in gzip.open(os.path.join(S.V, 'wiki', f'{f}_{L}.jsonl.gz'), 'rt'):
        d = json.loads(l); t = d['t']; k = S.chiave(S.Q.PAR.sub('', t))
        if not B.OPERA.search(d['x'][:260]) or k in tit or len(t) > 50 or T.get(k): continue
        O['va' if n % 2 else 'te'].append([S.rovina(S.Q.chiedi(g.choice(S.Q.DEF[L]), *S.Q.forme(L, t, d['x'][:200])), g), -1, 'opera']); n += 1
        if n >= 600: break
    # conversazione: domande dell'utente dalle parti di validazione e prova della 6.5.5
    C = {'va': {}, 'te': {}}
    tr = None if L == 'en' else {json.loads(l)['en']: json.loads(l)['t'] for l in open(os.path.join(H, f'traduzioni_{L}.jsonl'))}
    for l in open(os.path.join(H, 'conversazioni.jsonl')):
        c = json.loads(l); p = {'val': 'va', 'test': 'te'}.get(c['split'])
        if p and not c['fonte'].startswith('prosocial'):
            for r, t in c['turni']:
                if r == 'u' and t.strip().endswith('?') and len(t) < 110: C[p][t] = 1
    R = {}
    for p in ('va', 'te'):
        q = [list(x) for x in P[p]]; g.shuffle(q); w = [t for t in C[p]] if L == 'en' else [tr[t] for t in C[p] if t in tr]; g.shuffle(w)
        # metà definizioni/sezioni, metà sinonimi
        s = [x for x in q if x[2] == 'sin'][:400]; o = [x for x in q if x[2] not in ('sin', 'corpo')][:400]; m = [y for z in zip(o, s) for y in z] + o[len(s):] + s[len(o):]
        R[p] = m; R['fuori_' + p] = O[p][:200] + [[x, -1, 'chat'] for x in w[:200]]
    json.dump(R, open(os.path.join(S.V, f'prove_{L}.json'), 'w'), ensure_ascii=False); print(L, {k: len(v) for k, v in R.items()}, [x[0] for x in R['fuori_va'][:3] + R['fuori_va'][-3:]], flush=True)
if __name__ == '__main__':
    with mp.get_context('fork').Pool(3) as p: p.map(lingua, sys.argv[1:] or S.LINGUE, chunksize=1)
