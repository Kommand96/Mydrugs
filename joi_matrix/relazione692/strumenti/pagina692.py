#!/usr/bin/env python3
# Joi 6.9.2: nella pagina della 6.9.1 mette il modulo della relazione (minori692.js, relazione692.js, blocco j692_relazione) subito dopo il controllo delle crisi, nelle due strade della risposta, e le maschere della banca. Il resto della pagina non cambia. GPL-3.0.
# Uso: python3 pagina692.py <pagina 6.9.1> <uscita.html> [blocco.bin.gz]      La pagina 6.9.1 si legge soltanto. Si lavora sui byte: il browser ne accetta 2147483647.
import sys, os, base64, mmap
QUI = os.path.dirname(os.path.abspath(__file__)); LIMITE = 2147483647; nuovo = lambda *p: open(os.path.join(QUI, '..', *p), encoding='utf8').read()
def tutti(blocco):
    b64 = base64.b64encode(open(blocco, 'rb').read()).decode(); prima = lambda a, b: (a, b + a); dopo = lambda a, b: (a, a + b)
    return [prima("/* 6.9: l'insieme legge la frase prima del Brain;", nuovo('js', 'minori692.js') + nuovo('js', 'relazione692.js')),
    prima('<script type="application/octet-stream" id="j655_modello"', '<script type="application/octet-stream" id="j692_relazione" data-gz="1">' + b64 + '</script>\n'),
    ("  const meta660 = !crisi656 && !isCmd64 ? await JoiMeta.parla(text, 'it', activeConvId)", "  const rel692 = !crisi656 && !isCmd64 && !Joi654.inGioco() ? await JoiRelazione.parla(text, 'it', { nome: joiDialogo().nome, prima: () => joiMemoria65Risposta(text), scorda: scordaUtente692, altri: () => JoiMeta.parla(text, 'it', activeConvId) }).catch(e => { console.warn('relazione692', e); return null; }) : null;   // 6.9.2: subito dopo le crisi\n  const meta660 = !crisi656 && !isCmd64 && !rel692 ? await JoiMeta.parla(text, 'it', activeConvId)"),
    prima('function joiMemoria65Risposta(text) {', """// 6.9.2: «dimentica quello che ti ho raccontato di me» vale per tutte le memorie: fatti e gusti, nome, eventi. Le conversazioni restano.
function scordaUtente692() {
  if (joiMemoria65) for (const g of Object.keys(joiMemoria65.indice)) if (g.startsWith('utente|')) delete joiMemoria65.indice[g];
  semanticMemory.facts = semanticMemory.facts.filter(f => f.subject !== 'utente' && f.subjectKey !== 'utente');
  const d = joiDialogo(); d.nome = null; d.piaceri = []; d.nonPiaceri = []; d.eventi = [];
}
"""),
    dopo("  if (crisi656) { dlg = crisi656; lastDialogo = dlg; }\n", "  else if (rel692) { dlg = rel692; lastDialogo = dlg; }\n"),
    prima("  J65P.osserva(text, diag, dlg && dlg.feedbackPrecedente, 'it');", "  JoiRelazione.dopo(text, 'it', dlg && dlg.atto);   // 6.9.2\n"),
    prima("  if (!respText) { const m660 = await JoiMeta.parla(text, li.lang, activeConvId)", "  if (!respText && !Joi654.inGioco()) { const r692 = await JoiRelazione.parla(text, li.lang, { nome: joiDialogo().nome, scorda: scordaUtente692, altri: () => JoiMeta.parla(text, li.lang, activeConvId) }).catch(e => { console.warn('relazione692', e); return null; }); if (r692) { lastDialogo = r692; respText = r692.testo; } }   // 6.9.2\n"),
    prima("  respText = JoiSalute659.cauto(text, respText, li.lang, fonte658);", "  JoiRelazione.dopo(text, li.lang, lastDialogo && lastDialogo.atto);   // 6.9.2\n"),
    dopo("      if (chiuso && B.fonti[i] === iPro) continue;", "\n      if (root.JoiRelazione && root.JoiRelazione.esclusa(lingua, i)) continue;   // 6.9.2: età, «sono umana», incontri, finti ricordi…"),
    dopo("  async function costruisciBanca(lingua) {\n    await prepara();", " if (root.JoiRelazione) await root.JoiRelazione.carica().catch(e => console.warn('relazione692', e));"),
    dopo("    rsa654: Joi654.serializza(),", "\n    relazione692: JoiRelazione.serializza(),   // 6.9.2: ciò che la persona ha raccontato, se ha detto di essere minorenne"),
    prima("  Joi654.avvia(saved ? saved.rsa654 : null);", "  JoiRelazione.avvia(saved ? saved.relazione692 : null);   // 6.9.2\n"),
    prima("  semanticMemory.clear(); lastUserIntent = 'affermazione';", "  JoiRelazione.dimentica(); scordaUtente692();\n"), ("associazioni semantiche? Il genoma", "associazioni semantiche e ciò che hai raccontato di te? Il genoma"),
    prima("    ['conversazione (6.4)', lastDialogo", "    ['relazione (6.9.2)', JoiRelazione.linea()],\n"),
    ("metti('it', 'chi cosa dove quale", "metti('it', 'mandami dammi dimmi fammi raccontami chi cosa dove quale"),      # «mandami una foto» era presa per spagnolo
    ("<title>Joi 6.9.1 — ", "<title>Joi 6.9.2 — affetto sincero: dice sempre di essere un programma, ricorda ciò che le racconti, protegge chi è minorenne; "), ("<h1>🧬 Joi 6.9.1</h1>", "<h1>🧬 Joi 6.9.2</h1>")]
if __name__ == '__main__':
    A, B = sys.argv[1:3]; assert os.path.abspath(A) != os.path.abspath(B)
    with open(A, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        P = []
        for a, b in tutti(sys.argv[3] if len(sys.argv) > 3 else os.path.join(QUI, '..', 'dati', 'relazione692.bin.gz')):
            x = a.encode(); i = m.find(x); assert i >= 0, ('manca', a[:90]); assert m.find(x, i + 1) < 0, ('due volte', a[:90]); P.append((i, i + len(x), b.encode()))
        P.sort(); fine = len(m) + sum(len(b) - (j - i) for i, j, b in P); assert fine <= LIMITE, ('troppo grande', fine - LIMITE)
        with open(B, 'wb') as o:
            q = 0
            for i, j, b in P:
                while q < i: n = min(i - q, 1 << 26); o.write(m[q:q + n]); q += n
                o.write(b); q = j
            while q < len(m): n = min(len(m) - q, 1 << 26); o.write(m[q:q + n]); q += n
    print('scritto', B, os.path.getsize(B), 'byte; restano', LIMITE - os.path.getsize(B))
