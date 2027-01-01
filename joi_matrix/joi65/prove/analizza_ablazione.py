"""Riassunto dell'ablazione: risposte diverse da «base», accuratezza, divergenza dello stato interno.
Uso: python3 analizza_ablazione.py cartella > riassunto.json"""
import json, sys, os, re
d = sys.argv[1]
B = json.load(open(os.path.join(d, 'base.json')))['out']
def acc(L):
    sn = [x for x in L if x['tipo'] == 'sn']; qu = [x for x in L if x['tipo'] == 'qu']
    def dir_(t):
        if re.match(r'^(no|probabilmente no)(?![^\W\d_])', t, re.I): return 'n'
        if re.match(r'^(sì|si|probabilmente sì)(?![^\W\d_])', t, re.I): return 's'
        return None
    sng = sum(dir_(x['t']) == x['a'] for x in sn) / len(sn)
    qug = sum(any(w in re.split(r'(?<=[.!?])\s', x['t'])[0].lower() for w in x['acc']) for x in qu) / len(qu)
    return round(100 * sng, 1), round(100 * qug, 1)
STOP = set("il lo la i gli le un uno una di a da in con su per tra fra e o ma che non si ci mi ti è sono era del della dei delle al alla nel nella questo questa come anche più".split())
def parole(t): return {w[:5] for w in re.findall(r"[^\W\d_]{4,}", t.lower()) if w not in STOP}
def pertinenza(L):
    lib = [x for x in L if x['tipo'] == 'libera']
    return round(sum(len(parole(x['q']) & parole(x['t'])) > 0 for x in lib) / len(lib), 3), round(sum('non ho materiale' in x['t'].lower() for x in lib) / len(lib), 3)
ris = []
for f in sorted(os.listdir(d)):
    if not f.endswith('.json'): continue
    J = json.load(open(os.path.join(d, f))); L = J['out']
    diff = [i for i, (a, b) in enumerate(zip(B, L)) if a['t'] != b['t']]
    per = {k: sum(L[i]['tipo'] == k for i in diff) for k in ('libera', 'sn', 'qu')}
    md = lambda k: round(sum(abs(a[k] - b[k]) for a, b in zip(B, L)) / len(L), 4)
    sn, qu = acc(L); pert, nomat = pertinenza(L)
    ris.append(dict(conf=J['conf'], errori=len(J['errori']), risposte_diverse=len(diff), per_tipo=per, sn_giuste=sn, qu_giuste=qu, libere_con_parole_in_comune=pert, libere_nessun_materiale=nomat,
                    diff_energia=md('energia'), diff_tensione=md('tensione'), diff_continuita=md('continuita'), diff_norma=md('norma'),
                    convergente=round(sum(x['convergente'] for x in L) / len(L), 3), sonni=L[-1]['sonni'],
                    primo_turno_diverso=(diff[0] + 1) if diff else None,
                    esempi=[dict(q=L[i]['q'], base=B[i]['t'][:120], ablazione=L[i]['t'][:120]) for i in diff[:3]]))
print(json.dumps(ris, ensure_ascii=False, indent=1))
