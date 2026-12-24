# Caratteristiche del codificatore di Joi 6.5.5 (stesse regole in sft/js/sft655.js; vedi prove/parita.js).
# Testo -> minuscole, senza accenti (NFD senza segni combinanti), apostrofi unificati;
# gettoni = parole ([lettere/cifre]+ con apostrofi interni) ed emoji (un gettone per carattere);
# caratteristiche = parole, coppie di parole consecutive, n-grammi di caratteri (3 e 4) delle parole con bordi < >.
# Hash FNV-1a a 32 bit sulle unità UTF-16 (come in JavaScript), modulo D.
import unicodedata, re, math
import numpy as np

D_BIT = 18
D = 1 << D_BIT
APO = str.maketrans({'\u2019': "'", '\u2018': "'", '`': "'", '\u00b4': "'"})

def e_emoji_cp(cp):
    return 0x2600 <= cp <= 0x27BF or 0x1F000 <= cp <= 0x1FAFF

def normalizza(s):
    s = s.translate(APO).lower()
    s = unicodedata.normalize('NFD', s)
    return ''.join(ch for ch in s if not unicodedata.combining(ch))

def e_alnum(ch):
    return ch.isalnum()   # in JS: /[\p{L}\p{N}]/u

def gettoni(s):
    s = normalizza(s)
    out = []; cur = []
    n = len(s); i = 0
    while i < n:
        ch = s[i]
        if e_alnum(ch):
            cur.append(ch)
        elif ch == "'" and cur and i + 1 < n and e_alnum(s[i + 1]):
            cur.append(ch)
        else:
            if cur: out.append(''.join(cur)); cur = []
            if e_emoji_cp(ord(ch)): out.append(ch)
        i += 1
    if cur: out.append(''.join(cur))
    return out

def fnv(s):
    h = 0x811c9dc5
    b = s.encode('utf-16-le')
    for k in range(0, len(b), 2):
        h ^= b[k] | (b[k + 1] << 8)
        h = (h * 16777619) & 0xffffffff
    return h

_cache_tok = {}
def _hash_gettone(t):
    r = _cache_tok.get(t)
    if r is None:
        r = [fnv('w|' + t) % D]
        if len(t) > 1 and not e_emoji_cp(ord(t[0])):
            w = '<' + t + '>'
            for n in (3, 4):
                for k in range(len(w) - n + 1):
                    r.append(fnv('c|' + w[k:k + n]) % D)
        if len(_cache_tok) < 3_000_000: _cache_tok[t] = r
    return r

_cache_big = {}
def _hash_coppia(a, b):
    k = a + ' ' + b
    r = _cache_big.get(k)
    if r is None:
        r = fnv('b|' + k) % D
        if len(_cache_big) < 5_000_000: _cache_big[k] = r
    return r

def caratteristiche(s, max_gettoni=60):
    g = gettoni(s)[:max_gettoni]
    f = []
    for t in g: f.extend(_hash_gettone(t))
    for a, b in zip(g, g[1:]): f.append(_hash_coppia(a, b))
    return f

def matrice(testi):
    """CSR (indptr, indices, data) con peso 1/sqrt(n) per riga; testo vuoto -> riga vuota."""
    import scipy.sparse as sp
    ind = []; ptr = [0]
    for t in testi:
        f = caratteristiche(t) if t else []
        ind.extend(f); ptr.append(len(ind))
    ind = np.asarray(ind, dtype=np.int32); ptr = np.asarray(ptr, dtype=np.int64)
    n = np.diff(ptr)
    dat = np.repeat(1.0 / np.sqrt(np.maximum(n, 1)), n).astype(np.float32)
    M = sp.csr_matrix((dat, ind, ptr), shape=(len(testi), D))
    M.sum_duplicates()
    return M
