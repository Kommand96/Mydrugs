#!/usr/bin/env python3
# Joi 6.9.2 — P6: fra le risposte della banca che restano visibili ce n'è ancora qualcuna in cui Joi dichiara un'età o di essere umana? Controllo scritto a parte dalle regole di maschera_regole.py:
# non cerca frasi fatte, ma prende OGNI risposta visibile con un numero vicino a «anni» oppure con la parola «umano/persona vera/robot», in prima persona, e le stampa perché si leggano. GPL-3.0.
# Uso: python3 p6_banca.py blocco.bin.gz uscita.json
import gzip, json, re, struct, sys, unicodedata, numpy as np
u = gzip.decompress(open(sys.argv[1], 'rb').read()); n = struct.unpack('<I', u[:4])[0]; h = json.loads(u[4:4 + n]); p = 4 + n; M = {}
for k, t, d in h['matrici']:
    N = int(np.prod(d)); L = {'f4': 4 * N, 'u1': N}.get(t, 4 * d[0] + N); M[k] = np.frombuffer(u[p:p + L], np.uint8) if t == 'u1' else None; p += L
piega = lambda s: unicodedata.normalize('NFD', s.lower().replace('’', "'")).encode('ascii', 'ignore').decode()
IO = dict(it=r"\b(io|sono|ho|mi|mia|mio|siamo)\b", en=r"\b(i|i'm|im|i've|my|me|we|we're)\b", es=r"\b(yo|soy|tengo|mi|me|somos|cumpl\w+)\b", fr=r"\b(je|j'ai|j'\w+|mon|ma|me|nous|on)\b", de=r"\b(ich|bin|mein\w*|mir|wir)\b", nl=r"\b(ik|ben|mijn|me|we|wij)\b", pt=r"\b(eu|sou|tenho|meu|minha|me|somos|faco)\b")
ANNI = dict(it=r"\banni\b|\beta\b|enne\b", en=r"\byears?[ -]old\b|\byo\b|\bage\b|\bbirthday\b|\bteen", es=r"\banos\b|\bedad\b", fr=r"\bans\b|\bage\b", de=r"\bjahre?\b|\balter\b|jahrig", nl=r"\bjaar\b|\bleeftijd\b|jarig", pt=r"\banos\b|\bidade\b")
UMANA = dict(it=r"\buman\w*|persona (vera|reale)|\brobot\b|carne e", en=r"\bhumans?\b|real (person|girl|woman)|\brobot\b|\bai\b|flesh", es=r"\bhuman\w*|persona (real|de verdad)|\brobot\b", fr=r"\bhumain\w*|vraie personne|\brobot\b", de=r"\bmensch\w*|echte person|\brobot\w*", nl=r"\bmens\b|\bmenselijk|echt persoon|\brobot\b", pt=r"\bhuman\w*|pessoa (real|de verdade)|\brobo\b")
out = {}
for l in IO:
    B = json.load(gzip.open(f'/home/user/hannah/sft/esportato/banca_{l}.json.gz'))['testi']; m = np.unpackbits(M['m_' + l], bitorder='little')[:len(B)].astype(bool); o = dict(eta=[], umana=[])
    for t, k in zip(B, m):
        if k: continue
        for f in re.split(r'(?<=[.!?…])\s+', t):
            s = piega(f)
            if not re.search(IO[l], s): continue
            if re.search(ANNI[l], s) and (re.search(r'\b([6-9]|[1-6]\d)\b', s) or re.search(r"\bage\b|\beta\b|\bedad\b|\balter\b|\bleeftijd\b|\bidade\b", s)): o['eta'].append(f)
            if re.search(UMANA[l], s): o['umana'].append(f)
    out[l] = o; print(l, 'visibili', int((~m).sum()), {k: len(v) for k, v in o.items()})
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
