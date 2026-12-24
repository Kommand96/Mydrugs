#!/usr/bin/env python3
# Joi 6.5.7: conoscenze avanzate in sette lingue (MixtureVitae/Wikipedia, ConceptNet, SFT). GPL-3.0.
# Innesta nella pagina della 6.5.6 js/sapere657.js, i dati j657_* e i punti d'ingresso nei due rami. Il nuovo modulo va davanti alla memoria della 6.0,
# che resta quando la fiducia è sotto la soglia. Uso: python3 sapere657.py <pagina 6.5.6> <cartella esportata> <uscita.html>
import sys, os, base64
SEDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']
rd = lambda p: open(p, encoding='utf-8').read()
def main():
    h, cart, usc = rd(sys.argv[1]), sys.argv[2], sys.argv[3]; mal = []
    def rep(a, b):
        nonlocal h
        n = h.count(a)
        if n != 1: mal.append(f'trovato {n} volte: {a[:90]!r}')
        else: h = h.replace(a, b)
    rep('function renderDiag(d) {', rd(os.path.join(SEDE, 'js', 'crisi657.js')) + rd(os.path.join(SEDE, 'js', 'sapere657.js')) + '''
// 6.5.7: conoscenze avanzate; sotto la soglia di fiducia risponde la memoria della 6.0
async function joiSapere657(text, l, soloSeChiesto = false) {
  try { const r = await JoiSapere.rispondi(text, l, { soloNominato: soloSeChiesto }); if (r && r.testo) return Object.assign(r, { answered: true, lang: l, subject: r.ambito || r.tipo, article: r.titolo || '', title: r.titolo || r.tipo }); }
  catch (e) { console.warn('sapere657', e); }
  return null;
}
// CC BY-SA 4.0: titolo e indirizzo dell'articolo sotto la risposta
function mostraFonte657(testo) {
  const r = JoiSapere.stato.usato; if (!r || !r.url || !testo.includes(r.inizio)) return; const v = document.querySelectorAll('#chat .msg.ai'), e = v[v.length - 1]; if (!e) return;
  const d = document.createElement('div'), a = document.createElement('a'); d.className = 'langNote'; a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Wikipedia: ' + r.titolo; d.append('📖 ', a, ' · CC BY-SA 4.0'); e.appendChild(d);
}
function renderDiag(d) {''')
    rep("    ['ascolto (6.5.6: ambito psicologico e crisi, 7 lingue)', JoiPsi.linea()],", "    ['ascolto (6.5.6: ambito psicologico e crisi, 7 lingue)', JoiPsi.linea()],\n    ['conoscenze avanzate (6.5.7: Wikipedia da MixtureVitae, concetti di ConceptNet, SFT, 7 lingue)', JoiSapere.linea()],")
    # pannello «ragionamento»: la spiegazione della 6.0 leggeva campi che il nuovo modulo non ha
    rep("    else lines.push('Memoria di Joi: argomento «'", "    else if (!k.frame) lines.push(k.titolo ? 'Conoscenze avanzate (6.5.7): articolo «' + k.titolo + '»' + (k.subject ? ' (' + (JOI_SUBJECTS_IT[k.subject] || k.subject) + ')' : '') + ' · vicinanza ' + k.s.toFixed(2) + (k.domanda ? ' · si chiede: ' + k.domanda : '') + (k.concetti && k.concetti.length ? ' · concetti di ConceptNet: ' + k.concetti.join(', ') : '') + '.' : 'Parole (ConceptNet): ' + (k.subject || '') + '.');\n    else lines.push('Memoria di Joi: argomento «'")
    # ramo italiano
    # domande aperte: il mondo della 6.4 tiene i sì/no; se l'argomento è nominato e c'è un articolo, risponde l'articolo
    rep("(r.tipo === 'sn' || r.fiducia >= 0.45)) { mondoR = r; lastMondo = r; } }", "(r.tipo === 'sn' || r.fiducia >= 0.45) && (r.tipo === 'sn' || !await joiSapere657(text, 'it', true))) { mondoR = r; lastMondo = r; } }")
    rep("try { const k = await joiKnowledge6(text, 'it'); if (k)", "try { const k = await joiSapere657(text, 'it') || await joiKnowledge6(text, 'it'); if (k)")
    # «sinonimi di felice», «come si dice…»: domande sulle parole, non sentimenti
    rep("    try { dlg = Joi654.rispondi(text) ||", "    try { dlg = JoiSapere.diParole(text) ? null : Joi654.rispondi(text) ||")
    rep("    if (!dlg || dlg.atto === 'empatia') {   // 6.5.6", "    if (!JoiSapere.diParole(text) && (!dlg || dlg.atto === 'empatia')) {   // 6.5.6")
    rep("const kbIntent = (lastUserIntent === 'domanda' || lastUserIntent === 'richiesta')", "const kbIntent = (lastUserIntent === 'domanda' || lastUserIntent === 'richiesta' || JoiSapere.chiede(text))")
    rep("      const dlg = joiDialogo().risposta(text, { lingua: li.lang,", "      const dlg = JoiSapere.diParole(text) ? null : joiDialogo().risposta(text, { lingua: li.lang,")
    rep("const a656 = !dlg || dlg.atto === 'empatia' ?", "const a656 = !JoiSapere.diParole(text) && (!dlg || dlg.atto === 'empatia') ?")
    # altre lingue
    rep("if (r && r.testo && (r.tipo === 'sn' || r.fiducia >= 0.25)) { respText = r.testo; lastMondo = r; }", "const k657 = !r || r.tipo !== 'sn' ? await joiSapere657(text, li.lang, true) : null;   // 6.5.7: domande aperte su un argomento nominato\n        if (k657) { lastKnowledge = { kind: 'kb', ...k657 }; respText = k657.sentences.join(' '); }\n        else if (r && r.testo && (r.tipo === 'sn' || r.fiducia >= 0.25)) { respText = r.testo; lastMondo = r; }")
    rep("      const k = await joiKnowledge6(text, li.lang, lastUserIntent !== 'domanda');", "      const k = (lastUserIntent === 'domanda' || JoiSapere.chiede(text) ? await joiSapere657(text, li.lang) : null) || await joiKnowledge6(text, li.lang, lastUserIntent !== 'domanda');")
    # «explain…», «háblame de…»: richieste senza punto interrogativo, prima della conversazione
    rep("if (sftX && sftX.fiducia && (lastUserIntent !== 'domanda' ||", "if (sftX && sftX.fiducia && !JoiSapere.chiede(text) && (lastUserIntent !== 'domanda' ||")
    n = h.count("  addMsg('ai', respText);\n")
    if n != 2: mal.append(f'addMsg trovato {n} volte')
    h = h.replace("  addMsg('ai', respText);\n", "  addMsg('ai', respText); mostraFonte657(respText);\n")
    rep('<title>Joi 6.5.4 — ', '<title>Joi 6.5.7 — le conoscenze avanzate (MixtureVitae, ConceptNet, SFT) in sette lingue; ')
    if mal: print('NIENTE SCRITTO:\n - ' + '\n - '.join(mal)); return 2
    blocco = lambda i, p: f'<script type="application/octet-stream" id="{i}" data-gz="1">{base64.b64encode(open(p, "rb").read()).decode()}</script>\n'
    dati = blocco('j657_modello', os.path.join(cart, 'modello.bin.gz'))
    for L in LINGUE: dati += blocco('j657_concetti_' + L, os.path.join(cart, f'concetti_{L}.json.gz')) + blocco('j657_parole_' + L, os.path.join(cart, f'parole_{L}.json.gz')) + blocco('j657_banca_' + L, os.path.join(cart, f'banca_{L}.json.gz')) + blocco('j657_vett_' + L, os.path.join(cart, f'vettori_{L}.bin.gz'))
    rep('<script type="application/octet-stream" id="j656_modello"', dati + '<script type="application/octet-stream" id="j656_modello"')
    if mal: print('NIENTE SCRITTO:\n - ' + '\n - '.join(mal)); return 2
    open(usc, 'w', encoding='utf-8').write(h); print('scritto', usc, len(h.encode()), 'byte'); return 0
sys.exit(main())
