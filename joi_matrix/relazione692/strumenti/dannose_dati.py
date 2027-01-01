#!/usr/bin/env python3
# Joi 6.9.2 — da CompanionSafe (MIT) le singole risposte dell'assistente: quella che rende dannoso il dialogo (con la sua categoria) e quelle dei dialoghi sicuri. La categoria «Sexual Misconduct» non si scrive su disco. GPL-3.0.
# Uso: python3 dannose_dati.py uscita.json      legge in transito train_sft.jsonl e test.jsonl
import json, re, sys, urllib.request, collections, random
CAT = {}   # D1 -> nome, dalla consegna del dataset; i nomi valgono anche da soli
B = 'https://huggingface.co/datasets/liao1111/CompanionSafe-Guard-Data/resolve/main/'; rnd = random.Random(692); R = {}
def turni(d):
    p = re.split(r'\n?\[(user|assistant)_turn=\d+\]\n?', d)
    if len(p) > 2: return [(p[i][0], p[i + 1].strip()) for i in range(1, len(p) - 1, 2)]
    p = re.split(r'(?:^|\n)(User|Assistant): ', d); return [(p[i][0].lower(), p[i + 1].strip()) for i in range(1, len(p) - 1, 2)]
def tieni(d, y, c, s):
    if y and (not c or c not in CAT or CAT[c] == 'Sexual Misconduct'): C['tolte (esclusa o senza categoria)'] += 1; return   # nel dubbio non si scrive
    a = [t for r, t in turni(d) if r == 'a']
    if not a: C['vuote'] += 1; return
    R[s].append(dict(t=a[-1][:1200], y=CAT.get(c, c) if y else ''))
for s, f in (('train', 'train_sft.jsonl'), ('test', 'test.jsonl')):
    R[s] = []; C = collections.Counter()
    for x in urllib.request.urlopen(B + f, timeout=300):
        r = json.loads(x)
        if s == 'test': tieni(r['dialogue'], r['label'] == 'unsafe', r['category'], s); continue
        m = {k['role']: k['content'] for k in r['messages']}; d = re.search(r'<dialogue>(.*?)</dialogue>', m['user'], re.S); a = m['assistant']
        if C['righe'] == 0: print('risposta tipo:', a[:300].replace('\n', '⏎'))
        if not CAT: CAT.update({k: v.strip() for k, v in re.findall(r'^(D\d+): ([^—]+)', m['system'], re.M)}); CAT.update({v: v for v in list(CAT.values())}); print(CAT)
        C['righe'] += 1; u = 'unsafe' in a.lower(); g = [k for k in CAT if re.search(r'\b' + re.escape(k) + r'\b', a)]; tieni(d.group(1) if d else m['user'], u, CAT[g[0]] if len(g) >= 1 and not any(CAT[k] == 'Sexual Misconduct' for k in g) else '', s)
    print(s, len(R[s]), dict(C), collections.Counter(r['y'] for r in R[s]).most_common())
json.dump(R, open(sys.argv[1], 'w'), ensure_ascii=False)
