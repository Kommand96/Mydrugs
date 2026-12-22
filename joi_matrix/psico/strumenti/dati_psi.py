# Fase 6.5.6 — coppie dell'ambito psicologico nelle sette lingue, con la storia della conversazione.
import json, os, sys, collections, functools, re, zlib
QUI = os.path.dirname(os.path.abspath(__file__))
B = os.environ.get('JOI_PSICO', '/home/user/psico'); PSFT = os.path.join(B, 'sft')
os.environ.setdefault('JOI_HANNAH', '/home/user/hannah')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(QUI)), 'sft', 'strumenti'))
import caratteristiche as C
import addestra as A
from femminile import femminile
from traduci_corpus import ritocca
import informale as N
LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']

@functools.lru_cache(None)
def traduzioni(L, cartella=PSFT):
    if L == 'en': return None
    p = os.path.join(cartella, f'traduzioni_{L}.jsonl'); t = {}
    if os.path.exists(p):
        for l in open(p): d = json.loads(l); t[d['en']] = ritocca(L, d['t'])
    pi = os.path.join(cartella, f'informali_{L}.json')      # risposte ritradotte col tu (informale.py)
    if os.path.exists(pi): t.update(json.load(open(pi)))
    return {en: N.spazi(en, x) for en, x in t.items()}

def lingue_pronte():
    n = len({t for l in open(os.path.join(PSFT, 'conversazioni.jsonl')) for _, t in json.loads(l)['turni']})
    return [L for L in LINGUE if L in os.environ.get("JOI_LINGUE", ",".join(LINGUE)).split(",") and (L == "en" or len(traduzioni(L)) >= n)]

def breve(t):
    """una sola frase della battuta (scelta fissa, dipende dal testo): in chat si scrive corto, nei dati no"""
    f = [x for x in re.split(r'(?<=[.!?])\s+', t) if len(x.split()) >= 4]
    return f[zlib.crc32(t.encode()) % len(f)] if f else t

def coppie(L, parti=('train', 'val', 'test'), extra=False):
    """lista di dict(u, p, h, r, en_u, en_r, fonte, split, id, turno, arg). h = fino a due battute precedenti dell'utente."""
    tr = traduzioni(L); out = []
    righe = [json.loads(l) for l in open(os.path.join(PSFT, 'conversazioni.jsonl'))]
    if extra and L == 'en' and 'train' in parti: righe += [json.loads(l) for l in open(os.path.join(PSFT, 'conversazioni_extra_en.jsonl'))]
    for c in righe:
        if c['split'] not in parti: continue
        if tr is not None and not all(t in tr for _, t in c['turni']): continue
        T = [(r, t if tr is None else N.neutra(L, femminile(tr[t], L)) if r == 'a' else tr[t], t) for r, t in c['turni']]
        ut = []
        for i, (r, t, en) in enumerate(T):
            if r == 'a' and i and T[i - 1][0] == 'u':
                out.append({'u': T[i - 1][1], 'p': T[i - 2][1] if i >= 2 else '', 'h': ' '.join(ut[-3:-1]), 'r': t, 'ub': breve(T[i - 1][1]), 'en_u': T[i - 1][2], 'en_r': en,
                            'fonte': c['fonte'], 'split': c['split'], 'id': c['id'], 'turno': len(ut) - 1, 'arg': c.get('argomento')})
            if r == 'u': ut.append(t)
    return out
