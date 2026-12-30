#!/usr/bin/env python3
# Joi 6.9.5: dalla pagina della 6.9.4, i due corpi collegati: corpo fisiologico corretto, motore con energia e fatica, js/legame695.js. Il resto della pagina non cambia. GPL-3.0.
# Uso: python3 pagina695.py <pagina 6.9.4> <uscita.html> <cartella del corpo fisiologico>      La pagina 6.9.4 si legge soltanto.
# Nella cartella: joicorpo_pagina.js, risorse_corpo.js, corpo_variabili.json (omeostasi/strumenti/costruisci_corpo.sh).
import sys, os, re, base64, gzip, json, mmap, struct
QUI = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(QUI, '..', '..'); sys.path.insert(0, os.path.join(V, 'moduli693', 'strumenti'))
import pagina693 as P3
LIMITE = 2147483647; leggi = lambda *p: open(os.path.join(V, *p), encoding='utf8').read(); una = P3.una
gz = lambda b: base64.b64encode(gzip.compress(b, 9, mtime=0)); prima = lambda a, b: (a, b + a); dopo = lambda a, b: (a, a + b)
def blocco(m, id):      # (inizio, fine, compresso) del contenuto di un blocco della pagina
    a = f'<script type="application/octet-stream" id="{id}"'.encode(); i = m.find(a); assert i >= 0 and m.find(a, i + 1) < 0, id; k = m.find(b'>', i) + 1; return k, m.find(b'</script>', k), b'data-gz="1"' in m[i:k]
def blocchi(m, D):
    O = lambda n: leggi('omeostasi', 'js', n); r = open(os.path.join(D, 'risorse_corpo.js'), encoding='utf8').read(); r = re.search(r'"([A-Za-z0-9+/=]{1000,})"', r).group(1)
    T = {'j653_corpo_js': open(os.path.join(D, 'joicorpo_pagina.js'), 'rb').read(), 'j653_mappa': open(os.path.join(D, 'corpo_variabili.json'), 'rb').read(),
         'j653_js': '\n'.join(O(n) for n in ('corpo.js', 'azioni.js', 'ctcs_hrrl.js', 'se_omeostatico.js')).encode(), 'j653_worker_js': P3.operaio(O('worker_omeostasi.js')).encode(),
         'j65_motore_js': leggi('motore_c', 'wasm', 'joi_motore_pagina.js').encode(), 'j65_worker_js': leggi('joi65', 'worker_motore.js').encode(), 'j65_corpo_html': leggi('joi65', 'corpo.html').encode()}
    B = []
    for id, t in T.items():
        i, j, c = blocco(m, id); v = m[i:j].strip()
        if c: n = gz(t)
        elif b'<' in v[:200] or id.endswith('html') and not re.fullmatch(rb'[A-Za-z0-9+/=\s]+', v[:400]): n = t; assert b'</script' not in t.replace(b'<\\/script', b'')
        else: n = base64.b64encode(t)
        B.append((i, j, n, id))
    f = os.path.join(V, 'corpo695', 'dati', 'corpo.bin')
    if os.path.exists(f):      # l'agente del sé riaddestrato sul corpo corretto, dentro il blocco dei pesi piccoli della 6.9.3
        i, j, c = blocco(m, 'j693_pesi'); q = gzip.decompress(base64.b64decode(m[i:j])); k = struct.unpack('<I', q[:4])[0]; h = json.loads(q[4:4 + k]); P = {n: q[4 + k + a:4 + k + a + l] for n, (a, l) in h.items()}; assert c and list(P) == ['norme', 'iniziativa', 'corpo']
        P['corpo'] = open(f, 'rb').read(); h, b = {}, b''
        for n, v in P.items(): h[n] = [len(b), len(v)]; b += v + bytes(-len(v) % 4)
        x = json.dumps(h).encode(); x += b' ' * (-len(x) % 4); B.append((i, j, gz(struct.pack('<I', len(x)) + x + b), 'j693_pesi'))
    i, j, c = blocco(m, 'j653_risorse'); B.append((i, j, r.encode(), 'j653_risorse')); return B
TESTI = [
    ('<h1>🧬 Joi 6.9.4</h1>', '<h1>🧬 Joi 6.9.5</h1>'),
    # --- il corpo fisiologico
    dopo("    if (typeof S.alCambio === 'function') S.alCambio(m);\n", "    if (typeof JoiLegame !== 'undefined') JoiLegame.daFisiologia(m);   // 6.9.5: il corpo fisico\n"),
    dopo("  function predisponi(valori) { if (w && S.pronto) w.postMessage({ tipo: 'predisponi', valori }); }\n", "  function invia(m) { if (w && S.pronto) w.postMessage(m); }   // 6.9.5: dal corpo fisico\n"),
    ("  return { avvia, brain, predisponi, ferma,", "  return { avvia, brain, invia, predisponi, ferma,"),
    ("  function come() {\n    if (!S.pronto || !S.z)", "  function come(sforzo) {\n    if (!S.pronto || !S.z)"),
    ("    const che = DETTO[S.azione] || S.azione;\n    if (!v.length) return `Sto bene, grazie!", """    const che = DETTO[S.azione] || S.azione, f695 = sforzo && typeof JoiLegame !== 'undefined' ? JoiLegame.frase() : '';
    if (f695) return f695 + ' È un corpo simulato, ma adesso sta così. E tu, come stai?';   // 6.9.5: si è appena mossa
    if (!v.length) return `Sto bene, grazie!"""),
    ("va il (tuo )?corpo)\\b/.test(t)) return r(come());", "va il (tuo )?corpo)\\b/.test(t)) return r(come(true));"),
    dopo("if (typeof window !== 'undefined') window.Joi653 = Joi653;\n", leggi('corpo695', 'js', 'legame695.js')),
    # --- il corpo fisico
    ("function j65Movimento(nome, spinta) {", "function j65Movimento(nome, spinta, serie) {   // 6.9.5: serie = {n, da, periodo}\n  JoiLegame.stato.comando = Date.now();"),
    ("? JoiModuli.prima(text, 'it', rel692) : null;", "? JoiModuli.prima(text, 'it', rel692) || JoiLegame.prima(text, 'it', rel692) : null;"),
    ("const pm693 = JoiModuli.prima(text, li.lang, r692), q693", "const pm693 = JoiModuli.prima(text, li.lang, r692) || JoiLegame.prima(text, li.lang, r692), q693"),
    ("fisso: !!(lastDialogo && lastDialogo.mossa) ||", "fisso: !!(lastDialogo && lastDialogo.mossa) || a === 'corpo' && JoiLegame.occupata() ||"),
    ("    if (c) { spinta ? c.spinta(spinta) : c.avvia(nome); return; }", "    if (c) { spinta ? c.spinta(spinta) : c.avvia(nome, serie); return; }"),
    ("  j65UltimoMovimento = nome + (spinta", "  j65UltimoMovimento = (serie ? serie.n + ' × ' : '') + nome + (spinta"),
    ("Joi65.corpoEsito = (nome, e) => {", "Joi65.corpoEsito = (nome, e, m) => {"),
    ("  if (typeof addMsg === 'function') addMsg('sys', 'Corpo: ' + n + (e.caduta", "  const s695 = m && m.serie, dice695 = s695 ? JoiLegame.fine(nome) : null, zitta695 = !!(JoiLegame.stato.ultimo && JoiLegame.stato.ultimo.daSola);   // 6.9.5: le serie che fa da sola non riempiono la chat\n  if (typeof addMsg === 'function' && !zitta695) addMsg('sys', 'Corpo: ' + (s695 ? s695.fatte + ' × ' : '') + n + (e.caduta"),
    ("e.tempo_reale.toFixed(2).replace('.', ',') + '× il tempo reale).');\n", "e.tempo_reale.toFixed(2).replace('.', ',') + '× il tempo reale' + (m && m.J ? ', ' + (m.J / 1000).toFixed(1).replace('.', ',') + ' kJ in più che a riposo' : '') + ').');\n  if (dice695 && typeof addMsg === 'function') addMsg('ai', dice695);\n"),
    # --- le parole, la diagnostica, il salvataggio
    ("langInfo = lingua694(lingua659(lingua0, text, l => lingua0.probs && lingua0.probs[l] || 0, mlKnown), convNow && convNow.lang, text);", "langInfo = lingua695(lingua694(lingua659(lingua0, text, l => lingua0.probs && lingua0.probs[l] || 0, mlKnown), convNow && convNow.lang, text), convNow && convNow.lang, text);"),
    prima("function lingua659(li, testo, p, nota) {", """/** 6.9.5: «fai 6 squat» non è francese: un comando per il corpo è nella lingua del suo verbo */
function lingua695(li, prec, testo) {
  const l = JoiLegame.lingua(testo, prec, li.lang); if (!l || l === li.lang || /^comando/.test(li.reason || '')) return li;
  return { ...li, lang: l, name: ML_LANG_NAMES[l], confidence: Math.max(.5, li.probs && li.probs[l] || 0), reason: 'comando per il corpo in questa lingua', variant: joiDetectVariant(testo, l), ambiguous: false, candidates: [] };
}
"""),
    prima("  if (!respText) { const m660 = await JoiMeta.parla(text, li.lang, activeConvId)", "  if (!respText && !Joi654.inGioco()) { const r695 = JoiLegame.rispondi(text, li.lang); if (r695) { lastDialogo = r695; respText = r695.testo; } }   // 6.9.5: il corpo che si muove, nelle altre lingue\n"),
    ("Joi654.rispondi(text) || Joi653.rispondi(text) || joiCorpo65(text) ||", "Joi654.rispondi(text) || JoiLegame.rispondi(text) || Joi653.rispondi(text) || joiCorpo65(text) ||"),
    dopo("    ['il corpo fisiologico (6.5.3: Physiomodel, il sé omeostatico, CTCS-HRRL)', Joi653.linea()],\n", "    ['i due corpi insieme (6.9.5: energia, fatica, respiro)', JoiLegame.linea()],\n"),
    dopo("    omeostasi653: Joi653.serializza(),   // 6.5.3: le reti di CTCS-HRRL (il corpo riparte dal suo stato di riposo)\n", "    legame695: JoiLegame.serializza(),   // 6.9.5: la fatica dei muscoli, con l'ora\n"),
    prima("  Joi653.avvia(saved && saved.genome && !genomeMigrated ? saved.omeostasi653 : null);   // 6.5.3: il corpo fisiologico\n", "  JoiLegame.avvia(saved && saved.legame695);   // 6.9.5\n"),
]
def tutti(m, D):
    i = m.find(b'<title>'); j = m.find(b'</title>', i); titolo = m[i:j].decode(); assert 'Joi 6.9.4 — ' in titolo
    return TESTI + [(titolo, titolo.replace('Joi 6.9.4 — ', 'Joi 6.9.5 — il corpo che si muove e quello che respira sono collegati; '))], blocchi(m, D)
if __name__ == '__main__':
    A, B, D = sys.argv[1:4]; assert os.path.abspath(A) != os.path.abspath(B)
    with open(A, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        q, P = tutti(m, D); err = []
        for a, b in q:
            x = a.encode(); i = m.find(x); n = 0 if i < 0 else 1 + (m.find(x, i + 1) >= 0)
            if n != 1: err.append((n, a[:110])); continue
            P.append((i, i + len(x), b.encode(), a))
        assert not err, err
        P.sort(key=lambda p: (p[0], p[1])); assert all(P[k][1] <= P[k + 1][0] for k in range(len(P) - 1)), 'si sovrappongono'
        fine = len(m) + sum(len(b) - (j - i) for i, j, b, _ in P); assert fine <= LIMITE, ('troppo grande', fine - LIMITE)
        with open(B, 'wb') as o:
            q = 0
            for i, j, b, _ in P:
                while q < i: n = min(i - q, 1 << 26); o.write(m[q:q + n]); q += n
                o.write(b); q = j
            while q < len(m): n = min(len(m) - q, 1 << 26); o.write(m[q:q + n]); q += n
    print('scritto', B, os.path.getsize(B), 'byte; restano', LIMITE - os.path.getsize(B))
