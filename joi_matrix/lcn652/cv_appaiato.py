# Confronto appaiato tra reti sulla validazione incrociata dello sviluppo (GPL-3.0): differenza media di log-verosimiglianza
# per passaggio rispetto alla prima rete, con il suo errore standard. Uso: python3 cv_appaiato.py car_rif.json car_a.json [...]
import json, sys, importlib.util, numpy as np
s = importlib.util.spec_from_file_location('v', __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'valuta.py')); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
def riga_ll(rows, th):
    out = []
    for b, cand, base, f, has, ci in rows:
        z = base + np.where(has, th[b] * f + np.array([th[v.NL + v.slot(b, cc)] for cc in cand]), 0.0)
        mz = z.max(); out.append(z[ci] - mz - np.log(np.exp(z - mz).sum()))
    return np.array(out)
def cv(fn):
    R = json.load(open(fn)); dev = v.prepara(R['dev'], R['counts'], R['m'], 0.05); B = len(dev) // 10
    ll = np.zeros(len(dev))
    for p in (0, 1):
        tr = [r for i, r in enumerate(dev) if (i // B) % 2 == p]; idx = [i for i in range(len(dev)) if (i // B) % 2 != p]
        ll[idx] = riga_ll([dev[i] for i in idx], v.adatta(tr))
    return ll
ref = cv(sys.argv[1]); print('rif', sys.argv[1].split('/')[-1], round(ref.mean(), 4))
for fn in sys.argv[2:]:
    x = cv(fn); d = x - ref; print(fn.split('/')[-1], round(x.mean(), 4), 'diff', round(d.mean(), 4), '± es', round(d.std(ddof=1) / np.sqrt(len(d)), 4))
