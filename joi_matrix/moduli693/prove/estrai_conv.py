#!/usr/bin/env python3
# Conversazioni per il confronto alla cieca 6.9.2 / 6.9.3: 14 chat di prova di Multi-Session Chat (due per lingua), 8 messaggi di una sola persona, tradotti in locale. GPL-3.0.
# Uso: estrai_conv.py msc_test.jsonl traduci.py messaggi_gia_letti.json[,…] uscita.json [seme]
import sys, json, random, subprocess, tempfile, os
M, TR, GIA, OUT = sys.argv[1:5]; r = random.Random(int(sys.argv[5]) if len(sys.argv) > 5 else 6930); d = tempfile.mkdtemp()
gia = {x.get('en') or x['q'] for f in GIA.split(',') for c in json.load(open(f)) for x in (c if isinstance(c, list) else [c])}; C = []
for l in open(M):
    s = json.loads(l)['sessions'][0]; D = [t for t in (s.get('dialog') or s.get('dialogue') or s.get('turns') or []) if t]; T = [' '.join((t.get('text') if isinstance(t, dict) else t).split()) for t in D][::2]
    if len(T) >= 6 and not set(T) & gia: C.append(T[:8])
X = []
for L, T in zip([L for L in 'it en es fr de nl pt'.split() for _ in range(2)], r.sample(C, 14)):
    if L != 'en': a, b = os.path.join(d, 'a.json'), os.path.join(d, L + str(len(X)) + '.json'); json.dump(T, open(a, 'w')); subprocess.run([sys.executable, TR, a, L, b], check=True, capture_output=True); V = json.load(open(b))
    X.append(dict(nome=L + str(len(X) % 2 + 1), passi=[T[i] if L == 'en' else V[T[i]] for i in range(len(T))], en=T))
json.dump(X, open(OUT, 'w'), ensure_ascii=False, indent=0); print(len(X), sum(len(x['passi']) for x in X))
