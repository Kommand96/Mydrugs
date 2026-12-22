# Fase 6.5.5 — esportazione per la pagina: modello quantizzato (int8 per riga) e banche delle risposte per lingua.
# Uso: python3 esporta.py <modello.npz> <cartella uscita> [--soglie soglie.json]
# Banca = risposte di tutte le conversazioni estratte (le 7 lingue), filtrate sull'originale inglese:
#   * da 2 a 40 parole, al massimo 220 caratteri;
#   * niente nomi propri (parole maiuscole non a inizio frase che nel corpus non compaiono quasi mai in minuscolo);
#   * niente dichiarazioni biografiche che Joi non può fare sue (marito/moglie, figli, lavoro, età, dove abita);
#   * nessun doppione (testo normalizzato) nella stessa lingua.
import json, os, sys, re, gzip, struct, collections, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import caratteristiche as C
import addestra as A

BIO = re.compile(r"\b(my (wife|husband|hubby|kids?|children|son|daughter|boyfriend|girlfriend|fianc[eé]e?|ex|parents|mom|mother|dad|father|brother|sister|grandma|grandpa|boss|job|coworkers?|dog|cat)\b"
                 r"|\bI (work|worked) (as|at|in|for)\b|\bI'm an? (nurse|teacher|doctor|lawyer|student|engineer|accountant|waitress|mechanic|cop|chef|writer|artist|musician)\b"
                 r"|\bI (live|lived|grew up) in\b|\bI'm (\d+|thirty|forty|fifty|sixty|twenty)\b|\byears old\b|\bmarried\b|\bdivorced?\b|\bwidow"
                 r"|\b(I was|I am|I'm) born\b|\bborn (a |as )?(male|female|boy|girl)\b|\bpregnant\b|\bI have (a|an|one|two|three|four|five|\d+) (kids?|children|sons?|daughters?|grandkids|grandchildren|husband|wife)\b"
                 r"|\b(I'm|I am) an? (mom|dad|mother|father|grandma|grandpa|grandmother|grandfather|widow|widower|retiree|veteran|student|nurse|teacher|doctor|lawyer|engineer|accountant|waitress|waiter|mechanic|cop|chef|writer|artist|musician|farmer|programmer|cashier|vegan|vegetarian)\b"
                 r"|\b(unemployed|retired)\b|\bI (study|studied) (at|in)\b|\bmy (major|degree|college|university)\b"
                 r"|\b(I'm|I am|I)( (actually|currently|still|also|now|really|\w+ly))? (study|studying|majoring) (law|medicine|engineering|nursing|biology|chemistry|physics|history|math|psychology|economics|business|art|music|computer science|for (my|an|the) (exam|degree|test))\b"
                 r"|\b(in|at) (law|medical|nursing|graduate|grad|high|middle) school\b"
                 r"|\bjust (bought|moved|got married|graduated)\b|\b(I'm|I am) new (in|to) (the|this) (area|neighbou?rhood|town|city)\b"
                 r"|\b(sir|ma'am|madam|my lord|my lady|your majesty|your highness)\b)", re.I)
CONSENTITE = {'I', 'Joi', 'OK', 'Ok', 'TV', 'Mr', 'Mrs', 'Ms', 'Dr', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday',
              'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November',
              'December', 'Christmas', 'English', 'Italian', 'Spanish', 'French', 'German', 'Dutch', 'Portuguese', 'God', 'Internet'}


def vocabolario_minuscolo(testi):
    c = collections.Counter()
    for t in testi:
        for w in re.findall(r"[A-Za-z']+", t):
            if w.islower(): c[w] += 1
    return c


def ha_nome(t, vmin):
    parole = re.findall(r"[A-Za-z][A-Za-z']*|[.!?]", t)
    inizio = True
    for w in parole:
        if w in '.!?': inizio = True; continue
        if not inizio and w[0].isupper() and w not in CONSENTITE and vmin.get(w.lower(), 0) < 5:
            return True
        inizio = False
    return False


def idonea(en, vmin):
    n = len(en.split())
    return 2 <= n <= 40 and len(en) <= 220 and not ha_nome(en, vmin) and not BIO.search(en)


def quantizza(E, usate):
    E = E.copy()
    if usate is not None: E[~usate] = 0.0            # righe mai viste in addestramento: zero, non rumore casuale
    m = np.abs(E).max(axis=1)
    sc = np.where(m > 0, m / 127.0, 1.0).astype(np.float32)
    q = np.clip(np.rint(E / sc[:, None]), -127, 127).astype(np.int8)
    return q, sc


def scrivi_modello(m, q, sc, meta, p):
    h = json.dumps(meta, ensure_ascii=False).encode()
    testa = struct.pack('<I', len(h)) + h
    testa += b'\0' * ((-len(testa)) % 4)
    blob = testa + q.tobytes() + sc.astype('<f4').tobytes() + m.Wu.astype('<f4').tobytes() + m.Wp.astype('<f4').tobytes() + m.Wr.astype('<f4').tobytes()
    with gzip.open(p, 'wb', compresslevel=9) as f: f.write(blob)
    return len(blob)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('modello'); ap.add_argument('uscita')
    ap.add_argument('--soglie', default=None)
    ap.add_argument('--lingue', default=','.join(A.LINGUE))
    ap.add_argument('--chrf_min', type=float, default=0.0)
    ap.add_argument('--soglia_cancello', type=float, default=None, help='sostituisce la soglia del cancello scelta dalla regola (che resta in soglia_regola): PROTOCOLLO.md')
    a = ap.parse_args()
    os.makedirs(a.uscita, exist_ok=True)
    m = A.Modello.carica(a.modello)
    q, sc = quantizza(m.E, m.usate)
    tar = json.load(open(a.soglie)) if a.soglie else {}
    meta = {'d': int(m.d), 'k': int(m.k), 'D_BIT': C.D_BIT, 'scala': float(m.meta['args']['scala']), 'soglie': tar.get('soglie'),
            'pesi_fonte': tar.get('pesi_fonte', {}), 'cancello': dict(tar.get('cancello') or {}, **({'soglia': a.soglia_cancello, 'soglia_regola': tar['cancello']['soglia']} if a.soglia_cancello is not None and tar.get('cancello') else {})), 'versione': '6.5.5'}
    n = scrivi_modello(m, q, sc, meta, os.path.join(a.uscita, 'modello.bin.gz'))
    print('modello', n, 'byte;', os.path.getsize(os.path.join(a.uscita, 'modello.bin.gz')), 'compresso')
    lingue = a.lingue.split(',')
    dati = A.coppie(lingue)
    conv = [json.loads(l) for l in open(os.path.join(A.SFT, 'conversazioni.jsonl'))]
    vmin = vocabolario_minuscolo(t for c in conv for _, t in c['turni'])   # lo stesso di ritraduci.py
    rep = {}
    for L in lingue:
        F = []; fi = {}; testi = []; fonti = []; visti = set()
        scarti = collections.Counter()
        chrf = {}
        pr = os.path.join(A.SFT, f'ritraduzioni_{L}.jsonl')
        if L != 'en' and os.path.exists(pr):
            for l in open(pr):
                d = json.loads(l); chrf[d['en']] = d['chrf']
        for x in dati[L]:
            if not idonea(x['en_r'], vmin):
                scarti['filtro'] += 1; continue
            if L != 'en' and a.chrf_min > 0:
                v = chrf.get(x['en_r'])
                if v is None: scarti['senza_ritraduzione'] += 1; continue
                if v < a.chrf_min: scarti['ritraduzione_lontana'] += 1; continue
            t = x['r'].strip(); k = C.normalizza(t).strip()
            if not t or k in visti: scarti['doppione'] += 1; continue
            visti.add(k)
            f = A.fonte_breve(x['fonte'])
            if f not in fi: fi[f] = len(F); F.append(f)
            testi.append(t); fonti.append(fi[f])
        # vettori delle risposte con i pesi quantizzati della pagina, quantizzati per riga (int8 + scala)
        Eq = q.astype(np.float32) * sc[:, None]
        R = np.vstack([np.asarray(C.matrice(testi[i:i + 20000]) @ Eq @ m.Wr) for i in range(0, len(testi), 20000)])
        R /= np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-6)
        rs = np.maximum(np.abs(R).max(axis=1), 1e-9) / 127.0
        rq = np.clip(np.rint(R / rs[:, None]), -127, 127).astype(np.int8)
        with gzip.open(os.path.join(a.uscita, f'vettori_{L}.bin.gz'), 'wb', compresslevel=6) as f:
            f.write(struct.pack('<II', len(testi), m.k) + rs.astype('<f4').tobytes() + rq.tobytes())
        js = json.dumps({'testi': testi, 'fonti': fonti, 'F': F}, ensure_ascii=False).encode()
        with gzip.open(os.path.join(a.uscita, f'banca_{L}.json.gz'), 'wb', compresslevel=9) as f: f.write(js)
        rep[L] = {'risposte': len(testi), 'per_fonte': dict(collections.Counter(F[i] for i in fonti)), 'scarti': dict(scarti),
                  'byte': len(js), 'compressi': os.path.getsize(os.path.join(a.uscita, f'banca_{L}.json.gz'))}
        print(L, rep[L])
    json.dump(rep, open(os.path.join(a.uscita, 'banche.json'), 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
