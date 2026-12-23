#!/usr/bin/env python3
# Joi 6.5.8: fatti precisi (Wikidata), risposte di persone (Aya, OASST2), emozioni più sfumate (GoEmotions), in sette lingue. GPL-3.0.
# Innesta nella pagina della 6.5.7 i moduli di js/ e i dati j658_*. Uso: python3 vere658.py <pagina 6.5.7> <cartella esportata> <uscita.html> [cartella col nuovo codificatore delle conoscenze]
import sys, os, base64, re
SEDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); LINGUE = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; rd = lambda p: open(p, encoding='utf-8').read()
def main():
    h, cart, usc = rd(sys.argv[1]), sys.argv[2], sys.argv[3]; nuovo = sys.argv[4] if len(sys.argv) > 4 else None; mal = []
    def rep(a, b):
        nonlocal h
        n = h.count(a)
        if n != 1: mal.append(f'trovato {n} volte: {a[:90]!r}')
        else: h = h.replace(a, b)
    rep('// 6.5.7: conoscenze avanzate; sotto la soglia', ''.join(rd(os.path.join(SEDE, 'js', f)) for f in ('fatti658.js', 'persone658.js', 'emozioni658.js')) + '// 6.5.7: conoscenze avanzate; sotto la soglia')
    rep('root.JoiSapere = { LINGUE, ', 'root.JoiSapere = { _tavole: tavole, LINGUE, ')
    rep('''  try { const r = await JoiSapere.rispondi(text, l, { soloNominato: soloSeChiesto }); if (r && r.testo) return Object.assign(r, { answered: true, lang: l, subject: r.ambito || r.tipo, article: r.titolo || '', title: r.titolo || r.tipo }); }
  catch (e) { console.warn('sapere657', e); }''', '''  const dai = r => Object.assign(r, { answered: true, lang: l, subject: r.ambito || r.tipo, article: r.titolo || '', title: r.titolo || r.tipo }); fonte658 = null;
  if (!JoiSapere.diParole(text)) {   // 6.5.8: prima il fatto preciso, poi la stessa domanda a cui ha già risposto una persona
    try { const r = await JoiFatti.rispondi(text, l); if (r) { fonte658 = r; return dai(r); } } catch (e) { console.warn('fatti658', e); }
    try { const r = await JoiPersone.rispondi(text, l, 'alta'); if (r) { fonte658 = r; return dai(r); } } catch (e) { console.warn('persone658', e); }
  }
  try { const r = await JoiSapere.rispondi(text, l, { soloNominato: soloSeChiesto }); if (r && r.testo) return dai(r); }
  catch (e) { console.warn('sapere657', e); }
  if (!soloSeChiesto) try { const r = await JoiPersone.rispondi(text, l, 'bassa'); if (r) { fonte658 = r; return dai(r); } } catch (e) { console.warn('persone658', e); }''')
    rep('async function joiSapere657(', '''let fonte658 = null;
const DI_PERSONE = { it: 'da una raccolta di risposte di volontari', en: 'from a collection of answers by volunteers', es: 'de una colección de respuestas de voluntarios', fr: 'd’un recueil de réponses de volontaires', de: 'aus einer Sammlung von Antworten Freiwilliger', nl: 'uit een verzameling antwoorden van vrijwilligers', pt: 'de uma coleção de respostas de voluntários' };
// 6.5.8: emozioni più sfumate; al posto di una frase generica, o quando si racconta qualcosa di bello
async function joiEmozioni658(text, l, dlg) {
  try {
    if (!dlg) return await JoiEmozioni.rispondi(text, l, activeConvId, { solo: 'buone' });
    if (dlg.atto === 'gioia') return await JoiEmozioni.rispondi(text, l, activeConvId, { solo: 'buone' }) || dlg;
    const u = JoiPsi.stato.ultimo || {};
    // al primo sfogo la frase recuperata può inventare persone o fatti («tua moglie»): se l'emozione è chiara si nomina quella
    if (dlg.atto === 'empatia' || dlg.atto === 'ascolto' && (dlg.fonte !== 'mano' ? u.turno === 1 : /generica/.test(u.fonte || ''))) {
      const e = await JoiEmozioni.rispondi(text, l, activeConvId, {}); if (!e) return dlg;
      const s = JoiPsi._sedute.get(activeConvId); if (s && dlg.atto === 'ascolto') s.ultima = e.testo; return e;
    }
  } catch (e) { console.warn('emozioni658', e); }
  return dlg;
}
async function joiSapere657(''')
    rep("function mostraFonte657(testo) {\n", '''function mostraFonte657(testo) {
  const f = fonte658; fonte658 = null;
  if (f && testo.includes(f.sentences[0])) {
    const v = document.querySelectorAll('#chat .msg.ai'), e = v[v.length - 1]; if (!e) return; const d = document.createElement('div'); d.className = 'langNote';
    if (f.tipo === 'fatto') { const a = document.createElement('a'); a.href = f.url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Wikidata: ' + f.titolo; d.append('📖 ', a, ' · CC0'); }
    else d.append('👤 ' + DI_PERSONE[f.lingua] + ' · ' + f.fonte + ', Apache 2.0 · «' + f.titolo + '»');
    e.appendChild(d); return;
  }
''')
    rep("SFT, 7 lingue)', JoiSapere.linea()],", "SFT, 7 lingue)', JoiSapere.linea()],\n    ['fatti precisi (6.5.8: Wikidata, 7 lingue)', JoiFatti.linea()],\n    ['risposte di persone (6.5.8: Aya e OpenAssistant, 7 lingue)', JoiPersone.linea()],\n    ['emozioni sfumate (6.5.8: GoEmotions, 7 lingue)', JoiEmozioni.linea()],")
    rep("if (a656) dlg = a656; } catch (e) { console.warn('psi656', e); }\n    }\n", "if (a656) dlg = a656; } catch (e) { console.warn('psi656', e); }\n    }\n    if (!JoiSapere.diParole(text)) dlg = await joiEmozioni658(text, 'it', dlg);   // 6.5.8\n")
    # altre lingue: emozione su misura al posto della generica, oppure per una cosa bella raccontata
    rep("      if (a656) { lastDialogo = a656; respText = a656.testo; }", "      const e658 = !JoiSapere.diParole(text) && (!dlg || dlg.atto === 'empatia' || dlg.atto === 'gioia') ? await joiEmozioni658(text, li.lang, a656 || dlg) : null;   // 6.5.8\n      if (e658 && e658 !== dlg) { lastDialogo = e658; respText = e658.testo; }")
    # con l'ascolto della 6.5.6 pronto si caricano anche i fatti e le emozioni della lingua di partenza
    rep("JoiSFT.banca('it').then(() => JoiPsi.banca('it'))", "JoiSFT.banca('it').then(() => JoiPsi.banca('it')).then(() => JoiEmozioni.prepara()).then(() => JoiFatti.prepara('it'))")
    h = re.sub(r'<title>Joi 6\.5\.7 — ', '<title>Joi 6.5.8 — fatti precisi, risposte di persone ed emozioni più sfumate; ', h, count=1)
    b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode(); blocco = lambda i, p: f'<script type="application/octet-stream" id="{i}" data-gz="1">{b64(p)}</script>\n'
    if nuovo:                                                       # codificatore riaddestrato: si cambiano i blocchi della 6.5.7
        for i, p in [('j657_modello', 'modello.bin.gz')] + [('j657_vett_' + L, f'vettori_{L}.bin.gz') for L in LINGUE]:
            a = h.find(f'<script type="application/octet-stream" id="{i}" data-gz="1">'); b = h.find('</script>\n', a)
            if a < 0 or b < 0: mal.append('blocco mancante ' + i); continue
            h = h[:a] + blocco(i, os.path.join(nuovo, p)) + h[b + 10:]
    dati = ''.join(blocco('j658_' + n, os.path.join(cart, n + '.bin.gz')) for n in ['fatti', 'intenti', 'emozioni'] + ['nomi_' + L for L in LINGUE] + ['persone_' + L for L in LINGUE])
    rep('<script type="application/octet-stream" id="j657_modello"', dati + '<script type="application/octet-stream" id="j657_modello"')
    if mal: print('NIENTE SCRITTO:\n - ' + '\n - '.join(mal)); return 2
    open(usc, 'w', encoding='utf-8').write(h); print('scritto', usc, len(h.encode()), 'byte'); return 0
sys.exit(main())
