#!/usr/bin/env python3
# Estrae i 160 messaggi della prova cieca senza mostrarli. GPL-3.0.   Uso: python3 estrai_cieca.py w07.json msc_test.jsonl traduci.py uscita.json [seme] [prova_di_prima.json]
import sys, json, random, subprocess, tempfile, os, collections
W, M, TR, OUT = sys.argv[1:5]; r = random.Random(int(sys.argv[5]) if len(sys.argv) > 5 else 7007); Q = []; gia = {y for c in json.load(open(sys.argv[6])) for x in c for y in (x['q'], x.get('en'))} if len(sys.argv) > 6 else set()
for L, c in (dict(it=13, en=25, es=20, fr=18, de=12, nl=12, pt=20) if len(sys.argv) < 6 else dict(en=60, es=20, fr=15, de=3, nl=3, pt=19)).items():
    Z = sorted({x['t'] for x in json.load(open(W)) if x['L'] == L and x['t'] not in gia}); Q += [dict(f='wild', L=L, q=t) for t in r.sample(Z, min(c, len(Z)))]
T = []
for l in open(M):
    s = r.choice(json.loads(l)['sessions']); D = [t for t in (s.get('dialog') or s.get('dialogue') or s.get('turns') or []) if t]; t = r.choice(D[:-1] or D); t = ' '.join((t.get('text') if isinstance(t, dict) else t).split())
    if 4 <= len(t.split()) <= 28: T.append(t)
T = r.sample(sorted(set(T) - gia), 40); d = tempfile.mkdtemp(); a, b = os.path.join(d, 'a.json'), os.path.join(d, 'b.json'); json.dump(T[:20], open(a, 'w')); subprocess.run([sys.executable, TR, a, 'it', b], check=True, capture_output=True); I = json.load(open(b))
Q += [dict(f='msc', L='it', q=I[t], en=t) for t in T[:20]] + [dict(f='msc', L='en', q=t) for t in T[20:]]; r.shuffle(Q)
json.dump([[x] for x in Q], open(OUT, 'w'), ensure_ascii=False, indent=0); print(len(Q), collections.Counter((x['f'], x['L']) for x in Q))
