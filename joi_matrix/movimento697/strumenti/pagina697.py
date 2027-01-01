#!/usr/bin/env python3
# Joi 6.9.7: dalla pagina della 6.9.6, il PMC (corpo libero che si muove di sua iniziativa), gli occhi, il motore a 100 Hz. Il resto della pagina non cambia. GPL-3.0.
# Uso: python3 pagina697.py <pagina 6.9.6> <uscita.html> [rete della previsione]      La pagina 6.9.6 si legge soltanto.
import sys, os, base64, mmap
QUI = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(QUI, '..', '..'); sys.path[:0] = [QUI, os.path.join(V, 'decisione696', 'strumenti'), os.path.join(V, 'moduli693', 'strumenti'), os.path.join(V, 'corpo695', 'strumenti')]
import pagina693 as P3, pagina695 as P5, pagina696 as P6, componi697 as C
leggi, LIMITE, prima, dopo = P5.leggi, P5.LIMITE, P5.prima, P5.dopo
def tratto(m, a, b, nuovo):      # dal testo a (compreso) al testo b (escluso)
    a, b = a.encode(), b.encode(); i = m.find(a); assert i >= 0 and m.find(a, i + 1) < 0, a[:80]; j = m.find(b, i); assert j > 0; return i, j, nuovo.encode()
def pezzo(s, a, b): i = s.index(a); return s[i:s.index(b, i)]
VEDE = "JoiVede.rispondi(text, %s, joiScheda697, joiApri697)"
TESTI = [
    ('<h1>🧬 Joi 6.9.6</h1>', '<h1>🧬 Joi 6.9.7</h1>'),
    # --- la vista entra nei neuroni del Brain (a occhi spenti non cambia nulla)
    ("    const rec = this.N.ricorrenza(sPrev);\n    for (let i = 0; i < this.d; i++) pre[i] = (this.recGain * rec[i] + xHidden[i] + this.ctxGain * context[i]) / Math.sqrt(3);",
     "    const rec = this.N.ricorrenza(sPrev), vista697 = typeof JoiVede !== 'undefined' ? JoiVede.spinta(this) : null;   // 6.9.7: ciò che vede adesso; null a occhi spenti\n    for (let i = 0; i < this.d; i++) pre[i] = (this.recGain * rec[i] + xHidden[i] + this.ctxGain * context[i] + (vista697 ? vista697[i] : 0)) / Math.sqrt(3);"),
    # --- a parole
    ("? JoiModuli.prima(text, 'it', rel692) || JoiLegame.prima(text, 'it', rel692) : null;", "? JoiModuli.prima(text, 'it', rel692) || joiVede697(text, 'it', rel692) || JoiLegame.prima(text, 'it', rel692) : null;"),
    ("const pm693 = JoiModuli.prima(text, li.lang, r692) || JoiLegame.prima(text, li.lang, r692), q693", "const pm693 = JoiModuli.prima(text, li.lang, r692) || joiVede697(text, li.lang, r692) || JoiLegame.prima(text, li.lang, r692), q693"),
    dopo("    ['i due corpi insieme (6.9.5: energia, fatica, respiro)', JoiLegame.linea()],\n", "    ['gli occhi (6.9.7: la stanza simulata, mai una fotocamera)', JoiVede.linea()],\n    ['il movimento (6.9.7: PMC, CMC, 100 passi al secondo)', joiMoto697()],\n"),
]
AGGIUNTA = """
// 6.9.7: la scheda del corpo vista dalla chat
const joiScheda697 = () => { const f = document.querySelector('.j65Vista[data-s="corpo"] iframe'); return f && f.contentWindow && f.contentWindow.joiCorpo || null; }, joiApri697 = () => j65Apri('corpo');
/** domande su ciò che vede e «vai alla finestra»: dopo le crisi e la relazione, come i comandi per il corpo; e una cosa nominata mentre si parla si guarda */
function joiVede697(testo, l, altro) {
  if (altro && /minore|crisi|salute|scorda|congedo|limite/.test(altro.atto || '')) return null; const r = JoiVede.rispondi(testo, l, joiScheda697, joiApri697); if (r) JoiLegame.stato.comando = Date.now(); else JoiVede.nominata(testo, l, joiScheda697); return r;
}
function joiMoto697() {
  const c = joiScheda697(), v = c && c.stato().vita; if (!v || !v.attiva) return 'fermo: il corpo si accende con la scheda «Corpo in movimento»'; const n = (x, d) => x.toFixed(d).replace('.', ',');
  return `${v.cammina ? 'cammina' : 'in piedi'}, ${n(v.hz, 0)} passi del motore al secondo (${n(v.ms, 1)} ms l'uno, motore ${Joi65.motore}), ${v.fatti} movimenti di sua iniziativa o chiesti, ${v.cadute} cadute${v.ultimo ? '; ' + v.ultimo : ''}`;
}
"""
if __name__ == '__main__':
    A, B = sys.argv[1:3]; rete = sys.argv[3] if len(sys.argv) > 3 else os.path.join(V, 'movimento697', 'dati', 'previsione697.bin'); assert os.path.abspath(A) != os.path.abspath(B)
    with open(A, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        i = m.find(b'<title>'); t = m[i:m.find(b'</title>', i)].decode(); assert 'Joi 6.9.6 — ' in t; P, err = [], []
        for a, b in TESTI + [(t, t.replace('Joi 6.9.6 — ', 'Joi 6.9.7 — si muove da sola e vede; '))]:
            x = a.encode(); i = m.find(x); n = 0 if i < 0 else 1 + (m.find(x, i + 1) >= 0)
            if n != 1: err.append((n, a[:110])); continue
            P.append((i, i + len(x), b.encode()))
        assert not err, err
        J = leggi('joi65', 'joi65.js'); P.append(tratto(m, '  let wURL = null;\n  function workerURL() {', '  async function scarica(id, nome) {', pezzo(J, '  let wURL = null', '  async function scarica(id, nome) {')))
        a = '  return { bin, json, url, workerURL, scarica,'; P.append(tratto(m, a, ' ultimo: null, corpoEsito', '  return { bin, json, url, workerURL, occhiURL, scarica,'))
        L = leggi('corpo695', 'js', 'legame695.js'); fine = "if (typeof window !== 'undefined') window.JoiLegame = JoiLegame;"; vede = leggi('movimento697', 'js', 'vede697.js').replace("'use strict';\n", '')
        P.append(tratto(m, '// ---- Joi 6.9.5: il legame fra i due corpi di Joi', fine, vede + "if (typeof window !== 'undefined') window.JoiVede = JoiVede;\n" + AGGIUNTA + L[:L.index(fine)]))
        O = lambda n: leggi('omeostasi', 'js', n)
        for id, testo in {'j653_js': '\n'.join(O(n) for n in ('corpo.js', 'azioni.js', 'ctcs_hrrl.js', 'se_omeostatico.js')).encode(), 'j653_worker_js': P6.operaio().encode(), 'j65_motore_js': C.binario('motore_c', 'wasm', 'joi_motore_pagina.js'), 'j65_worker_js': leggi('joi65', 'worker_motore.js').encode(), 'j65_corpo_html': C.corpo().encode()}.items():
            i, j, c = P5.blocco(m, id); P.append((i, j, P5.gz(testo) if c else base64.b64encode(testo)))
        i, j, c = P5.blocco(m, 'j696_js'); import gzip; g = gzip.decompress(base64.b64decode(m[i:j])).decode(); k = g.index('// Joi 6.9.6 — ard696.js'); q = "})(typeof self !== 'undefined' ? self : globalThis);"; ard = leggi('decisione696', 'js', 'ard696.js'); e = g.index(q, k) + len(q); g = g[:k] + ard[:ard.index(q) + len(q)] + g[e:]; assert c and 'premioMoto' in g; P.append((i, j, P5.gz(g.encode())))
        a = b'<script type="application/octet-stream" id="j655_modello"'; i = m.find(a); assert i >= 0 and m.find(a, i + 1) < 0; P.append((i, i, C.nuovi(rete)))
        P.sort(); assert all(P[k][1] <= P[k + 1][0] for k in range(len(P) - 1)), 'si sovrappongono'
        fine = len(m) + sum(len(b) - (j - i) for i, j, b in P); assert fine <= LIMITE, ('troppo grande', fine - LIMITE)
        with open(B, 'wb') as o:
            q = 0
            for i, j, b in P + [(len(m), len(m), b'')]:
                while q < i: n = min(i - q, 1 << 26); o.write(m[q:q + n]); q += n
                o.write(b); q = j
    print('scritto', B, os.path.getsize(B), 'byte; restano', LIMITE - os.path.getsize(B))
