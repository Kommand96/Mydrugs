#!/usr/bin/env python3
# Joi 7.0: nella pagina della 6.9.2 mette il grafo di sinergia (sinergia700.js e il blocco j700_grafo): parla subito prima che la risposta sia mostrata, nelle due strade, e impara dai pollici. Il resto della pagina non cambia. GPL-3.0.
# Uso: python3 pagina700.py <pagina 6.9.2> <uscita.html> [blocco.json.gz]      La pagina 6.9.2 si legge soltanto.
import sys, os, base64, mmap
QUI = os.path.dirname(os.path.abspath(__file__)); LIMITE = 2147483647; nuovo = lambda *p: open(os.path.join(QUI, '..', *p), encoding='utf8').read()
def tutti(blocco):
    b64 = base64.b64encode(open(blocco, 'rb').read()).decode(); prima = lambda a, b: (a, b + a); dopo = lambda a, b: (a, a + b)
    seduta = "{ const s = JoiPsi._sedute.get(activeConvId); return !!(s && s.attiva); }"
    return [prima("/* 6.9: l'insieme legge la frase prima del Brain;", nuovo('js', 'sinergia700.js') + "/** 7.0: l'ultima frase di Joi in questa conversazione */\nfunction prima700() { const v = document.querySelectorAll('#chat .msg.ai'), u = v[v.length - 1]; return u && u.firstChild ? u.firstChild.textContent : ''; }\n"),
    prima('<script type="application/octet-stream" id="j655_modello"', '<script type="application/octet-stream" id="j700_grafo" data-gz="1">' + b64 + '</script>\n'),
    # italiano: il ramo è già scelto; il grafo può prendere il posto soltanto dei rami deboli
    prima("  respText = JoiSalute659.cauto(text, respText, 'it', fonte658);   // 6.5.9", """  if (!(lastKnowledge && lastKnowledge.kind !== 'kb') && JoiSalute659.cauto(text, respText, 'it', fonte658) === respText) {   // 7.0: il grafo di sinergia (mai sopra crisi, salute, relazione, ricordi, comandi e conti)
    const g700 = await JoiSinergia.scrivi(text, 'it', { risposta: respText, tipo: smKind, atto: dlg && dlg.atto, seduta: seduta700, minore: JoiRelazione._S.minore, prima: prima700() }).catch(e => { console.warn('sinergia700', e); return null; });
    if (g700) { respText = g700.testo; smKind = lastSmKind = 'sinergia'; respRegister = 'naturale'; lastDialogo = g700; lastKnowledge = null; mondoR = null; }
  }
"""),
    prima("  const isCmd64 = !!(lastReasoning && lastReasoning.isJoiCommand);", "  const seduta700 = (() => " + seduta + ")();   // 7.0: l'ascolto era già cominciato prima di questo messaggio\n"),
    # altre lingue
    prima("  respText = JoiSalute659.cauto(text, respText, li.lang, fonte658);   // 6.5.9", """  if (Lingue64 && Lingue64.lingue.includes(li.lang) && JoiSalute659.cauto(text, respText, li.lang, fonte658) === respText) {   // 7.0: dove la salute mette o cambia una parola, il grafo non parla
    const vuota = respText.includes(mlReplyText(li.lang, li.variant && li.variant.determined ? li.variant.code : null, 'lead'));
    const tipo = lastDialogo ? 'dialogo' : lastKnowledge && lastKnowledge.kind === 'kb' ? 'knowledge' : lastMondo670 !== lastMondo && lastMondo ? 'mondo' : sftX && respText === sftX.testo ? 'sft' : vuota ? 'debole' : 'altro';
    const g700 = await JoiSinergia.scrivi(text, li.lang, { risposta: respText, tipo, atto: lastDialogo && lastDialogo.atto, seduta: seduta700, minore: JoiRelazione._S.minore, prima: prima700() }).catch(e => { console.warn('sinergia700', e); return null; });
    if (g700) { respText = g700.testo; lastDialogo = g700; lastKnowledge = null; lastMondo = lastMondo670; }
  }
"""),
    prima("  const lastMondo670 = lastMondo;", "  const seduta700 = (() => " + seduta + ")();   // 7.0\n"),
    dopo("        externalFeedback.set(text, value);", " JoiSinergia.voto(text, value);   // 7.0: le preferenze si imparano dai pollici\n"),
    dopo("    rsa654: Joi654.serializza(),", "\n    sinergia700: JoiSinergia.serializza(),   // 7.0: le preferenze imparate dai pollici"),
    prima("  Joi654.avvia(saved ? saved.rsa654 : null);", "  JoiSinergia.avvia(saved ? saved.sinergia700 : null);   // 7.0\n"),
    prima("  semanticMemory.clear(); lastUserIntent = 'affermazione';", "  JoiSinergia.dimentica();\n"),
    prima("    ['relazione (6.9.2)', JoiRelazione.linea()],", "    ['grafo di sinergia (7.0)', JoiSinergia.linea()],\n"),
    ("<title>Joi 6.9.2 — ", "<title>Joi 7.0 — il grafo di sinergia scrive la risposta quando le altre parti sono incerte; "), ("<h1>🧬 Joi 6.9.2</h1>", "<h1>🧬 Joi 7.0</h1>")]
if __name__ == '__main__':
    A, B = sys.argv[1:3]; assert os.path.abspath(A) != os.path.abspath(B)
    with open(A, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        P = []
        for a, b in tutti(sys.argv[3] if len(sys.argv) > 3 else os.path.join(QUI, '..', 'dati', 'grafo700.json.gz')):
            x = a.encode(); i = m.find(x); assert i >= 0, ('manca', a[:90]); assert m.find(x, i + 1) < 0, ('due volte', a[:90]); P.append((i, i + len(x), b.encode()))
        P.sort(); fine = len(m) + sum(len(b) - (j - i) for i, j, b in P); assert fine <= LIMITE, ('troppo grande', fine - LIMITE)
        with open(B, 'wb') as o:
            q = 0
            for i, j, b in P:
                while q < i: n = min(i - q, 1 << 26); o.write(m[q:q + n]); q += n
                o.write(b); q = j
            while q < len(m): n = min(len(m) - q, 1 << 26); o.write(m[q:q + n]); q += n
    print('scritto', B, os.path.getsize(B), 'byte; restano', LIMITE - os.path.getsize(B))
