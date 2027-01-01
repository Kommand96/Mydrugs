import sys, os, struct, subprocess, numpy as np; Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, Q + '/../strumenti'); import impara_modello as I
prog, rete, *ff = sys.argv[1:]; righe = [r for f in ff for r in open(f) if r.count('|') == 1 and len(r.split('|')[0].split()) == 44 and len(r.split('|')[1].split()) == 16]; C = np.array([[float(z) for z in l.split()] for l in subprocess.run([prog, rete], input=''.join(righe), capture_output=True, text=True).stdout.splitlines()])
R = I.leggi(ff, 0, 10 ** 9); b = open(rete, 'rb').read(); _, K, H, NU = struct.unpack('<4i', b[:16]); w = np.frombuffer(b, 'f4', offset=16); p = 0; P = np.zeros((len(R), NU))
def prendi(*f):
    global p; n = int(np.prod(f)); a = w[p:p + n].reshape(f).astype('f8'); p += n; return a
for t in (0, 1):
    n = int(prendi(1)[0]); mx, sx, my, sy = prendi(n), prendi(n), prendi(NU), prendi(NU); s = R[:, 2] == t; X = (I.ingressi(R[s])[t] - mx) / sx; Z = 0
    for k in range(K): A, a, B, c, E, e = prendi(H, n), prendi(H), prendi(H, H), prendi(H), prendi(NU, H), prendi(NU); z = np.tanh(np.tanh(X @ A.T + a) @ B.T + c) @ E.T + e; z[:, 1:] = z[:, 1:] * sy[1:] + my[1:]; Z = Z + z / K
    P[s] = np.column_stack([1 / (1 + np.exp(-Z[:, 0])), np.exp(Z[:, 1]) - .1, np.exp(Z[:, 2]) - .002, np.exp(Z[:, 3]) - .3, np.exp(Z[:, 4])] + [np.maximum(0, np.exp(Z[:, 5 + i]) - 1) for i in range(7)] + [Z[:, 12]])
print(len(R), 'movimenti; differenza massima C++ − Python per uscita:', np.abs(C - P).max(0).round(6).tolist())
