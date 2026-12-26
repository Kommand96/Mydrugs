#!/usr/bin/env python3
# Joi 6.8: innesta nella pagina della 6.7 la rete del grafo (grafo680.js), il filo del discorso riaddestrato, la riscrittura di «lì» e il ripasso delle conversazioni nel Brain nuovo. GPL-3.0.
# Uso: python3 pagina680.py <pagina 6.7> <uscita.html>      La pagina 6.7 si legge soltanto. Si lavora sui byte: la pagina passa i due miliardi di byte e il browser ne accetta 2147483647.
import sys, os, base64, mmap, json
QUI = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(QUI, '..', *p); LIMITE = 2147483647; b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
def tutti():
    rd = lambda f: open(D('js', f), encoding='utf8').read(); I = [tuple(x) for v in json.load(open(D('strumenti', 'innesti680.json'))).values() for x in v]
    I += [
    ("/* Joi 6.5.9 — salute659.js", rd('grafo680.js') + "/* Joi 6.5.9 — salute659.js"),
    ("let genomeMigrated = false, brainRicreato651 = false;\n", rd('ripasso680.js') + "let genomeMigrated = false, brainRicreato651 = false;\n"),
    ("    activeConvId = saved.activeConvId && conversations[saved.activeConvId] ? saved.activeConvId : null;\n", "    activeConvId = saved.activeConvId && conversations[saved.activeConvId] ? saved.activeConvId : null;\n    if (brainRicreato651 || genomeMigrated) ripassa680(brain, conversations, activeConvId);   // 6.8: il Brain nuovo rilegge le conversazioni salvate\n"),
    ("' · ricreato: il salvataggio aveva un Brain più piccolo'", "' · ricreato: il salvataggio aveva un Brain più piccolo' + (ripassati680 ? ', ha riletto ' + ripassati680 + ' messaggi' : '')"),
    (".then(() => JoiFilo.prepara())", ".then(() => JoiFilo.prepara()).then(() => JoiGrafo.prepara())"),
    ("    ['filo del discorso (6.7: domande di seguito)', JoiFilo.linea()],\n", "    ['filo del discorso (6.7, riaddestrato nella 6.8: domande di seguito)', JoiFilo.linea()],\n    ['rete del grafo (6.8: sceglie la riga dei fatti che risponde)', JoiGrafo.linea()],\n"),
    ("Mintaka (CC BY 4.0) e Hannah-Datasets (CC BY 4.0). Nella pagina ci sono solo i pesi.\n", "Mintaka (CC BY 4.0) e Hannah-Datasets (CC BY 4.0). Dalla 6.8 anche CANARD di A. Elgohary, D. Peskov e J. Boyd-Graber (2019), CC BY-SA 4.0: conversazioni vere. Nella pagina ci sono solo i pesi.\n"),
    ("<title>Joi 6.7 — ", "<title>Joi 6.8 — risponde leggendo nel grafo dei fatti e capisce meglio le domande di seguito; "),
    ('<script type="application/octet-stream" id="j660_esperienza"', '<script type="application/octet-stream" id="j680_grafo" data-gz="1">' + b64(D('dati', 'grafo680.bin.gz')) + '</script>\n<script type="application/octet-stream" id="j660_esperienza"')]
    return I
def main():
    f = open(sys.argv[1], 'rb'); h = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ); mal = []; R = []
    for a, b in tutti():
        a, b = a.encode(), b.encode(); i = h.find(a)
        if i < 0 or h.find(a, i + 1) >= 0: mal.append(f'trovato {0 if i < 0 else "più di una"} volta: {a[:100]!r}')
        else: R.append((i, i + len(a), b))
    t = b'id="j670_filo" data-gz="1">'; i = h.find(t)      # i pesi del filo si cambiano al loro posto
    if i < 0 or h.find(t, i + 1) >= 0: mal.append('blocco del filo non trovato')
    else: R.append((i + len(t), h.find(b'</script>', i), b64(D('dati', 'filo680.bin.gz')).encode()))
    R.sort()
    for x, y in zip(R, R[1:]):
        if x[1] > y[0]: mal.append(f'sostituzioni sovrapposte: {x[2][:80]!r} e {y[2][:80]!r}')
    n = len(h) + sum(len(t) - (b - a) for a, b, t in R)
    if n > LIMITE: mal.append(f'troppo grande: {n}')
    if mal: print('NIENTE SCRITTO:\n - ' + '\n - '.join(mal)); return 2
    with open(sys.argv[2], 'wb') as o:
        p = 0
        for a, b, t in R + [(len(h), len(h), b'')]:
            while p < a: c = h[p:min(a, p + (8 << 20))]; o.write(c); p += len(c)
            p = b; o.write(t)
    print('scritto', sys.argv[2], n, 'byte; restano', LIMITE - n); return 0 if os.path.getsize(sys.argv[2]) == n else 3
if __name__ == '__main__': sys.exit(main())
